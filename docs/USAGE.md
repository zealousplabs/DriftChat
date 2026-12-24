# Using DriftChat

1. **Mix channels.** While listening, select ＋ to keep a channel visible. Switch servers or channels. Click the pinned label to unpin it. A star saves a favorite without subscribing.
2. **Tune chat.** In Settings → Chat tools, choose timestamps, media, filters, grouping and colors. Type an installed font name. Export fills the theme field with JSON to copy. Paste a theme there and select Import. Themes omit account data, filters and network preferences.
3. **Play.** Select a monitor and a position. Save a profile. In Gaming, match a Windows executable name or X11 WM_CLASS to that profile, then enable automatic switching. Linux needs xprop and an X11 session. Matching is case insensitive. The last profile stays active until another match or manual change. Performance mode stops motion, shadows and new remote media loads. Proximity hiding works with click-through on and performance mode off.
4. **Stream Deck.** Assign a System → Hotkey action to a key on your Stream Deck and record the matching combination shown in Gaming. This uses global shortcuts. No plugin or local network service is needed. Pause drops incoming posts while existing rows continue to expire. Privacy hide clears and hides the overlay. It cannot hide the control panel or undo recordings.
5. **Privacy.** Read both documents offline in Settings → Privacy. Turn off Remember channel or clear local settings at any time.

Discord may omit reply, color or attachment fields. The app skips missing details. Wayland can restrict foreground detection, cursor position, global keys and window positioning.

## Installation and display troubleshooting

