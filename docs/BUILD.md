# Build DriftChat

Install stable Rust, Node.js for the UI tests, and the platform [Tauri 2 prerequisites](https://v2.tauri.app/start/prerequisites/). Run from the repository root on the target OS. The UI ships as local files and needs no frontend build.

```sh
node tests/ui.cjs
cargo test --locked --no-default-features
cargo build --locked --release
```

Use the matching command after compiling.

| Target | Bundle command |
| --- | --- |
| Windows x64 | `npx --yes @tauri-apps/cli@2.13.1 bundle --bundles nsis` |
| Linux x64 | `NO_STRIP=1 APPIMAGE_EXTRACT_AND_RUN=1 npx --yes @tauri-apps/cli@2.13.1 bundle --bundles appimage` |

Look under `target/release/bundle`. The [desktop workflow](../.github/workflows/build.yml) lists Linux packages, runs checks, applies distribution filenames and generates SHA-256 hashes. Use its manual trigger to rebuild expired artifacts. Rebuilt checksums may differ. Run `cargo audit` with cargo-audit installed for an updated advisory check.

For forks, register your own Discord application and configure the ID and redirect in [rpc.rs](../src/rpc.rs). Keep the redirect in the token exchange only. Never embed a client secret. The application icon, in-app logo and Discord portal icon are separate assets.
