#![cfg_attr(
    all(not(debug_assertions), target_os = "windows"),
    windows_subsystem = "windows"
)]
mod rpc;
mod gifs;
mod features;
#[cfg(feature = "desktop")]
#[path = "desktop.rs"]
mod native;
#[cfg(not(feature = "desktop"))]
fn main() {}
#[cfg(feature = "desktop")]
mod desktop {
    use super::rpc;
    use serde_json::{json, Value};
    use std::sync::{
        atomic::{AtomicBool, Ordering},
        Mutex,
    };
    use tauri::{AppHandle, Emitter, LogicalSize, Manager, PhysicalPosition, State, WindowEvent};
    use tauri_plugin_global_shortcut::{GlobalShortcutExt, ShortcutState};
    use tokio::sync::watch;

    struct Session {
        select: watch::Sender<rpc::Selection>,
        task: tauri::async_runtime::JoinHandle<()>,
    }
    #[derive(Default)]
    struct StateData {
        current: Mutex<Option<Session>>,
        global: AtomicBool,
        close_tray: AtomicBool,
        notice: std::sync::atomic::AtomicU64,
    }

    #[tauri::command]
    fn session(window: tauri::WebviewWindow, app: AppHandle, state: State<StateData>, generation: u32, enabled: bool) {
        if window.label() != "main" { return; }
        let mut current = state.current.lock().unwrap();
        if let Some(prev) = current.take() {
            prev.task.abort()
        }
        if enabled {
            let (select, rx) = watch::channel(rpc::Selection::default());
            let task = tauri::async_runtime::spawn(async move {
                let notify = |data: Value| {
                    let _ =
                        app.emit_to("main", "rpc", json!({"generation":generation,"data":data}));
                };
                if let Err(reason) = rpc::run(rx, &notify).await {
                    notify(json!({"kind":"error","reason":reason}))
                }
            });
            *current = Some(Session { select, task });
        }
    }
    #[tauri::command]
    fn subscribe(window: tauri::WebviewWindow, state: State<StateData>, guild: String, channel: String, extra: Vec<String>) {
        if window.label() != "main" { return; }
        if let Some(s) = state.current.lock().unwrap().as_ref() {
            let _ = s.select.send((guild, channel, extra));
        }
    }
    #[tauri::command]
    async fn global_keys(window: tauri::WebviewWindow, app: AppHandle, bindings: [String; 8]) -> [bool; 8] {
        let mut registered = [false; 8];
        if window.label() != "main" || !app.state::<StateData>().global.load(Ordering::Relaxed) {
            return registered;
        }
        let keys = app.global_shortcut();
        if keys.unregister_all().is_err() {
            return registered;
        }
        for (index, key) in bindings.iter().enumerate() {
            if key.is_empty() || key.len() > 48 || bindings[..index].contains(key) {
                continue;
            }
            registered[index] = keys.on_shortcut(key.as_str(), move |app, _, ev| {
                if ev.state() == ShortcutState::Pressed {
                    let _ = app.emit_to("main", "hotkey", index);
                }
            }).is_ok();
        }
        registered
    }
    #[tauri::command]
    fn open_link(window: tauri::WebviewWindow, destination: String) -> Result<(), String> {
        if window.label() != "main" { return Err("panel only".into()); }
        let url = match destination.as_str() {
            "releases" => "https://github.com/zealousplabs/DriftChat/releases",
            "website" => "https://zealousp.com/",
            "support" => "https://ko-fi.com/zealousplabs",
            _ => return Err("Unknown destination".into()),
        };
        #[cfg(target_os = "windows")]
        let mut browser = std::process::Command::new("explorer.exe");
        #[cfg(not(target_os = "windows"))]
        let mut browser = std::process::Command::new("xdg-open");
        let mut child = browser.arg(url).spawn().map_err(|e| e.to_string())?;
        std::thread::spawn(move || { let _ = child.wait(); });
        Ok(())
    }
    #[tauri::command]
    fn close_mode(window:tauri::WebviewWindow, state:State<StateData>, enabled:bool) {
        if window.label()=="main" {state.close_tray.store(enabled,Ordering::Relaxed);}
    }
    fn show_notice(app:&AppHandle) {
        let Some(w)=app.get_webview_window("notice") else {return};
        if let Some(m)=app.get_webview_window("main").and_then(|m|m.current_monitor().ok().flatten()){
            let a=m.work_area();
            let scale=m.scale_factor();
            let x=a.position.x+(a.size.width as i32-(380.*scale) as i32).max(0);
            let y=a.position.y+(a.size.height as i32-(120.*scale) as i32).max(0);
            let _=w.set_position(PhysicalPosition::new(x,y));
        }
        let id=app.state::<StateData>().notice.fetch_add(1,Ordering::Relaxed)+1;
        let _=w.show();
        let _=w.set_ignore_cursor_events(true);
        tauri::async_runtime::spawn(async move {
            tokio::time::sleep(std::time::Duration::from_secs(4)).await;
            if w.state::<StateData>().notice.load(Ordering::Relaxed)==id {let _=w.hide();}
        });
    }
    #[tauri::command]
    fn fit_width(window:tauri::WebviewWindow,app:AppHandle,size:u32)->Option<()>{
        if window.label()!="main" {return None;}
        let w=app.get_webview_window("overlay")?;
        let m=w.current_monitor().ok()??;
        let a=m.work_area();
        let pos=w.outer_position().ok()?;
        let old=w.outer_size().ok()?;
        let target=crate::features::reading_width(size,m.scale_factor(),a.size.width);
        if old.height==0 || old.width==0 || target<=old.width {return Some(());}
        let free=a.size.width.saturating_sub(old.width) as f64;
        let ratio=if free>0. {((pos.x-a.position.x) as f64/free).clamp(0.,1.)}else{0.};
        let x=a.position.x+((a.size.width-target) as f64*ratio).round() as i32;
        w.set_size(tauri::PhysicalSize::new(target,old.height)).ok()?;
        w.set_position(PhysicalPosition::new(x,pos.y)).ok()
    }
    fn reset(app: &AppHandle) -> tauri::Result<()> {
        let overlay = app.get_webview_window("overlay").unwrap();
        if let Some(m) = app.get_webview_window("main").unwrap().current_monitor()? {
            let a = m.work_area();
            let scale = m.scale_factor();
            overlay.set_size(LogicalSize::new(540., 440.))?;
            overlay.set_position(PhysicalPosition::new(
                a.position.x + a.size.width as i32 - (570. * scale) as i32,
                a.position.y + (50. * scale) as i32,
            ))?;
        }
        Ok(())
    }
    #[tauri::command]
    fn overlay(window: tauri::WebviewWindow, app: AppHandle, visible: bool, locked: bool, restore: bool) -> Result<(), String> {
        if window.label() != "main" { return Err("panel only".into()); }
        let w = app.get_webview_window("overlay").ok_or("overlay")?;
        let change = || -> tauri::Result<()> {
            if restore {
                reset(&app)?
            }
            if visible {
                if !w.is_visible()? {
                    w.show()?
                }
                w.set_ignore_cursor_events(locked)?;
            } else {
                w.hide()?
            }
            Ok(())
        };
        change().map_err(|e| e.to_string())
    }
    fn restore_geometry(app: &AppHandle) -> Option<()> {
        let path = app.path().app_config_dir().ok()?.join("overlay.json");
        let data = std::fs::read(path).ok()?;
        let (x, y, w, h): (i32, i32, u32, u32) = serde_json::from_slice(&data).ok()?;
        let win = app.get_webview_window("overlay")?;
        let m = win.monitor_from_point(x as f64, y as f64).ok()??;
        if w < 240 || h < 140 || w > m.size().width || h > m.size().height {
            return None;
        }
        win.set_size(tauri::PhysicalSize::new(w, h)).ok()?;
        win.set_position(PhysicalPosition::new(x, y)).ok()?;
        Some(())
    }
    pub(crate) fn save_geometry(app: &AppHandle) -> Option<()> {
        let win = app.get_webview_window("overlay")?;
        let pos = win.outer_position().ok()?;
        let size = win.inner_size().ok()?;
        let dir = app.path().app_config_dir().ok()?;
        std::fs::create_dir_all(&dir).ok()?;
        std::fs::write(
            dir.join("overlay.json"),
            json!([pos.x, pos.y, size.width, size.height]).to_string(),
        )
        .ok()
    }

