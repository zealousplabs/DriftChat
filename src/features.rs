use semver::Version;
use serde_json::Value;

pub fn newest(rows: &Value) -> Option<Version> {
    rows.as_array()?.iter().filter_map(|row| {
        if row["draft"] != false { return None; }
        let name = row["tag_name"].as_str()?;
        Version::parse(name.strip_prefix('v').unwrap_or(name)).ok()
    }).max_by(Version::cmp_precedence)
}

pub fn place(origin: i32, extent: u32, size: u32, index: u8, gap: i32) -> i32 {
    let free = extent.saturating_sub(size) as i32;
    let edge = gap.min(free / 2);
    origin + match index {
        0 => edge,
        1 => free / 2,
        _ => free - edge,
    }
}

#[cfg(not(windows))]
fn desktop_entry(path: &str) -> Result<String, String> {
    if path.contains(['\n','\r']) { return Err("path".into()); }
    let mut escaped = String::new();
    for c in path.chars() {
        match c {
            '\\' => escaped.push_str(r"\\\\"),
            '"' | '`' | '$' => { escaped.push_str(r"\\"); escaped.push(c); }
            '%' => escaped.push_str("%%"),
            _ => escaped.push(c),
        }
    }
    Ok(format!("[Desktop Entry]\nType=Application\nName=DriftChat\nExec=\"{escaped}\" --minimized\nTerminal=false\n"))
}

#[cfg(not(windows))]
pub fn startup(enabled: Option<bool>) -> Result<bool,String> {
    use std::{env,fs,path::PathBuf};
    let dir = env::var_os("XDG_CONFIG_HOME").map(PathBuf::from).filter(|p| p.is_absolute())
        .or_else(|| env::var_os("HOME").map(|h|PathBuf::from(h).join(".config")))
        .ok_or("config")?.join("autostart");
    let file = dir.join("app.zealousplabs.driftchat.desktop");
    // AppImage mounts have a new temporary path on each launch.
    let current = env::current_exe().map_err(|e|e.to_string())?;
    let binary = match (env::var_os("APPDIR"), env::var_os("APPIMAGE")) {
        (Some(root),Some(image)) if current.starts_with(PathBuf::from(root.clone())) => {
            let image = PathBuf::from(image);
            if !image.is_absolute() || !image.is_file() { return Err("AppImage path".into()); }
            image
        }
        _ => current,
    };
    let entry = desktop_entry(binary.to_str().ok_or("path")?)?;
    match enabled {
        Some(true) => {
            fs::create_dir_all(&dir).map_err(|e|e.to_string())?;
            let temp = dir.join(format!(".driftchat-{}.tmp",std::process::id()));
            use std::io::Write;
            use std::os::unix::fs::OpenOptionsExt;
            let mut out = fs::OpenOptions::new().write(true).create_new(true).mode(0o600)
                .open(&temp).map_err(|e|e.to_string())?;
            if let Err(e) = out.write_all(entry.as_bytes()).and_then(|_|fs::rename(&temp,&file)) {
                let _ = fs::remove_file(&temp);
                return Err(e.to_string());
            }
        }
        Some(false) if file.exists() => fs::remove_file(&file).map_err(|e|e.to_string())?,
        _ => {}
    }
    Ok(fs::read_to_string(file).ok().as_ref() == Some(&entry))
}

#[cfg(windows)]
pub fn startup(enabled: Option<bool>) -> Result<bool,String> {
    use std::{env,os::windows::process::CommandExt,process::Command,path::PathBuf};
    let reg = PathBuf::from(env::var_os("SystemRoot").ok_or("Windows")?).join("System32/reg.exe");
    let run = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run";
    let mut cmd = Command::new(reg);
    cmd.creation_flags(0x08000000);
    cmd.args([match enabled {Some(true)=>"add",Some(false)=>"delete",None=>"query"},run,"/v","DriftChat"]);
    if enabled == Some(true) {
        let exe = env::current_exe().map_err(|e|e.to_string())?;
        let data = format!("\"{}\" --minimized",exe.to_str().ok_or("path")?);
        if data.encode_utf16().count() > 260 {return Err("path".into());}
        cmd.args(["/t","REG_SZ","/d",&data]);
    }
    if enabled.is_some() { cmd.arg("/f"); }
    let ok = cmd.output().map_err(|e|e.to_string())?.status.success();
    match enabled {
        Some(_) if !ok => Err("registry".into()),
        _ => Ok(enabled.unwrap_or(ok)),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn layout() {
        assert_eq!(place(-1920,1920,400,0,20),-1900);
        assert_eq!(place(-1920,1920,400,1,20),-1160);
        assert_eq!(place(-1920,1920,400,2,20),-420);
        assert_eq!(place(50,360,400,2,20),50);
    }
    #[test]
    fn versions() {
        let rows = serde_json::json!([
            {"tag_name":"v0.9.0","draft":false},{"tag_name":"1.0.0","draft":true},
            {"tag_name":"v0.10.0-beta.1","draft":false},{"tag_name":"bad","draft":false}
        ]);
        assert_eq!(newest(&rows).unwrap().to_string(),"0.10.0-beta.1");
    }
    #[cfg(not(windows))]
    #[test]
    fn escapes_paths() {
        assert!(desktop_entry("bad\npath").is_err());
        assert!(desktop_entry("/my apps/100%").unwrap().contains("Exec=\"/my apps/100%%\" --minimized"));
    }
}

pub fn reading_width(font:u32, scale:f64, screen:u32)->u32 {
    (((font.clamp(12,42)*28+8).max(480) as f64*scale).round() as u32).min(screen)
}
#[test]
fn width_scales_and_fits(){
    assert_eq!(reading_width(19,1.,1920),540);
    assert_eq!(reading_width(32,1.5,1920),1356);
    assert_eq!(reading_width(42,2.,1280),1280);
}
