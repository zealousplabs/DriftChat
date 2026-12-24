use crate::features;
use serde_json::{Value,json};
use tauri::{AppHandle,Manager,Emitter,PhysicalPosition,PhysicalSize,menu::{Menu,MenuItem},tray::TrayIconBuilder};
use std::time::Duration;

pub fn tray_ready(app:&AppHandle)->bool {
    if app.try_state::<Labels>().is_none(){return false;}
    #[cfg(target_os="linux")]
    {
        // Do not hide the only usable window on desktops without an indicator host.
        return std::process::Command::new("/usr/bin/gdbus").args(["call","--session","--timeout","1",
            "--dest","org.kde.StatusNotifierWatcher","--object-path","/StatusNotifierWatcher",
            "--method","org.freedesktop.DBus.Properties.Get","org.kde.StatusNotifierWatcher",
            "IsStatusNotifierHostRegistered"]).output().is_ok_and(|v|v.status.success() && String::from_utf8_lossy(&v.stdout).contains("true"));
    }
    #[cfg(not(target_os="linux"))]
    true
}
struct Labels(Vec<MenuItem<tauri::Wry>>);

pub fn tray(app: &AppHandle) -> tauri::Result<()> {
    let menu = Menu::new(app)?;
    let mut items = Vec::new();
    for (id,title) in [("show","Open DriftChat"),("toggle","Toggle overlay"),("lock","Toggle click through"),("quit","Quit")] {
        let item = MenuItem::with_id(app,id,title,true,None::<&str>)?;
        menu.append(&item)?;
        items.push(item);
    }
    let mut tray = TrayIconBuilder::with_id("drift").menu(&menu).tooltip("DriftChat");
    if let Some(icon) = app.default_window_icon() { tray = tray.icon(icon.clone()); }
    tray.on_menu_event(|app,event| match event.id.as_ref() {
        "show" => {
            if let Some(w) = app.get_webview_window("main") {
                let _ = w.show();
                let _ = w.unminimize();
                let _ = w.set_focus();
            }
        }
        "toggle" => { let _ = app.emit_to("main","hotkey",0); }
        "lock" => { let _ = app.emit_to("main","hotkey",1); }
        "quit" => { super::desktop::save_geometry(app); app.exit(0); }
        _ => {}
    }).build(app)?;
    app.manage(Labels(items));
    Ok(())
}

#[tauri::command]
pub fn tray_labels(window: tauri::WebviewWindow, app: AppHandle, labels: [String;4]) -> bool {
    if window.label() != "main" { return false; }
    let Some(items) = app.try_state::<Labels>() else {return false;};
    for (item,text) in items.0.iter().zip(labels) { let _ = item.set_text(text); }
    tray_ready(&app)
}

#[tauri::command]
pub fn to_tray(window: tauri::WebviewWindow, app: AppHandle) -> Result<(),String> {
    if window.label() != "main" { return Err("panel only".into()); }
    if !tray_ready(&app) {return Err("tray".into());}
    app.get_webview_window("main").ok_or("window")?.hide().map_err(|e|e.to_string())
}

#[tauri::command]
pub async fn startup(window: tauri::WebviewWindow, enabled: Option<bool>) -> Result<bool,String> {
    if window.label() != "main" { return Err("panel only".into()); }
    tauri::async_runtime::spawn_blocking(move || features::startup(enabled)).await.map_err(|e|e.to_string())?
}

#[tauri::command]
pub fn layout(window: tauri::WebviewWindow, app: AppHandle, preset: Option<u8>, screen: Option<usize>, saved: Option<(i32,i32,u32,u32)>) -> Result<Value,String> {
    if window.label() != "main" { return Err("panel only".into()); }
    let w = app.get_webview_window("overlay").ok_or("overlay")?;
    let apply = || -> tauri::Result<Value> {
        let main = app.get_webview_window("main").unwrap();
        if let Some((x,y,width,height)) = saved {
            let monitor = w.monitor_from_point(x as f64,y as f64)?.or(main.current_monitor()?);
            if let Some(m) = monitor {
                let a = m.work_area();
                let width = width.max(240).min(a.size.width);
                let height = height.max(140).min(a.size.height);
                w.set_size(PhysicalSize::new(width,height))?;
                w.set_position(PhysicalPosition::new(
                    x.clamp(a.position.x,a.position.x+(a.size.width-width) as i32),
                    y.clamp(a.position.y,a.position.y+(a.size.height-height) as i32)
                ))?;
            }
        } else if let Some(i) = preset.filter(|i| *i<9) {
            let screens = main.available_monitors()?;
            if let Some(m) = screen.and_then(|i|screens.get(i).cloned()).or(main.current_monitor()?) {
                let a=m.work_area();
                let size=w.outer_size()?;
                let gap=(20.0*m.scale_factor()) as i32;
                let width=size.width.min(a.size.width);
                let height=size.height.min(a.size.height);
                if width!=size.width || height!=size.height { w.set_size(PhysicalSize::new(width,height))?; }
                w.set_position(PhysicalPosition::new(
                    features::place(a.position.x,a.size.width,width,i%3,gap),
                    features::place(a.position.y,a.size.height,height,i/3,gap)
                ))?;
            }
        }
        let pos=w.outer_position()?;
        let size=w.inner_size()?;
        Ok(json!([pos.x,pos.y,size.width,size.height]))
    };
    apply().map_err(|e|e.to_string())
}

const RELEASES: &str = "repos/zealousplabs/DriftChat/releases?per_page=100";

