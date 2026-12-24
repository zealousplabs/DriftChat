// Direct requests to external hosts are opt-in. Only fetch HTTPS, with no cookies, redirects or private destinations.
use reqwest::Url;
use std::net::IpAddr;
use serde_json::Value;

fn secure(raw: &str) -> Option<Url> {
    if raw.len()>2048 || !raw.starts_with("https://") || raw.contains(['\\','|','<','>']) ||
        raw.chars().any(|c|c.is_whitespace()||c.is_control()) {return None;}
    let u=Url::parse(raw).ok()?;
    if !u.username().is_empty() || u.password().is_some() || u.port().is_some() ||
        !u.domain()?.contains('.') || u.domain()?.ends_with('.') {return None;}
    Some(u)
}

fn provider(u:&Url)->bool {
    ["tenor.com","klipy.com","giphy.com","giphy.media","discordapp.net","discordapp.com","discord.com"]
        .iter().any(|d|u.host_str().is_some_and(|h|h==*d||h.ends_with(&format!(".{d}"))))
}

fn discord_media(u:&Url)->bool {
    let Some(host)=u.domain() else {return false};
    matches!(host,"cdn.discordapp.com"|"media.discordapp.net") ||
        host.strip_prefix("images-ext-").and_then(|s|s.strip_suffix(".discordapp.net"))
            .is_some_and(|n|!n.is_empty() && n.bytes().all(|b|b.is_ascii_digit()))
}

fn allowed(u:&Url,discord:bool,external:bool)->bool {
    if discord_media(u){discord}else{external}
}

fn direct(u:&Url)->bool {
    let path=u.path().to_ascii_lowercase();
    path.ends_with(".gif") || path.ends_with(".avif")
}

pub fn candidate(m:&Value)->Option<String> {
    let text=m["content"].as_str().unwrap_or("");
    if text.contains("||") || m["flags"].as_u64().unwrap_or(0)&4!=0 {return None;}
    // Preserve the original sequence and query string. Image proxies may return a still.
    if let Some(u)=secure(text.trim()) {
        if u.path().to_ascii_lowercase().ends_with(".avif"){return Some(u.to_string());}
    }
    if let Some(embeds)=m["embeds"].as_array() {
        for e in embeds.iter().take(10) {
            let gifv=e["type"]=="gifv";
            for key in ["video","image","thumbnail"] {
                for field in ["proxy_url","proxyURL","proxyUrl","url"] {
                    let Some(raw)=e[key][field].as_str() else {continue};
                    let Some(u)=secure(raw) else {continue};
                    if direct(&u) || (gifv && provider(&u) && key!="thumbnail") {
                        return Some(u.to_string());
                    }
                }
            }
        }
    }
    text.split_whitespace().take(100).find_map(|s|{
        let u=secure(s.trim_end_matches(['.',',','!']))?;
        (direct(&u)|| (provider(&u) && (u.path().starts_with("/view/")||u.path().starts_with("/gifs/")||u.path().starts_with("/gif/")))).then(||u.to_string())
    })
}

fn public(ip:IpAddr)->bool {
    match ip {
        IpAddr::V4(v)=>{
            let [a,b,c,_]=v.octets();
            !(v.is_private()||v.is_loopback()||v.is_link_local()||v.is_documentation()||
              a==0||a>=224||(a==100&&(64..128).contains(&b))||(a==198&&(b==18||b==19))||
              (a==192&&((b==0&&c==0)||(b==88&&c==99))))
        }
        IpAddr::V6(v)=>{
            let s=v.segments();
            (0x2000..0x4000).contains(&s[0]) && !matches!(s[0],0x2002|0x3fff) &&
                !(s[0]==0x2001&&(s[1]<0x200||s[1]==0xdb8))
        }
    }
}

#[cfg(feature="desktop")]
async fn download(u:Url,limit:usize)->Option<Vec<u8>> {
    let host=u.domain()?;
    let addr=tokio::net::lookup_host((host,443)).await.ok()?.filter(|a|public(a.ip())).min_by_key(|a|a.is_ipv6())?;
    let client=reqwest::Client::builder().no_proxy().https_only(true)
        .redirect(reqwest::redirect::Policy::none()).resolve(host,addr).build().ok()?;
    let mut response=client.get(u).send().await.ok()?;
    if response.status()!=200 || response.content_length().unwrap_or(0)>limit as u64 {return None;}
    let mut data=Vec::new();
    while let Some(chunk)=response.chunk().await.ok()? {
        if data.len()+chunk.len()>limit{return None;}
        data.extend_from_slice(&chunk);
    }
    Some(data)
}

