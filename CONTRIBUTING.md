# Help improve DriftChat

The offline demo lets you test layout, themes, shortcuts and translations without an invitation. For live chat, [request beta access](mailto:zealousplabs@gmail.com?subject=DriftChat%20beta).

## Send feedback

- [Report a bug](https://github.com/zealousplabs/DriftChat/issues/new?template=bug.yml) with the version, OS, package type, steps and expected result. On Linux include X11 or Wayland if known.
- [Suggest a feature](https://github.com/zealousplabs/DriftChat/issues/new?template=feature.yml) with a concrete use case. Search existing issues first to avoid duplicates.
- [Report security or privacy problems privately](SECURITY.md). Never post credentials, private messages, Discord IDs or unredacted screenshots. Use **Try demo** for public recordings.

## Documentation and translations

The guides are available in [English](README.md), [العربية](README.ar.md), [Español](README.es.md) and [Français](README.fr.md). Check button names against the [interface translations](ui/i18n.js). When a release changes, check every download link, the version label and [checksums](docs/SHA256SUMS.txt). Keep the tester requirement visible in each language.

## Testing changes

Start with the [build guide](docs/BUILD.md). Run these checks from the project root.

```sh
node tests/ui.cjs
cargo test --locked --no-default-features
```

Describe what changed and what you tested. For changes to the overlay, try moving the window, enabling click-through and clearing the display with Ctrl + Alt + H. Check light and dark themes and Arabic layout. Identify any platforms you could not test.

See the [terms](TERMS.md) for software and branding permissions.
