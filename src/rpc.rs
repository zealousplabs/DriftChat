use base64::{engine::general_purpose::URL_SAFE_NO_PAD as B64, Engine};
use rand::RngCore;
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::{sync::OnceLock, time::Duration};
use tokio::{
    io::{AsyncRead, AsyncReadExt, AsyncWrite, AsyncWriteExt},
    sync::{mpsc, watch},
    time::timeout,
};

const ID: &str = "1582642643450593342";
const REDIRECT: &str = "http://127.0.0.1:38473/callback";
const SCOPES: [&str; 2] = ["rpc", "messages.read"];
type Result<T> = std::result::Result<T, String>;
pub type Selection = (String, String, Vec<String>);

#[cfg(windows)]
async fn connect() -> Result<tokio::net::windows::named_pipe::NamedPipeClient> {
    for n in 0..10 {
        if let Ok(p) = tokio::net::windows::named_pipe::ClientOptions::new()
            .open(format!(r"\\.\pipe\discord-ipc-{n}"))
        {
            return Ok(p);
        }
    }
    Err("missing".into())
}
#[cfg(unix)]
async fn connect() -> Result<tokio::net::UnixStream> {
    use std::{env, os::unix::fs::MetadataExt, path::PathBuf};
    let mut roots: Vec<PathBuf> = ["XDG_RUNTIME_DIR", "TMPDIR", "TMP", "TEMP"]
        .iter()
        .filter_map(env::var_os)
        .map(PathBuf::from)
        .filter(|p| p.is_absolute())
        .collect();
    if let Some(root) = env::var_os("XDG_RUNTIME_DIR") {
        roots.push(PathBuf::from(root).join("app/com.discordapp.Discord"))
    }
    roots.push("/tmp".into());
    let uid = std::fs::metadata("/proc/self")
        .map_err(|_| "missing")?
        .uid();
    for root in roots {
        for i in 0..10 {
            if let Ok(s) =
                tokio::net::UnixStream::connect(root.join(format!("discord-ipc-{i}"))).await
            {
                if s.peer_cred().is_ok_and(|u| u.uid() == uid) {
                    return Ok(s);
                }
            }
        }
    }
    Err("missing".into())
}