    pub fn launch() {
        tauri::Builder::default()
            .manage(StateData::default())
            .invoke_handler(tauri::generate_handler![
                session,
                close_mode,fit_width,crate::gifs::gif_preview,
                subscribe,
                overlay,
                global_keys,
                open_link,
                crate::native::tray_labels,
                crate::native::to_tray,
                crate::native::startup,
                crate::native::layout,
                crate::native::documents,
                crate::native::monitors,
                crate::native::cursor_near,
                crate::native::game_name,
                crate::native::check_updates
            ])
            .setup(|app| {
                let _ = crate::native::tray(app.handle());
                if std::env::args_os().any(|a| a == "--minimized") {
                    if let Some(w) = app.get_webview_window("main") { let _ = w.minimize(); }
                }
                // Hidden GTK windows have no GDK surface until realized. Window
                // operations like click-through require it even before first show.
                let overlay = app.get_webview_window("overlay").unwrap();
                #[cfg(target_os = "linux")]
                gtk::prelude::WidgetExt::realize(&overlay.gtk_window()?);
                if restore_geometry(app.handle()).is_none() {
                    let _ = reset(app.handle());
                }
                #[cfg(not(target_os = "linux"))]
                let _ = overlay.set_ignore_cursor_events(true);
                let _ = overlay.set_focusable(false);
                if app
                    .handle()
                    .plugin(tauri_plugin_global_shortcut::Builder::new().build())
                    .is_ok()
                {
                    app.state::<StateData>().global.store(true, Ordering::Relaxed);
                }
                Ok(())
            })
            .on_window_event(|win, event| {
                if let WindowEvent::CloseRequested { api, .. }=event {
                    if win.label()=="notice" {
                        api.prevent_close();
                        let _=win.hide();
                    }
                    if win.label()=="main" {
                        let app=win.app_handle();
                        save_geometry(app);
                        if app.state::<StateData>().close_tray.load(Ordering::Relaxed)
                            && crate::native::tray_ready(app) && win.hide().is_ok() {
                            api.prevent_close();
                            show_notice(app);
                        }
                    }
                }
                if win.label() == "main" && matches!(event, WindowEvent::Destroyed) {
                    win.app_handle().exit(0)
                }
            })
            .run(tauri::generate_context!())
            .expect("DriftChat startup failed")
    }
}
#[cfg(feature = "desktop")]
fn main() {
    desktop::launch()
}
