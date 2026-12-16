#![cfg_attr(
    all(not(debug_assertions), target_os = "windows"),
    windows_subsystem = "windows"
)]
mod rpc;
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
    }

    #[tauri::command]
    fn session(app: AppHandle, state: State<StateData>, generation: u32, enabled: bool) {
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
    fn subscribe(state: State<StateData>, guild: String, channel: String) {
        if let Some(s) = state.current.lock().unwrap().as_ref() {
            let _ = s.select.send((guild, channel));
        }
    }
    #[tauri::command]
    fn global_keys(state: State<StateData>) -> bool {
        state.global.load(Ordering::Relaxed)
    }
    fn reset(app: &AppHandle) -> tauri::Result<()> {
        let overlay = app.get_webview_window("overlay").unwrap();
        if let Some(m) = app.get_webview_window("main").unwrap().current_monitor()? {
            let a = m.work_area();
            let scale = m.scale_factor();
            overlay.set_size(LogicalSize::new(400., 440.))?;
            overlay.set_position(PhysicalPosition::new(
                a.position.x + a.size.width as i32 - (430. * scale) as i32,
                a.position.y + (50. * scale) as i32,
            ))?;
        }
        Ok(())
    }
    #[tauri::command]
    fn overlay(app: AppHandle, visible: bool, locked: bool, restore: bool) -> Result<(), String> {
        let w = app.get_webview_window("overlay").ok_or("overlay")?;
        let change = || -> tauri::Result<()> {
            if restore {
                reset(&app)?
            }
            w.set_ignore_cursor_events(locked)?;
            if visible {
                if !w.is_visible()? {
                    w.show()?
                }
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
    fn save_geometry(app: &AppHandle) -> Option<()> {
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
                subscribe,
                overlay,
                global_keys
            ])
            .setup(|app| {
                if restore_geometry(app.handle()).is_none() {
                    let _ = reset(app.handle());
                }
                let overlay = app.get_webview_window("overlay").unwrap();
                let _ = overlay.set_ignore_cursor_events(true);
                let _ = overlay.set_focusable(false);
                if app
                    .handle()
                    .plugin(tauri_plugin_global_shortcut::Builder::new().build())
                    .is_ok()
                {
                    let keys = app.global_shortcut();
                    let ok = [
                        "Ctrl+Alt+O",
                        "Ctrl+Alt+L",
                        "Ctrl+Alt+ArrowUp",
                        "Ctrl+Alt+ArrowDown",
                    ]
                    .into_iter()
                    .enumerate()
                    .all(|(index, key)| {
                        keys.on_shortcut(key, move |app, _, ev| {
                            if ev.state() == ShortcutState::Pressed {
                                let _ = app.emit_to("main", "hotkey", index);
                            }
                        })
                        .is_ok()
                    });
                    if !ok {
                        let _ = keys.unregister_all();
                    }
                    app.state::<StateData>().global.store(ok, Ordering::Relaxed);
                }
                Ok(())
            })
            .on_window_event(|win, event| {
                if win.label() == "main" && matches!(event, WindowEvent::CloseRequested { .. }) {
                    save_geometry(win.app_handle());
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
