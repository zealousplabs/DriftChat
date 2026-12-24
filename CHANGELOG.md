# DriftChat changelog

## 0.9.1 Beta · 25 December 2026

> **Live Discord chat still requires an accepted tester invitation.** Anyone can use **Try demo** offline. [Request an invitation](mailto:zealousplabs@gmail.com?subject=DriftChat%20beta).

- Discord GIF attachments and Discord-proxied previews play by default. Previews can appear after the message arrives. If playback fails, the original link stays visible.
- Direct GIF and animated AVIF links have a separate switch under **Settings → Chat tools → Messages**. External previews start off, including for testers upgrading from the combined switch. External hosts can see your IP address and the requested URL. Performance mode skips previews.
- Closing the panel keeps DriftChat in the system tray and shows a brief reminder. Choose **Quit** from the tray menu to exit. Closing exits normally on desktops without a supported tray.
- **Settings → Desktop** lets you disable closing to the tray and opt in to widening the overlay when text gets larger. The default size stays 400 × 440. Use **Reset position** if a previous test build saved a wider layout.
- New controls and tray notices are available in English, Arabic, Spanish and French.

Download the unsigned Windows x64 installer or Linux x64 AppImage below. Compare its SHA-256 hash with the attached SHA256SUMS.txt before running it. [Installation guide](https://github.com/zealousplabs/DriftChat/blob/v0.9.1/docs/USAGE.md#installation-and-display-troubleshooting) · [Privacy policy](https://github.com/zealousplabs/DriftChat/blob/v0.9.1/PRIVACY.md)

## 0.9.0 Beta

One upgrade from 0.6.0 includes all three planned milestones. No intermediate installation is needed.

### 0.7 · Chat

- Custom Discord emoji with animated GIF support, direct mention highlights and available reply previews.
- Group adjacent posts, collapse repeats, hide bots, mute names or IDs and filter words. Optional timestamps and role colors when supplied by Discord.
- Optional Discord image and GIF attachment previews, disabled by default. One supported non-spoiler attachment up to 4 MiB per message. Arbitrary external URLs are never embedded.

### 0.8 · Appearance

- Custom accent, installed font name, text opacity, message bubbles, spacing, avatar and thumbnail sizes and motion duration.
- Export and import validated theme text. Save styles with your existing local overlay profiles.

### 0.9 · Gaming

- Mix up to three pinned channels with the current channel. Pins reset on disconnect.
- Stream Deck hotkey mapping, privacy hide, pause incoming chat, clear chat and cycle profiles.
- Monitor selection, proximity hiding, performance mode and optional foreground game profile rules.
- Offline terms, privacy notice and a local settings reset.
