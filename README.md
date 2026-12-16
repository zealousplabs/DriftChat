# DriftChat 0.2.3 · RPC beta

A read-only floating Discord text feed for Windows and Linux. Inspired by [Ghost Chat](https://github.com/Enubia/ghost-chat). An independent Python / Qt desktop app.

## Try it

- Windows 10 or 11 x64 — extract the source ZIP, install [Python 3.12 x64](https://www.python.org/downloads/windows/) with the Python launcher, then double-click **Start-Windows.cmd**. The first run needs internet for dependencies. If using the GitHub Actions Windows artifact, extract the entire folder and run **DriftChat.exe** with its _internal folder beside it.
- Linux x86-64 — extract the binary archive, open a terminal inside the extracted folder and run `./DriftChat --demo`. The local build targets modern distributions with glibc 2.41 or newer. For older systems use the source or the Ubuntu build.
- Linux from source — use Python 3.12 or 3.13 with venv and pip. In this folder run `bash start-linux.sh --demo`. To select an interpreter use `PYTHON=python3.13 bash start-linux.sh`. On Debian/Ubuntu you may need python3-venv, libegl1, libgl1, libxcb-cursor0 and libxkbcommon-x11-0.

Choose **Try demo**. Uncheck **Click through** to drag the panel or resize from its bottom right. Recheck it to remove the frame and pass mouse clicks to the video or game. Set **Background** to 0% for text alone. **Fade after** at zero keeps messages until they scroll away. Minimize the controls to watch. Restore them to hide or adjust the overlay. Closing controls quits.

Use a windowed or borderless player. Exclusive fullscreen can cover desktop overlays. On KDE Plasma Wayland, placement, stacking and click-through depend on the compositor. Try `QT_QPA_PLATFORM=xcb ./DriftChat` under XWayland or use a Plasma X11 session with compositing. Use Reset position if the overlay moves off screen.

## Connect Discord desktop — experimental RPC

This build replaces the bot integration. No bot invite, pasted token, client secret or hosted relay is used. Discord must allow the application to use **rpc** and **messages.read**. Creating an app or joining its tester list does not guarantee either permission.

1. This build is preconfigured for DriftChat (Application ID 1582642643450593342). The application owner must add `http://127.0.0.1:38473/callback` under [OAuth2](https://discord.com/developers/applications/1582642643450593342/oauth2) → Redirects → Add Redirect and save changes once. Testers can then go straight to step 2. Developers making an independent fork should replace APP_ID in gateway.py with their own public Application ID.
2. Keep the official Discord desktop app open, signed in under the account testing DriftChat. A browser tab alone cannot supply local IPC. For an unapproved app, use an authorized tester account. If the portal offers a tester invite, accept it with that account.
3. Start DriftChat. Paste the public ID if the field is shown. Click **Connect to Discord**, check the authorization prompt and approve only if you trust the application. The requested read scope can cover all client channels. DriftChat requests live notifications for one selected channel at a time.
4. Choose a server, then a text channel. Wait for **Listening for new messages**. Send a fresh message in Discord, then switch channels and check that the previous channel stays off the overlay. Click **Disconnect** to stop the session.

### Connection diagnostics

- **Discord desktop not found** — start Discord in the same desktop session and with the same privileges. On Linux try a native Discord installation if Flatpak isolation prevents IPC.
- **Handshake failed** — confirm the public Application ID and restart Discord.
- **AUTHORIZE rejected** — confirm the consent prompt, tester eligibility and Discord partner permissions. If Discord restricts access, get authorization from Discord before distributing. A bot token cannot fix this.
- **OAuth exchange failed** — check your developer application configuration and whether the RPC authorization code is accepted for public-client PKCE exchange. Only the HTTPS token exchange includes the registered redirect URI. The desktop AUTHORIZE command omits it. The code is expected over local RPC. Compatibility requires a live test.
- **AUTHENTICATE**, **GET_GUILDS**, **GET_CHANNELS** or **SUBSCRIBE** errors — report the stage, numeric error code and sanitized error text. Never send authorization codes, tokens, secrets or private chat content.
- If the app disconnects or access expires, click Connect again. Disconnect closes IPC. To revoke the app's grant, use Discord's Authorized Apps settings.

### Privacy and limitations

DriftChat uses local named pipes on Windows and Unix sockets on Linux. It exchanges the authorization code directly with Discord over HTTPS using S256 PKCE and authenticates via IPC. It saves the public application ID and overlay preferences locally. It does not save access tokens, refresh tokens or message logs. Desktop capture may reveal private chat. Check what is visible before streaming.

Only new text/announcement posts are displayed. No history, threads, DMs, inline media, edits or deletion sync. Custom emoji appear as names. Posts are shortened to 450 characters and clipped to fit. The last 60 queued messages and 40 display entries are kept in memory during bursts. Older entries drop first.

The protocol tests use simulated replies. A real desktop handshake, OAuth consent, channel access and actual overlay interaction must be verified on each target OS. See [Discord RPC](https://docs.discord.com/developers/topics/rpc) and [OAuth scopes](https://docs.discord.com/developers/topics/oauth2).

## Put it on GitHub

Install [Git](https://git-scm.com/) and [GitHub CLI](https://cli.github.com/). Set your Git author name and email, then run `gh auth login` with repository and workflow access. From a fresh extraction run `py -3.12 publish.py` on Windows or `python3 publish.py` on Linux. This creates a **private** repository called DriftChat and pushes the listed project files. Review the files before publishing. If you prefer a different name or visibility, edit publish.py first.

The first push triggers **Actions → Desktop builds**. Open the completed run to download the Windows or Linux artifact. No Discord secrets belong in Actions. Builds are unsigned. Review dependency licenses including Qt/PySide LGPL requirements before public redistribution.

## Development

Run these commands in a Python 3.12 virtual environment.

```sh
python -m pip install -r requirements.txt pyinstaller
python -m unittest
python app.py --demo
python -m PyInstaller --noconfirm --windowed --onedir --name DriftChat app.py
```

Build on each target OS. Test a real channel switch, disconnect, high-volume chat and mouse pass-through on your desktop before streaming.