Download the [Windows installer or Linux AppImage](https://github.com/zealousplabs/DriftChat/releases/tag/v0.9.1) from the release assets. Both packages are unsigned. Avoid unofficial mirrors. Compare the hash with the [v0.9.1 checksums](https://github.com/zealousplabs/DriftChat/releases/download/v0.9.1/SHA256SUMS.txt) before you run the file. If it differs, discard the file.

**Windows x64** requires WebView2. Open PowerShell in your download folder.

```powershell
Get-FileHash .\DriftChat-0.9.1-Windows-x64-Setup.exe -Algorithm SHA256
```

Once verified, run the installer for your Windows account.

**Linux x64** was built on Ubuntu 24.04. Move the file to a stable location before enabling startup at login. In that folder, check the hash first.

```sh
sha256sum DriftChat-0.9.1-Linux-x64.AppImage
```

Then enable execution and launch it.

```sh
chmod +x DriftChat-0.9.1-Linux-x64.AppImage
./DriftChat-0.9.1-Linux-x64.AppImage
```

If FUSE is unavailable, run the AppImage with `--appimage-extract-and-run`. If Wayland restricts placement or shortcuts, try `GDK_BACKEND=x11 ./DriftChat-0.9.1-Linux-x64.AppImage` with XWayland or use a composited X11 session. An exclusive fullscreen game can cover the overlay. Try borderless or windowed mode.

For portable archives, use the artifacts from the [desktop workflow](https://github.com/zealousplabs/DriftChat/actions/workflows/build.yml) for the matching commit. GitHub requires sign-in for artifacts and they expire.

## Desktop controls

- **Tray** — Closing the panel with × keeps the overlay running and shows a four-second reminder. Open the tray menu to restore DriftChat or quit. Turn off **Settings → Desktop → Minimize to tray on close** to quit with ×. Closing quits on desktops without a supported tray. Linux needs an AppIndicator host and gdbus.
- **Width** — Settings → Desktop → Widen overlay with text size is off by default. Turn it on to expand the overlay as text grows. Turn it off to keep the current width. Reset position restores 400 × 440 when widening is off.
- **Startup** — In Settings → Desktop, enable starting minimized at sign-in. This uses your Windows user Run entry or Linux XDG autostart. Keep the executable in a stable location. Turn this off before moving or deleting the app. Discord authorization stays manual.
- **Favorites** — While listening, click the star. Pick a saved channel to switch servers and channels together. The × beside the favorites list removes that favorite. Names and IDs are saved locally per Discord account, separately from Remember channel.
- **Profiles** — Set the overlay style, drag and resize it, then use Save as. Select a profile to restore its appearance, size and position. Save updates the selected profile. Delete requires a second click. Profiles never change the Discord account, channel, language or shortcuts.
- **Position** — The nine arrows and center button place the overlay on the selected monitor. Reset position restores the default size and top-right placement.
- **Updates** — Check now or opt into daily checks while DriftChat is running. For this public repository, leave **Use GitHub CLI** off. No GitHub sign-in is required for public update checks. DriftChat uses the standard GitHub CLI installation (Program Files on Windows, /usr/bin or /usr/local/bin on Linux). With that option off, checks use the public GitHub Releases API. A banner links to newer published versions, including betas. Checks do not install files or send chat data. GitHub Actions builds do not count as releases.

## Make it yours

Switch off **Click through** to drag the top bar or resize from the bottom right. Turn it back on to pass clicks through. Choose a background of zero for text alone. Fade after at zero keeps messages on screen until they scroll out. Settings includes English, العربية, Español and Français, light and dark modes, five accents, font options, colored names, initials, outlines, shadows and motion. Chat preview uses examples. Minimize the control panel while watching. Closing it quits both windows.

In **Settings → Shortcuts**, select an action and press a new combination. Use Ctrl or Alt with a letter, number, arrow, Space, Home, End, Page Up, Page Down or Insert. Function keys also work alone. Esc cancels, Delete clears a binding and Reset shortcuts restores the defaults. Each binding is saved locally. If a shortcut is unavailable globally, the panel lists it as in-app only.

Settings also links to [ZealousP Labs](https://zealousp.com/) and [Ko-fi](https://ko-fi.com/zealousplabs) in your default browser.

The header logo follows the accent. The installed icon and Discord consent logo stay orange. **Profile pictures** loads 64 px images from Discord’s CDN when an author has a custom avatar. Initials appear while loading and when a picture is unavailable. Switch off profile pictures to stop avatar requests and choose initials or text alone. Demo messages use initials.

| Default shortcut | Action |
| --- | --- |
| Ctrl + Alt + O | Show or hide |
| Ctrl + Alt + L | Toggle click-through |
| Ctrl + Alt + H | Privacy hide |
| Ctrl + Alt + P | Pause or resume incoming messages |
| Ctrl + Alt + C | Clear chat |
| Ctrl + Alt + N | Next profile |
| Ctrl + Alt + ↑ / ↓ | Adjust background opacity |

If system shortcuts are unavailable the panel offers local shortcuts. Compositor rules may limit overlay stacking, global shortcuts or mouse pass-through. Use windowed or borderless playback if exclusive fullscreen hides the overlay.

## Architecture and privacy

The desktop host, OAuth PKCE, Discord IPC, subscriptions, window controls and shortcut registration run in Rust. Tauri 2 loads local HTML, CSS and JavaScript in the system webview. No Python, Node runtime, hosted chat server or Discord bot is required. Tokio waits for IPC data and channel changes. The interface batches bursts, keeps up to 40 display entries and clips posts at 450 characters. Older messages can drop during bursts. Only new messages appear. Edits, deletions, threads, DMs and history are outside this beta.

The local app requests rpc and messages.read. These scopes give broad access. DriftChat subscribes to the selected channel and up to three session pins. It sends the OAuth code directly to Discord using S256 PKCE, keeps credentials in memory and passes only display data to the interface. Never paste tokens into the app or repository. Preferences and optional account/server/channel IDs are saved locally. Disable Remember channel to clear these IDs. Disconnect closes IPC. Revoke grants in Discord's Authorized Apps settings. Check your overlay before sharing your screen.

Automatic reconnect retries a lost desktop connection up to five times. Discord may ask for approval again. Explicit disconnect or rejected consent stops retries. For invalid_scope check that the active account accepted the tester invitation. Broad public RPC access requires Discord approval. The consent icon is managed separately in the Discord Developer Portal.


## GIF previews

Open **Settings → Chat tools → Messages**. **Discord GIFs** starts on and shows GIF attachments and picker media served through Discord. **External GIF and AVIF links** starts off. Enable it to load HTTPS .gif and .avif links and picker previews that require a direct connection to another host. Animated AVIF playback depends on the system webview. Other image attachments have a separate switch.

One GIF per message can appear, including video loops from supported Discord embeds. Some Tenor, Klipy and GIPHY links work without an embed. Support depends on what the provider returns and the codecs on your device. Redirects, unsupported media and files over 8 MiB fall back to message text. Performance mode disables previews.

Enabling external previews lets linked hosts see your IP address and requested URLs, even for links other people post. Only enable it in channels you trust.
