# DriftChat 0.3.0 · Private beta

Watch a Discord text channel over video or a borderless game on Windows or Linux. Messages rise from the bottom and fade. The panel has a live style preview with sample messages. The private beta uses Discord desktop RPC and requires an invited tester account. An invitation is tied to a Discord account, not the device.

## Start

- **Portable Windows x64** — extract the entire archive to a new folder. Keep the runtime folder alongside DriftChat.exe and double-click DriftChat.exe. No Python installation required. The executable is unsigned.
- **Portable Linux x64** — extract the tar.gz, enter the DriftChat folder and run `./DriftChat`. The bundled version targets recent systems with glibc 2.41 or newer. For older systems try the source launcher.
- **Source** — install Python 3.12 with the Windows launcher or Linux venv and pip. Run Start-Windows.cmd or `bash start-linux.sh` from a fresh checkout. The first launch downloads dependencies. Debian users may need python3-venv, libegl1, libgl1, libxcb-cursor0 and libxkbcommon-x11-0.

Try **Try demo** without an account. For real posts, open the official Discord desktop client with your approved account and select **Connect to Discord**. Review the permission request in Discord. Pick a server and a channel. Only new messages appear. Uncheck **Click through** to drag or resize the overlay from the bottom right. Re-enable it to interact with the app underneath. Background at 0% leaves text alone. Fade after at zero keeps messages until they scroll away. Minimize the controls while watching. Closing them quits DriftChat.

## Preferences

Settings changes apply immediately and save locally. Choose English, العربية, Español or Français. Arabic mirrors the controls. Choose light or dark mode and orange, mint, violet, blue or rose accents. Chat uses independent foreground colors for contrast. Change fonts, colored names, initials, outline, shadow and smooth scrolling. The preview uses examples, never the live channel. System fonts determine which scripts and emoji display.

| Keys | Action |
| --- | --- |
| Ctrl + Alt + O | Show or hide the overlay |
| Ctrl + Alt + L | Switch click-through on or off |
| Ctrl + Alt + ↑ / ↓ | Increase or decrease background opacity by five points |

The shortcuts card reports whether shortcuts are global. Windows and X11 support global registration. Wayland and shortcut conflicts fall back to shortcuts while the window is focused. On Plasma Wayland, placement, stacking or click-through can be restricted. Try `QT_QPA_PLATFORM=xcb ./DriftChat` under XWayland or a composited X11 session. Exclusive fullscreen may cover overlays.

After a dropped desktop connection the app can try up to five times to reconnect with increasing delays. Discord may ask for consent again. Manual disconnect and denied consent stop retries. After successful authentication the app restores the last server and channel for that account if still available. Switch off Remember channel to delete saved choices. Launching the app still requires Connect.

## Privacy and testing

The local client requests rpc and messages.read. This is broad access. DriftChat asks for new-message events in one selected text or announcement channel at a time. It contacts Discord directly for the code exchange using S256 PKCE and uses local IPC for chat. There is no DriftChat server, analytics or chat log. The app stores display preferences, window geometry and optional account/server/channel IDs locally. OAuth credentials remain in memory. Disconnect closes IPC. Revoke grants in Discord's Authorized Apps settings. Review overlays before screen sharing.

DMs, threads, history, inline media, and syncing edits or deletions are outside this beta. A deleted message may remain visible. Posts are clipped at 450 characters. The oldest entries drop first when busy (60 queued and 40 display entries). No external profile pictures are fetched. Initials can be shown instead.

## Troubleshooting

- **invalid_scope** — verify the active account accepted the application's tester invitation. The developer and an invited tester confirmed v0.2.3. Public access has not been approved.
- **Discord desktop not found** — run both applications in the same desktop session with matching privileges. Browser-only Discord has no local IPC. Flatpak isolation may affect socket discovery.
- **Authorization** — the registered redirect is `http://127.0.0.1:38473/callback`. It is used only in the HTTPS token exchange. Keep it out of IPC AUTHORIZE. Forks should use their own public APP_ID in gateway.py. Never embed a client secret or user token.
- **Reports** — include the release number, platform and error stage. Remove private identifiers and credentials. Technical messages from Discord may remain in English.

## Development

Use a Python 3.12 virtual environment. Run `python -m pip install -r requirements.txt pyinstaller`, then `python -m unittest` and `python app.py --demo`. The desktop builds workflow tests and packages on Windows and Ubuntu. The Windows CI package uses PyInstaller and needs its _internal directory. For the alternative portable launcher see packaging/BUILD.md. Follow notices/ for third-party licensing. No Discord secrets belong in CI.

Before a wider release, test real consent, channel switching, disconnection, shortcut conflicts and borderless video on both systems. Keep beta tester access separate from publication of the code. See [Discord RPC](https://docs.discord.com/developers/topics/rpc) and [Discord OAuth](https://docs.discord.com/developers/topics/oauth2).
