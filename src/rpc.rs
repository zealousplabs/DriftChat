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
pub type Selection = (String, String);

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
        .header("User-Agent", "DriftChat/0.4")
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
        self.seq += 1;
        let nonce = self.seq.to_string();
        let mut req = json!({"cmd":cmd,"nonce":nonce,"args":args});
        if cmd.ends_with("SUBSCRIBE") {
            req["evt"] = json!("MESSAGE_CREATE")
        }
        timeout(
            Duration::from_secs(if cmd == "AUTHORIZE" { 120 } else { 18 }),
            async {
                self.send(1, req).await?;
                loop {
                    let mut reply = self.next().await?;
                    if reply["nonce"] != nonce {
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
    static EMOJI: OnceLock<regex::Regex> = OnceLock::new();
    let body = if text.is_empty() {
        "[media]".to_owned()
    } else {
        let re = EMOJI.get_or_init(|| regex::Regex::new(r"<a?:(\w+):\d+>").unwrap());
        re.replace_all(text, ":$1:").chars().take(450).collect()
    };
    Some(
        json!({"kind":"message","channel":active,"name":name.chars().take(50).collect::<String>(),"id":author["id"],"avatar":avatar,"text":body}),
    )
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
    let (mut guild, mut active) = Selection::default();
    loop {
        tokio::select! {
            biased;
            changed=selection.changed()=>{
                if changed.is_err(){return Ok(())}
                let(g,c)=selection.borrow_and_update().clone();
                if !active.is_empty()&&(guild!=g||active!=c){
                    ipc.call("UNSUBSCRIBE",json!({"channel_id":active})).await?;
                    active.clear();
                }
                if guild!=g{
                    guild=g;
                    if !guild.is_empty(){
                        let rooms=ipc.call("GET_CHANNELS",json!({"guild_id":guild})).await?;
                        emit(json!({"kind":"rooms","guild":guild,"items":choices(&rooms["channels"],true)}));
                    }
                }
                if !guild.is_empty()&&!c.is_empty()&&c!=active{
                    ipc.call("SUBSCRIBE",json!({"channel_id":c})).await?;
                    active=c;
                    emit(json!({"kind":"live","channel":active}));
                }
            }
            packet=ipc.frames.recv()=>{
                if let Some(v)=ipc.process(packet.ok_or("lost")??).await?{
                    if let Some(row)=message(&v,&active){emit(row)}
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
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
    fn filters() {
        let mut event = json!({"evt":"MESSAGE_CREATE","data":{"channel_id":"23","message":{"content":"سلام <:hi:12>","author":{"id":"1","username":"Sam"}}}});
        assert!(message(&event, "24").is_none());
        assert_eq!(message(&event, "23").unwrap()["text"], "سلام :hi:");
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
