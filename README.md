<p align="center"><img src="banner.jpg" alt="DriftChat · ZealousP Labs" width="100%"></p>

<p align="center"><strong>English</strong> &nbsp; · &nbsp; <a href="README.ar.md">العربية</a> &nbsp; · &nbsp; <a href="README.es.md">Español</a> &nbsp; · &nbsp; <a href="README.fr.md">Français</a></p>

<h1 align="center">Keep Discord chat in view while you play or watch.</h1>
<p align="center">Follow up to four channels in a transparent overlay. Clicks pass through to your game or video.</p>

<p align="center">
  <a href="https://github.com/zealousplabs/DriftChat/releases/tag/v0.9.1"><strong>v0.9.1 · Beta</strong></a> &nbsp; · &nbsp;
  <a href="#demo">Demo</a> &nbsp; · &nbsp;
  <a href="#start">Get started</a> &nbsp; · &nbsp;
  <a href="#faq">Help</a> &nbsp; · &nbsp;
  <a href="docs/USAGE.md">User guide</a>
</p>

> [!IMPORTANT]
> **Beta access** — Anyone can try the offline demo. Live chat requires Discord desktop and an accepted tester invitation. [Request an invite](mailto:zealousplabs@gmail.com?subject=DriftChat%20beta)

<p align="center">
  <a href="https://github.com/zealousplabs/DriftChat/releases/download/v0.9.1/DriftChat-0.9.1-Windows-x64-Setup.exe"><img src="docs/media/get-windows.svg" width="225" alt="Download · Windows x64 (.exe)"></a>
  &nbsp;
  <a href="https://github.com/zealousplabs/DriftChat/releases/download/v0.9.1/DriftChat-0.9.1-Linux-x64.AppImage"><img src="docs/media/get-linux.svg" width="225" alt="Download · Linux x64 (.AppImage)"></a>
</p>

<p align="center">Both downloads are unsigned. <a href="docs/USAGE.md#installation-and-display-troubleshooting">Verify your download</a> · <a href="CHANGELOG.md">Release notes</a></p>

<a name="demo"></a>

## Demo

![Sample messages on Linux. Watch chat arrive, explore settings and clear the overlay.](docs/media/DriftChat-demo.gif)

Sample messages on Linux. Watch chat arrive, explore settings and clear the overlay. [Still screenshot](docs/media/overlay.jpg)

<a name="start"></a>

## Get started

1. Windows requires WebView2. Run the installer. On Linux, save the AppImage in a permanent folder, allow execution in Properties → Permissions and open it.
2. Choose **Try demo** to preview the overlay without Discord. For live chat, sign in to Discord desktop with your invited account, select **Connect to Discord**, then choose a server and a text channel.
3. Turn off **Click through** to move or resize the overlay. Turn it back on to interact with the app underneath.

## New in 0.9.1

- **GIF previews** · Discord GIFs are on by default. Enable external GIF and animated AVIF links separately in **Settings → Chat tools → Messages**. [Preview limits and privacy](docs/USAGE.md#gif-previews)
- **Close to tray** · Click × to keep the overlay running. A short notice shows how to reopen DriftChat. Choose **Quit** from the tray menu to exit. Without a supported tray, × exits.
- **Optional widening** · The overlay keeps its width as you change text size. Turn on automatic widening under **Settings → Desktop**, where you can also disable closing to the tray.

## Make it yours

| Chat tools | Gaming profiles |
| --- | --- |
| [![Chat tools](docs/media/tools.png)](docs/media/tools.png) | [![Gaming profiles](docs/media/gaming.png)](docs/media/gaming.png) |
| Filter bots and keywords, highlight mentions and adjust text size, spacing and opacity. | Save a layout for each game, switch profiles or assign a shortcut to your Stream Deck. |

**Mix channels.** Select ＋ to pin up to three channels alongside your current one. The star saves a favorite without subscribing.

**Choose your look.** Switch between light and dark mode, choose an accent and set the background to zero for floating text.

| Default shortcut | Action |
| --- | --- |
| <kbd>Ctrl + Alt + O</kbd> | Show or hide the overlay |
| <kbd>Ctrl + Alt + L</kbd> | Toggle click-through |
| <kbd>Ctrl + Alt + H</kbd> | Hide and clear the overlay |
| <kbd>Ctrl + Alt + P</kbd> | Pause or resume incoming messages |

<a name="faq"></a>

## Common questions

<details>
<summary><strong>Do I need to add a bot to my server?</strong></summary>

No. DriftChat connects to Discord desktop on your computer. The web client alone cannot provide this connection.

</details>

<details>
<summary><strong>Why does Discord say invalid_scope?</strong></summary>

Check that the account signed in to Discord desktop has accepted the tester invitation. Downloading the app alone does not enable live access.

</details>

<details>
<summary><strong>Why is the overlay missing over my game?</strong></summary>

Try borderless or windowed mode. On Linux, Wayland can limit placement and global shortcuts. Try X11 or XWayland.

</details>

<details>
<summary><strong>Can viewers see my messages?</strong></summary>

A screen capture can include the overlay. Check your stream preview first. Ctrl + Alt + H hides and clears the overlay, but the control panel stays visible.

</details>

## Privacy

DriftChat processes messages locally. It sends no chat or usage analytics to ZealousP Labs. Discord handles authorization and Discord media. If you enable external previews, linked hosts can see your IP address and the requested URL. Optional update checks contact GitHub. Preferences and favorites stay on your device.

[Privacy policy for this version](PRIVACY.md) · [Terms](https://zealousp.com/driftchat-terms.html) · [Security review](docs/REVIEW.md) · [Report a security issue privately](SECURITY.md)

---

[Report a bug](https://github.com/zealousplabs/DriftChat/issues/new?template=bug.yml) · [Suggest a feature](https://github.com/zealousplabs/DriftChat/issues/new?template=feature.yml) · [Contribute](CONTRIBUTING.md) · [Build from source](docs/BUILD.md)

<p align="center"><a href="https://zealousp.com/#driftchat">ZealousP Labs</a> &nbsp; · &nbsp; <a href="mailto:zealousplabs@gmail.com">Support</a> &nbsp; · &nbsp; <a href="https://ko-fi.com/zealousplabs">Ko-fi</a></p>
<p align="center"><sub>Independent project by ZealousP Labs. No affiliation with or endorsement by Discord.</sub></p>