fn authorization(verifier: &str) -> Value {
    json!({"client_id":ID,"scopes":SCOPES,"response_type":"code",
        "code_challenge":B64.encode(Sha256::digest(verifier.as_bytes())),"code_challenge_method":"S256"})
}
async fn exchange(code: &str, verifier: &str) -> Result<String> {
    let res = reqwest::Client::builder()
        .redirect(reqwest::redirect::Policy::none())
        .timeout(Duration::from_secs(18))
        .build()
        .map_err(|_| "TLS")?
        .post("https://discord.com/api/oauth2/token")
        .header("User-Agent", concat!("DriftChat/",env!("CARGO_PKG_VERSION")))
        .form(&[
            ("client_id", ID),
            ("grant_type", "authorization_code"),
            ("code", code),
            ("redirect_uri", REDIRECT),
            ("code_verifier", verifier),
        ])
        .send()
        .await
        .map_err(|_| "OAuth network")?;
    if !res.status().is_success() {
        return Err(format!("OAuth HTTP {}", res.status().as_u16()));
    }
    let data = res.json::<Value>().await.map_err(|_| "OAuth reply")?;
    Ok(data["access_token"].as_str().ok_or("OAuth token")?.into())
}
async fn read_frame(reader: &mut (impl AsyncRead + Unpin)) -> Result<(u32, Value)> {
    let op = reader.read_u32_le().await.map_err(|_| "lost")?;
    let len = reader.read_u32_le().await.map_err(|_| "lost")? as usize;
    if len > 8 * 1024 * 1024 {
        return Err("Invalid IPC frame".into());
    }
    let mut data = vec![0; len];
    reader.read_exact(&mut data).await.map_err(|_| "lost")?;
    Ok((
        op,
        if len == 0 {
            json!({})
        } else {
            serde_json::from_slice(&data).map_err(|_| "Invalid IPC JSON")?
        },
    ))
}
struct Link<W> {
    writer: W,
    frames: mpsc::Receiver<Result<(u32, Value)>>,
    reader: tokio::task::JoinHandle<()>,
    seq: u64,
    pending: std::collections::VecDeque<Value>,
}
impl<W> Drop for Link<W> {
    fn drop(&mut self) {
        self.reader.abort()
    }
}
fn link<S: AsyncRead + AsyncWrite + Send + Unpin + 'static>(
    socket: S,
) -> Link<tokio::io::WriteHalf<S>> {
    let (mut r, w) = tokio::io::split(socket);
    let (tx, frames) = mpsc::channel(64);
    let reader = tokio::spawn(async move {
        loop {
            let packet = read_frame(&mut r).await;
            let failed = packet.is_err();
            if tx.send(packet).await.is_err() || failed {
                break;
            }
        }
    });
    Link {
        writer: w,
        frames,
        reader,
        seq: 0,
        pending: Default::default(),
    }
}
impl<W: AsyncWrite + Unpin> Link<W> {
    async fn send(&mut self, op: u32, payload: Value) -> Result<()> {
        let data = payload.to_string();
        let mut buf = Vec::with_capacity(8 + data.len());
        buf.extend(op.to_le_bytes());
        buf.extend((data.len() as u32).to_le_bytes());
        buf.extend(data.as_bytes());
        self.writer.write_all(&buf).await.map_err(|_| "lost".into())
    }
    async fn process(&mut self, frame: (u32, Value)) -> Result<Option<Value>> {
        match frame {
            (1, v) => Ok(Some(v)),
            (2, _) => Err("Discord closed RPC".into()),
            (3, v) => {
                self.send(4, v).await?;
                Ok(None)
            }
            _ => Ok(None),
        }
    }
    async fn next(&mut self) -> Result<Value> {
        loop {
            let frame = self.frames.recv().await.ok_or("lost")??;
            if let Some(v) = self.process(frame).await? {
                return Ok(v);
            }
        }
    }
    async fn call(&mut self, cmd: &str, args: Value) -> Result<Value> {
        self.event_call(cmd,args,"MESSAGE_CREATE").await
    }
    async fn event_call(&mut self,cmd:&str,args:Value,event:&str)->Result<Value>{
        self.seq += 1;
        let nonce = self.seq.to_string();
        let mut req = json!({"cmd":cmd,"nonce":nonce,"args":args});
        if cmd.ends_with("SUBSCRIBE") {
            req["evt"] = json!(event)
        }
        timeout(
            Duration::from_secs(if cmd == "AUTHORIZE" { 120 } else { 18 }),
            async {
                self.send(1, req).await?;
                loop {
                    let mut reply = self.next().await?;
                    if reply["nonce"] != nonce {
                        if matches!(reply["evt"].as_str(),Some("MESSAGE_CREATE"|"MESSAGE_UPDATE")) && matches!(cmd,"GET_CHANNELS"|"SUBSCRIBE"|"UNSUBSCRIBE") {
                            if self.pending.len() >= 40 { self.pending.pop_front(); }
                            self.pending.push_back(reply);
                        }
                        continue;
                    }
                    if reply["evt"] == "ERROR" {
                        let code = reply["data"]["code"].as_i64().unwrap_or_default();
                        let detail = reply["data"].to_string();
                        let hint = [
                            "invalid_scope",
                            "invalid_request",
                            "access_denied",
                            "invalid_grant",
                        ]
                        .into_iter()
                        .find(|s| detail.contains(s))
                        .unwrap_or("");
                        return Err(format!("{cmd} ({code}) {hint}"));
                    }
                    return Ok(reply["data"].take());
                }
            },
        )
        .await
        .map_err(|_| format!("{cmd} timeout"))?
    }
}
fn message(v: &Value, active: &str) -> Option<Value> {
    let d = &v["data"];
    let m = &d["message"];
    if v["evt"]=="MESSAGE_UPDATE" && !active.is_empty() && d["channel_id"]==active && m["blocked"]!=true {
        return Some(json!({"kind":"gifUpdate","channel":active,"mid":m["id"].as_str()?,
            "gif":crate::gifs::candidate(m)?}));
    }
    if active.is_empty()
        || v["evt"] != "MESSAGE_CREATE"
        || d["channel_id"] != active
        || m["blocked"] == true
    {
        return None;
    }
    let author = &m["author"];
    let avatar = author["avatar"].as_str().filter(|hash| {
        let digest = hash.strip_prefix("a_").unwrap_or(hash);
        digest.len() == 32 && digest.bytes().all(|c| c.is_ascii_hexdigit())
    });
    let name = m["nick"]
        .as_str()
        .or(author["global_name"].as_str())
        .or(author["username"].as_str())
        .unwrap_or("?");
    let text = m["content"].as_str().unwrap_or("").trim();
    let body = if text.is_empty() { "[media]".to_owned() } else { text.chars().take(450).collect() };
    let quoted = &m["referenced_message"];
    let reply = if quoted.is_object() && quoted["blocked"] != true {
        let a = &quoted["author"];
        json!({"name":a["global_name"].as_str().or(a["username"].as_str()).unwrap_or("?").chars().take(50).collect::<String>(),
            "id":a["id"],"bot":a["bot"]==true,
            "text":quoted["content"].as_str().unwrap_or("").chars().take(450).collect::<String>()})
    } else { Value::Null };
    let mentions: Vec<_> = m["mentions"].as_array().into_iter().flatten().take(100)
        .filter_map(|u| u["id"].as_str().or(u.as_str())).collect();
    let image = m["attachments"].as_array().into_iter().flatten().find_map(|a| {
        let url = a["url"].as_str()?;
        let file = a["filename"].as_str()?;
        if !url.starts_with("https://cdn.discordapp.com/attachments/") || url.len()>2048
          || file.starts_with("SPOILER_") || a["size"].as_u64()? > 4_194_304
          || !matches!(a["content_type"].as_str()?, "image/png"|"image/jpeg"|"image/webp"|"image/gif") {return None;}
        Some((url,a["content_type"]=="image/gif"))
    });
    let (image,image_gif)=image.map_or((None,false),|(url,gif)|(Some(url),gif));
    Some(json!({"kind":"message","channel":active,"name":name.chars().take(50).collect::<String>(),
      "id":author["id"],"username":author["username"],"avatar":avatar,"text":body,"bot":author["bot"]==true,
      "mid":m["id"],"gif":crate::gifs::candidate(m),"mentions":mentions,"reply":reply,"image":image,"imageGif":image_gif,"role":m["author_color"].as_str().or(m["color_string"].as_str())}))
}
fn choices(data: &Value, channels: bool) -> Vec<Value> {
    data.as_array()
        .into_iter()
        .flatten()
        .filter_map(|item| {
            if channels && !matches!(item["type"].as_i64(), Some(0 | 5)) {
                return None;
            }
            Some(json!([item["id"].as_str()?, item["name"].as_str()?]))
        })
        .collect()
}
pub async fn run(
    mut selection: watch::Receiver<Selection>,
    emit: impl Fn(Value) + Send,
) -> Result<()> {
    let mut ipc = link(connect().await?);
    ipc.send(0, json!({"v":1,"client_id":ID})).await?;
    if timeout(Duration::from_secs(10), ipc.next())
        .await
        .map_err(|_| "Handshake timeout")??["evt"]
        != "READY"
    {
        return Err("Handshake".into());
    }
    emit(json!({"kind":"consent"}));
    let mut key = [0; 48];
    rand::rngs::OsRng.fill_bytes(&mut key);
    let verifier = B64.encode(key);
    let auth = ipc.call("AUTHORIZE", authorization(&verifier)).await?;
    emit(json!({"kind":"verifying"}));
    let token = exchange(auth["code"].as_str().ok_or("No code")?, &verifier).await?;
    let user = ipc
        .call("AUTHENTICATE", json!({"access_token":token}))
        .await?;
    if !SCOPES.iter().all(|s| {
        user["scopes"]
            .as_array()
            .is_some_and(|a| a.iter().any(|v| v == s))
    }) {
        return Err("invalid_scope".into());
    }
    let servers = ipc.call("GET_GUILDS", json!({})).await?;
    emit(
        json!({"kind":"servers","account":user["user"]["id"],"items":choices(&servers["guilds"],false)}),
    );
    let mut guild = String::new();
    let mut updates=std::collections::HashSet::new();
    let mut active: Vec<String> = Vec::new();
    loop {
        let packet = tokio::select! {
            biased;
            changed=selection.changed()=>{
                if changed.is_err(){return Ok(())}
                let (g,c,extra)=selection.borrow_and_update().clone();
                let wanted = channels(&g,&c,extra);
                for old in active.iter().filter(|id| !wanted.contains(id)) {
                    ipc.call("UNSUBSCRIBE",json!({"channel_id":old})).await?;
                    if updates.remove(old) {
                        let _=ipc.event_call("UNSUBSCRIBE",json!({"channel_id":old}),"MESSAGE_UPDATE").await;
                    }
                }
                active.retain(|id| wanted.contains(id));
                if guild!=g{
                    guild=g;
                    if !guild.is_empty(){
                        let rooms=ipc.call("GET_CHANNELS",json!({"guild_id":guild})).await?;
                        emit(json!({"kind":"rooms","guild":guild,"items":choices(&rooms["channels"],true)}));
                    }
                }
                for id in wanted {
                    if !active.contains(&id) {
                        ipc.call("SUBSCRIBE",json!({"channel_id":id})).await?;
                        if ipc.event_call("SUBSCRIBE",json!({"channel_id":id}),"MESSAGE_UPDATE").await.is_ok(){
                            updates.insert(id.clone());
                        }
                        active.push(id);
                    }
                }
                if !c.is_empty() && active.contains(&c) {emit(json!({"kind":"live","channel":c}));}
                continue
            }
            _=std::future::ready(()), if !ipc.pending.is_empty()=>ipc.pending.pop_front(),
            packet=ipc.frames.recv()=>ipc.process(packet.ok_or("lost")??).await?,
        };
        if let Some(v)=packet {
            if let Some(id)=v["data"]["channel_id"].as_str().filter(|id|active.iter().any(|a|a.as_str()==*id)) {
                if let Some(row)=message(&v,id){ emit(row); }
            }
        }
    }
}

