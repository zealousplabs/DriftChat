# Security and privacy review

**DriftChat 0.9.0 · 16 December 2026**

[Source reviewed](https://github.com/zealousplabs/DriftChat/tree/3ea3794a1ce0b2e81531f8cd32a9cbd2fcf5cead) · [Build and audit evidence](https://github.com/zealousplabs/DriftChat/actions/runs/49852209693) · [Report a concern](../SECURITY.md)

**Recommendation — keep distribution limited to invited testers.** The reviewed desktop code contains no chat relay, analytics or usage reporting to ZealousP Labs. Live chat still involves sensitive messages, broad Discord permissions and third-party network requests. The builds are unsigned.

## Where information goes

| Activity | Data and destination | User control |
| --- | --- | --- |
| Connect | Local Discord IPC requests `rpc` and `messages.read`. S256 PKCE exchanges a code directly with Discord. The host uses the token in memory. | Disconnect to end the session. Revoke the grant in Discord to withdraw permission. |
| Display | Selected channel data, messages and replies pass through memory to the desktop interface. No chat history database was found. | Hide and clear with Ctrl + Alt + H. A screen recording can retain earlier frames. |
| Load pictures | Discord CDN receives resource requests and connection metadata, including IP address. The webview may cache content. | Disable avatars, emoji and previews or use performance mode to stop new media requests. |
| Remember settings | Local web storage may include IDs, channel names, filters, shortcuts and game rules. Geometry and login startup entries persist separately. | Clear local settings under Privacy. Disable startup separately and follow the [removal guide](../PRIVACY.md#local-storage-and-controls). |
| Match games | Optional checks inspect foreground executable names or X11 window classes locally. Proximity hiding checks cursor position. | Disable in Gaming. |
| Check updates | Manual or opt-in periodic checks request release metadata from GitHub, optionally via a signed-in GitHub CLI. | Leave automatic checks off. External links open in the browser. |

## Changes made during review

- Restricted privileged desktop commands to the main panel, including connection control, startup, global shortcuts, foreground detection and update checks. Separated panel and overlay webview permissions. The overlay still needs event access for display and input coordination.
- Restricted web content with a content security policy. Scripts run from bundled files, remote images are restricted to Discord's CDN, and frames, objects and form submissions are blocked. Chat text is rendered as text nodes. Inline styling remains enabled for themes.
- Changed Linux autostart writes to use exclusive temporary files with owner-only permissions and rename. AppImage startup uses the persistent image path. Windows uninstall removes a matching startup command while preserving it on update.
- Fixed a Linux initialization failure that could leave the overlay invisible. Automated Linux checks now require a visible overlay window in demo mode.

## Evidence and limits

Both desktop jobs and the dependency audit passed. The downloaded ZIP hashes matched GitHub’s artifact digests, and the two enclosed packages matched their [checksums](SHA256SUMS.txt).

The locked dependency scan found **0 known vulnerabilities and 0 warnings** across 440 packages against 1,651 RustSec advisories. The [audit output](audit.json) records the database revision. A targeted pattern search for common private keys and provider tokens in current tracked files found no matches. This does not cover every credential format or historical commit.

Reviewed [Discord transport](../src/rpc.rs), [desktop commands](../src/desktop.rs), [host](../src/main.rs), [startup](../src/features.rs), [webview permissions](../tauri.conf.json) and UI rendering, settings and update paths. The workflow runs UI tests, locked core tests, a Windows install/launch/uninstall check and Linux desktop recordings under X11. AppImage testing uses extraction mode. No live Discord login, traffic capture, penetration test, legal assessment, clean-machine compatibility matrix or independent audit was performed. The dependency scan excludes system webviews, packaging tools and runner images.

## Before wider distribution

1. Confirm Discord approval and test consent, rejection, revocation and reconnect with an account outside the tester list. Check network traffic with optional features both on and off.
2. Sign packages and authenticate checksums through a separate trusted channel. Pin CI actions to reviewed revisions. A checksum alone cannot establish publisher identity.
3. Treat local IPC as a trust boundary. Linux checks the peer user ID. Windows opens Discord's named pipe by name. Neither authenticates Discord's executable. Assess endpoint impersonation and restrict event routing further before expanding access.
4. Test cache removal and startup cleanup on physical Windows and Linux desktops, including KDE Wayland. Verify the overlay stays out of any capture intended to exclude it.