fn private_feed() -> Result<Value,String> {
    use std::process::Command;
    #[cfg(windows)]
    let mut cmd = {
        use std::os::windows::process::CommandExt;
        let path = std::path::PathBuf::from(std::env::var_os("ProgramFiles").ok_or("private")?).join("GitHub CLI/gh.exe");
        let mut cmd=Command::new(path);
        cmd.creation_flags(0x08000000);
        cmd
    };
    #[cfg(not(windows))]
    let mut cmd = Command::new(if std::path::Path::new("/usr/bin/gh").exists() {"/usr/bin/gh"} else {"/usr/local/bin/gh"});
    let output=cmd.args(["api","--hostname","github.com",RELEASES])
        .env("GH_PROMPT_DISABLED","1").env("GH_NO_UPDATE_NOTIFIER","1")
        .output().map_err(|_|"private")?;
    if !output.status.success() { return Err("private".into()); }
    serde_json::from_slice(&output.stdout).map_err(|_|"failed".into())
}

#[tauri::command]
pub async fn check_updates(window: tauri::WebviewWindow, private: bool) -> Result<Option<String>,String> {
    if window.label() != "main" { return Err("panel only".into()); }
    let rows: Value = if private {
        tokio::time::timeout(Duration::from_secs(15),tauri::async_runtime::spawn_blocking(private_feed))
            .await.map_err(|_|"failed")?.map_err(|_|"failed")??
    } else {
        let response = reqwest::Client::builder().timeout(Duration::from_secs(12))
            .user_agent("DriftChat").build().map_err(|_|"failed")?
            .get(format!("https://api.github.com/{RELEASES}")).send().await.map_err(|_|"failed")?;
        if response.status().as_u16()==404 { return Err("private".into()); }
        response.error_for_status().map_err(|_|"failed")?.json().await.map_err(|_|"failed")?
    };
    let current=semver::Version::parse(env!("CARGO_PKG_VERSION")).unwrap();
    Ok(features::newest(&rows).filter(|v|v.cmp_precedence(&current).is_gt()).map(|v|v.to_string()))
}

#[tauri::command]
pub fn documents(terms:bool) -> &'static str {
    if terms { include_str!("../TERMS.md") } else { include_str!("../PRIVACY.md") }
}

#[tauri::command]
pub fn monitors(window: tauri::WebviewWindow, app:AppHandle) -> Result<Vec<String>,String> {
    if window.label() != "main" { return Err("panel only".into()); }
    let screens=app.get_webview_window("main").ok_or("window")?.available_monitors().map_err(|e|e.to_string())?;
    Ok(screens.iter().enumerate().map(|(i,m)|format!("{} · {} × {}",i+1,m.size().width,m.size().height)).collect())
}

#[tauri::command]
pub fn cursor_near(window: tauri::WebviewWindow, app:AppHandle) -> bool {
    if window.label() != "main" { return false; }
    let Some(w)=app.get_webview_window("overlay") else {return false};
    let (Ok(p),Ok(a),Ok(b))=(w.cursor_position(),w.outer_position(),w.outer_size()) else {return false};
    let x=p.x-a.x as f64;
    let y=p.y-a.y as f64;
    x >= -15. && y >= -15. && x <= b.width as f64+15. && y <= b.height as f64+15.
}

// Read only the foreground application name when the user enables profile rules.
// Never fetch window titles, enumerate processes or persist the result.
#[cfg(windows)]
fn foreground() -> Option<String> {
    use std::ffi::c_void;
    type Handle=*mut c_void;
    #[link(name="user32")]
    extern "system" {
        fn GetForegroundWindow()->Handle;
        fn GetWindowThreadProcessId(w:Handle,pid:*mut u32)->u32;
    }
    #[link(name="kernel32")]
    extern "system" {
        fn OpenProcess(access:u32,inherit:i32,pid:u32)->Handle;
        fn QueryFullProcessImageNameW(p:Handle,flags:u32,name:*mut u16,len:*mut u32)->i32;
        fn CloseHandle(h:Handle)->i32;
    }
    let mut pid=0;
    let mut buf=[0u16;1024];
    let mut len=buf.len() as u32;
    // SAFETY: the OS writes to owned buffers of the specified size. The limited
    // query handle is closed before interpreting the result, including on error.
    unsafe {
        if GetWindowThreadProcessId(GetForegroundWindow(),&mut pid)==0 {return None;}
        let h=OpenProcess(0x1000,0,pid);
        if h.is_null() {return None;}
        let ok=QueryFullProcessImageNameW(h,0,buf.as_mut_ptr(),&mut len);
        CloseHandle(h);
        if ok==0 {return None;}
    }
    let path=String::from_utf16_lossy(&buf[..len as usize]);
    Some(std::path::Path::new(&path).file_name()?.to_string_lossy().into_owned())
}

#[cfg(not(windows))]
fn foreground() -> Option<String> {
    use std::process::Command;
    let prop=|args:&[&str]| {
        let out=Command::new("/usr/bin/xprop").args(args).output().ok()?;
        out.status.success().then(||String::from_utf8_lossy(&out.stdout).into_owned())
    };
    let root=prop(&["-root","_NET_ACTIVE_WINDOW"])?;
    let id=root.split_whitespace().last()?;
    u32::from_str_radix(id.strip_prefix("0x")?,16).ok()?;
    let class=prop(&["-id",id,"WM_CLASS"])?;
    Some(class.rsplit('"').nth(1)?.to_owned())
}

#[tauri::command]
pub async fn game_name(window: tauri::WebviewWindow) -> Option<String> {
    if window.label() != "main" { return None; }
    tauri::async_runtime::spawn_blocking(foreground).await.ok().flatten()
}