fn picker_source(html:&str)->Option<Url>{
    let tags=regex::Regex::new(r#"(?i)<meta\s[^>]{1,1024}>"#).ok()?;
    let content=regex::Regex::new(r#"(?i)content=["'](https://[^"']{1,1024})["']"#).ok()?;
    for key in ["og:video:secure_url","og:video:url","og:video","og:image","twitter:image"]{
        for tag in tags.find_iter(html) {
            let tag=tag.as_str();
            if !tag.contains(&format!("\"{key}\""))&&!tag.contains(&format!("'{key}'")){continue;}
            if let Some(u)=content.captures(tag).and_then(|c|secure(&c[1].replace("&amp;","&"))) {
                if provider(&u)&&(direct(&u)||u.path().ends_with(".mp4")){return Some(u);}
            }
        }
    }
    None
}

fn format(data:&[u8])->Option<&'static str>{
    if data.len()>=13 && matches!(&data[..6],b"GIF87a"|b"GIF89a"){
        let w=u16::from_le_bytes([data[6],data[7]]) as u32;
        let h=u16::from_le_bytes([data[8],data[9]]) as u32;
        if w>0 && h>0 && w*h<=4_194_304{return Some("image/gif");}
    }
    // AVIF sequences and MP4 both use ISO BMFF. Inspect the brand before choosing a player.
    if data.len()>=16 && &data[4..8]==b"ftyp" {
        if matches!(&data[8..12],b"avif"|b"avis") {
            let size=u32::from_be_bytes(data[..4].try_into().ok()?) as usize;
            if size<16 || size>data.len(){return None;}
            let mut found=false;
            for box_data in data[size..].windows(20).filter(|w| &w[..8]==b"\0\0\0\x14ispe") {
                let width=u32::from_be_bytes(box_data[12..16].try_into().ok()?);
                let height=u32::from_be_bytes(box_data[16..20].try_into().ok()?);
                if width==0 || height==0 || width.checked_mul(height)? > 4_194_304{return None;}
                found=true;
            }
            return found.then_some("image/avif");
        }
        return Some("video/mp4");
    }
    None
}

#[cfg(feature="desktop")]
#[tauri::command]
pub async fn gif_preview(window:tauri::WebviewWindow, source:String, allow_discord:bool, allow_external:bool)->Option<String>{
    use base64::{Engine,engine::general_purpose::STANDARD};
    use std::time::Duration;
    static SLOTS:tokio::sync::Semaphore=tokio::sync::Semaphore::const_new(3);
    if window.label()!="overlay" {return None;}
    let _permit=SLOTS.try_acquire().ok()?;
    tokio::time::timeout(Duration::from_secs(9),async {
        let mut u=secure(&source)?;
        if !allowed(&u,allow_discord,allow_external){return None;}
        if !direct(&u) && !provider(&u){return None;}
        if !direct(&u) && matches!(u.domain()?, "tenor.com"|"www.tenor.com"|"klipy.com"|"www.klipy.com"|"giphy.com"|"www.giphy.com") {
            let html=download(u,1_048_576).await?;
            u=picker_source(&String::from_utf8_lossy(&html))?;
            if !allowed(&u,allow_discord,allow_external){return None;}
        }
        let trusted=provider(&u);
        let data=download(u,8_388_608).await?;
        let mime=format(&data)?;
        if !trusted && !matches!(mime,"image/gif"|"image/avif") {return None;}
        Some(format!("data:{mime};base64,{}",STANDARD.encode(data)))
    }).await.ok().flatten()
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;
    #[test]
    fn links_and_picker(){
        for text in ["https://tenor.com/view/dance-123","https://klipy.com/gifs/wave","https://images.example.org/hi.GIF?size=2"]{
            assert_eq!(candidate(&json!({"content":text})).as_deref(),Some(text));
        }
        for text in ["http://a.example/b.gif","https://localhost/a.gif","https://user@a.example/a.gif","https://tenor.com.evil.test/view/hi","||https://a.example/hi.gif||","https://127.0.0.1/a.gif"]{
            assert!(candidate(&json!({"content":text})).is_none());
        }
        let e=json!({"embeds":[{"type":"gifv","video":{"proxy_url":"https://images-ext-1.discordapp.net/external/xyz","url":"https://media.tenor.com/a.mp4"}}]});
        assert!(candidate(&e).unwrap().contains("images-ext-1"));
        assert!(picker_source(r#"<meta property="og:video" content="https://media.tenor.com/a.mp4">"#).is_some());
        assert!(picker_source(r#"<meta property="og:image" content="https://other.test/a.gif">"#).is_none());
    }
    #[test]
    fn separate_preview_permissions(){
        for host in ["cdn.discordapp.com","media.discordapp.net","images-ext-1.discordapp.net"]{
            let u=secure(&format!("https://{host}/a.gif")).unwrap();
            assert!(allowed(&u,true,false));
            assert!(!allowed(&u,false,true));
        }
        for host in ["gifconvert.vxtwitter.com","cdn.discordapp.com.example.org","images-ext-a.discordapp.net","media.tenor.com"]{
            let u=secure(&format!("https://{host}/a.gif")).unwrap();
            assert!(!allowed(&u,true,false));
            assert!(allowed(&u,false,true));
        }
    }
    #[test]
    fn animated_avif(){
        let link="https://gifconvert.vxtwitter.com/tweet_video/HaFDnomXkAAFsGG.avif?name=orig";
        let packet=json!({"content":link,"embeds":[{"type":"gifv","video":{"proxy_url":"https://images-ext-1.discordapp.net/external/abc"}}]});
        assert_eq!(candidate(&packet).as_deref(),Some(link));
        let mut header=b"\0\0\0,ftypavis\0\0\0\0avisavifmsf1iso8mif1miafMA1B".to_vec();
        assert_eq!(format(&header),None);
        header.extend_from_slice(b"\0\0\0\x14ispe\0\0\0\0\0\0\x01\xe0\0\0\x01\x0e");
        assert_eq!(format(&header),Some("image/avif"));
        header[56]=255;
        assert_eq!(format(&header),None);
        assert_eq!(format(b"\0\0\0\x10ftypisom\0\0\0\0"),Some("video/mp4"));
    }
    #[test]
    fn limits(){
        for address in ["0.0.0.0","127.0.0.1","169.254.169.254","192.168.1.1","::1","::ffff:127.0.0.1","fe80::1","fc00::5"]{
            assert!(!public(address.parse().unwrap()));
        }
        assert!(public("1.1.1.1".parse().unwrap()));
        assert_eq!(format(b"GIF89a\x01\x00\x01\x00abc"),Some("image/gif"));
        assert!(format(b"GIF89a\xff\xff\xff\xffabc").is_none());
        assert!(format(b"<html>not an image").is_none());
    }
}
