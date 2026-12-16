![DriftChat by ZealousP Labs](banner.jpg)

# DriftChat

**Follow Discord chat over games and videos.** Pin up to four channels in one transparent window. Keep the mouse focused on your game, or unlock the overlay to move and resize it.

**0.9.0 · Prerelease · Windows and Linux x64**

[Download](#download) · [Watch the demo](https://github.com/zealousplabs/DriftChat/raw/refs/heads/main/docs/media/DriftChat-demo.mp4) · [User guide](docs/USAGE.md) · [Release notes](CHANGELOG.md) · [Privacy](https://zealousp.com/driftchat-privacy.html)

> **Beta access** — Choose **Try demo** to explore offline. Live chat requires Discord desktop and an accepted tester invitation. [Request beta access](mailto:zealousplabs@gmail.com?subject=DriftChat%20beta).

[![DriftChat showing the control panel and transparent overlay with sample messages](docs/media/overlay.jpg)](docs/media/DriftChat-demo.mp4)

[Watch the 19-second walkthrough (MP4)](https://github.com/zealousplabs/DriftChat/raw/refs/heads/main/docs/media/DriftChat-demo.mp4) · Recorded on Linux using sample messages. See chat arrive, explore settings and hide the overlay.

## Download

Download your package directly from [GitHub Releases](https://github.com/zealousplabs/DriftChat/releases/tag/v0.9.0). Both builds are unsigned. Compare the file with the [published SHA-256 checksums](docs/SHA256SUMS.txt) before running it.

| Package | Getting started |
| --- | --- |
| [Windows installer](https://github.com/zealousplabs/DriftChat/releases/download/v0.9.0/DriftChat-0.9.0-Windows-x64-Setup.exe) | Run **DriftChat-0.9.0-Windows-x64-Setup.exe**. Installs for your Windows account. Requires Microsoft Edge WebView2. |
| [Linux AppImage](https://github.com/zealousplabs/DriftChat/releases/download/v0.9.0/DriftChat-0.9.0-Linux-x64.AppImage) | Move the AppImage to a permanent folder. In Properties → Permissions, allow execution, then open the file. |

<details>
<summary>Verify the download</summary>

Run the command for your platform in your download folder and compare the result to the [checksum list](docs/SHA256SUMS.txt). If the hash differs, discard the download.

**Windows PowerShell**

```powershell
Get-FileHash .\DriftChat-0.9.0-Windows-x64-Setup.exe -Algorithm SHA256
```

**Linux**

```sh
sha256sum DriftChat-0.9.0-Linux-x64.AppImage
```

</details>

Prefer the terminal on Linux?

```sh
chmod +x DriftChat-0.9.0-Linux-x64.AppImage
./DriftChat-0.9.0-Linux-x64.AppImage
```

Built on Ubuntu 24.04. If FUSE is unavailable, add `--appimage-extract-and-run`. Wayland can restrict placement, shortcuts and mouse pass-through. Try an X11 session or launch with `GDK_BACKEND=x11` on XWayland. Use borderless mode if a fullscreen game covers the overlay.

[Portable builds and test results](https://github.com/zealousplabs/DriftChat/actions/runs/49852209693) · [Latest desktop builds](https://github.com/zealousplabs/DriftChat/actions/workflows/build.yml). GitHub Actions downloads expire.

## Connect in three steps

1. Open Discord desktop and sign in with your invited account.
2. Select **Connect to Discord** and review the requested permissions. Choose a server and text channel.
3. Turn off **Click through** to position the overlay. Turn it back on, then minimize the panel to the tray. Closing the panel quits DriftChat.

If Discord returns `invalid_scope`, check that the signed-in account accepted the tester invitation.

## Set up your overlay

| Chat tools | Gaming and shortcuts |
| --- | --- |
| [![Chat filters, custom colors and message spacing](docs/media/tools.png)](docs/media/tools.png) | [![Game profiles and Stream Deck controls](docs/media/gaming.png)](docs/media/gaming.png) |
| Filter bots and keywords, highlight mentions and tune text size, spacing and opacity. | Save layouts, switch profiles by game and bind controls to a keyboard or Stream Deck. |

Choose light or dark mode and a custom accent. The interface supports **English · العربية · Español · Français**.

| Default shortcut | Action |
| --- | --- |
| Ctrl + Alt + O | Show or hide the overlay |
| Ctrl + Alt + L | Toggle click-through |
| Ctrl + Alt + H | Hide and clear the overlay |
| Ctrl + Alt + P | Pause or resume incoming messages |

[All shortcuts, profiles and desktop settings →](docs/USAGE.md)

## Privacy and security

DriftChat processes chat locally and sends no messages or usage analytics to ZealousP Labs. Discord handles authorization and requested media. Optional update checks contact GitHub. Saved preferences and favorites stay on the device. A screen capture may include the overlay.

[Privacy policy](https://zealousp.com/driftchat-privacy.html) · [Terms of service](https://zealousp.com/driftchat-terms.html) · [Security review](docs/REVIEW.md) · [Report a security issue](SECURITY.md) · [Build from source](docs/BUILD.md)

---

[ZealousP Labs](https://zealousp.com/) · [Support](mailto:zealousplabs@gmail.com) · [Ko-fi](https://ko-fi.com/zealousplabs)
