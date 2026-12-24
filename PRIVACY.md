# DriftChat Privacy Policy

ZealousP Labs · Development version · 25 December 2026
Contact: zealousplabs@gmail.com

## What reaches us

DriftChat processes chat on your device. The desktop app sends no messages, account details, game activity or usage reports to ZealousP Labs. We operate no DriftChat chat relay, analytics service or advertising network. We do not sell or train models on your messages. You do not need a ZealousP Labs account.

The app still processes information to work. Live chat requires Discord. Optional network features and links are described below.

## Discord connection

When you choose Connect, the app requests Discord's rpc and messages.read permissions. These are broad permissions for the local client and channels you can access. DriftChat uses them to list servers and channels and subscribe to new messages for your selection, including any channels you pin. It does not post messages for you.

The app communicates with Discord desktop over local IPC. It sends the authorization code and PKCE verification data directly to Discord for an access token. The app holds credentials in memory and does not intentionally save them to disk. Discord controls your account and authorization records.

To display and filter chat, the app processes account, server, channel and author IDs, names, message content, mentions, reply details, avatar and emoji identifiers, attachment information, bot flags and available color data. Messages are buffered temporarily in memory. The overlay retains up to 40 entries until they expire, scroll out or are cleared. Setting expiry to zero keeps entries until replaced or cleared. DriftChat creates no chat history database. Clear chat, hide the overlay, disconnect or quit to clear the display. Disconnect stops the live session. To withdraw permission, deauthorize DriftChat in Discord's Authorized Apps settings.

## Local storage and controls

Preferences, language, shortcuts, filters, themes, profile names, game rules and window geometry may persist locally across restarts. If you choose favorites or Remember channel, the app saves relevant IDs and, for favorites, server and channel names locally under your Discord account ID. Pins are session only. A successful update check saves its time, mode and available version locally. Anyone with access to your computer account may see saved information.

Remove individual favorites or profiles in the main window. Disable Remember channel to clear remembered selections. Settings → Privacy → Clear local settings removes the app's web storage, including filters, rules, shortcuts and favorites for all accounts on this device. It disconnects and reloads the panel. This does not erase operating system files, exported themes, browser caches, Discord records or your startup entry. Disable launch at login separately in Settings. To remove remaining geometry and cached files, quit the app and remove DriftChat's app-specific configuration and webview data for app.zealousplabs.driftchat from your operating system. Never delete shared browser or Discord data.

If enabled, proximity hiding compares the pointer position with the overlay locally. Automatic profile switching checks the foreground executable name on Windows or the active window class on X11. The app matches these in memory against rules you enter. It does not record an activity history. Disable either feature in Gaming. Stream Deck integration uses keyboard shortcuts.

## Network connections and sharing

- Discord GIFs are on by default for GIF attachments and previews served through Discord’s media hosts. External GIF and AVIF links are off by default. If enabled, DriftChat may automatically request a GIF, animated image, video or preview page from Tenor, Klipy, GIPHY or another external host linked in chat. That host can see your IP address and the requested URL, including any tracking identifiers in the link. DriftChat keeps recent previews in memory. Turn off this option in Messages or enable performance mode to stop new requests.
- Discord receives sign-in requests. Profile pictures, custom emoji and optional image previews load directly from Discord's CDN. Requests can reveal an IP address, requested resource identifiers and technical details to Discord. The system webview may cache assets. Disable those features or use performance mode to stop new media loads.
- Manual and optional daily update checks contact GitHub for release metadata. Private checks use your installed GitHub CLI and its authentication. GitHub can see the repository request and technical connection information. The app sends no chat content with these checks.
- Website, support and release links open in your browser. Those sites have their own policies. Discord, GitHub and other providers may process data outside your country.
- Screen sharing or recording may reveal the overlay. Check what is visible before going live. Theme export creates text for you to copy. It excludes chat, filters, account IDs and game rules.

## Requests and changes

For access, correction, deletion or privacy concerns, email zealousplabs@gmail.com. If you email us, we receive your address and what you choose to send. We use this for support and keep it only as needed to resolve the request or meet legal obligations. Do not send passwords, tokens or private chat logs. We cannot remotely erase device-only files. We can guide you through removal. Contact Discord or GitHub directly about information they control.

Use DriftChat only if you are eligible to use Discord where you live. We will update the date and publish revised notices with the app when practices change.