fn channels(guild:&str, primary:&str, extra:Vec<String>) -> Vec<String> {
    let mut ids=Vec::new();
    for id in std::iter::once(primary.to_owned()).filter(|_|!guild.is_empty()).chain(extra) {
        if !id.is_empty() && id.len()<=20 && id.bytes().all(|b|b.is_ascii_digit()) && !ids.contains(&id) {
            ids.push(id);
            if ids.len()==4 {break;}
        }
    }
    ids
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn late_gif_only_for_matching_channel() {
        let mut packet=json!({"evt":"MESSAGE_UPDATE","data":{"channel_id":"42","message":{
            "id":"7","embeds":[{"type":"gifv","video":{"url":"https://media.tenor.com/cat.mp4"}}]
        }}});
        assert_eq!(message(&packet,"42"),Some(json!({"kind":"gifUpdate","mid":"7","channel":"42",
            "gif":"https://media.tenor.com/cat.mp4"})));
        assert!(message(&packet,"43").is_none());
        packet["data"]["message"]["blocked"]=json!(true);
        assert!(message(&packet,"42").is_none());
    }
    #[test]
    fn oauth() {
        let args = authorization("dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk");
        assert_eq!(
            args["code_challenge"],
            "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM"
        );
        assert!(args.get("redirect_uri").is_none());
        assert_eq!(args["scopes"], json!(["rpc", "messages.read"]));
    }
    #[test]
    fn multiple() {
        assert_eq!(channels("1","2",vec!["2".into(),"4".into(),"bad".into()]),["2","4"]);
        assert_eq!(channels("","",vec!["4".into()]),["4"]);
    }
    #[test]
    fn media_and_replies() {
        let mut event=json!({"evt":"MESSAGE_CREATE","data":{"channel_id":"5","message":{
            "author":{"id":"9","bot":true},"mentions":[{"id":"4"}],
            "referenced_message":{"blocked":true,"content":"private"},
            "attachments":[{"filename":"photo.png","content_type":"image/png","size":200,
                "url":"https://cdn.discordapp.com/attachments/5/6/photo.png"}]}}});
        let shown=message(&event,"5").unwrap();
        assert_eq!(shown["mentions"],json!(["4"]));
        assert!(shown["reply"].is_null());
        assert!(shown["image"].is_string());
        assert_eq!(shown["imageGif"],false);
        event["data"]["message"]["attachments"][0]["content_type"]=json!("image/gif");
        assert_eq!(message(&event,"5").unwrap()["imageGif"],true);
        event["data"]["message"]["attachments"][0]["filename"]=json!("SPOILER_photo.png");
        assert!(message(&event,"5").unwrap()["image"].is_null());
    }
    #[test]
    fn filters() {
        let mut event = json!({"evt":"MESSAGE_CREATE","data":{"channel_id":"23","message":{"content":"سلام <:hi:12>","author":{"id":"1","username":"Sam"}}}});
        assert!(message(&event, "24").is_none());
        assert_eq!(message(&event, "23").unwrap()["text"], "سلام <:hi:12>");
        for hash in ["0123456789abcdef0123456789abcdef", "a_0123456789abcdef0123456789abcdef"] {
            event["data"]["message"]["author"]["avatar"] = json!(hash);
            assert_eq!(message(&event, "23").unwrap()["avatar"], hash);
        }
        event["data"]["message"]["author"]["avatar"] = json!("../bad");
        assert!(message(&event, "23").unwrap()["avatar"].is_null());
        event["data"]["message"]["blocked"] = json!(true);
        assert!(message(&event, "23").is_none());
        assert_eq!(
            choices(
                &json!([{"id":"1","type":2,"name":"voice"},{"id":"2","type":0,"name":"chat"}]),
                true
            ),
            vec![json!(["2", "chat"])]
        );
    }
    #[tokio::test]
    async fn ipc() {
        let (a, b) = tokio::io::duplex(8);
        let mut app = link(a);
        let mut peer = link(b);
        let remote = tokio::spawn(async move {
            let req = peer.next().await.unwrap();
            assert_eq!(req["evt"], "MESSAGE_CREATE");
            peer.send(3, json!({"ping":1})).await.unwrap();
            assert_eq!(peer.frames.recv().await.unwrap().unwrap().0, 4);
            peer.send(1, json!({"nonce":req["nonce"],"data":{"ok":true}}))
                .await
                .unwrap();
        });
        assert_eq!(
            app.call("SUBSCRIBE", json!({"channel_id":"23"}))
                .await
                .unwrap()["ok"],
            true
        );
        remote.await.unwrap();
    }
}
