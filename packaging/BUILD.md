# Alternative Windows x64 portable folder

Use the official Python 3.12.10 embedded amd64 zip saved as py.zip in an input directory. Download the unmodified Windows wheels there using
`python -m pip download --only-binary=:all: --platform win_amd64 --python-version 312 PySide6-Essentials==6.9.3`.

In packaging, compile with Zig 0.13 and copy the resulting launcher to the same input directory.

```
zig cc -target x86_64-windows-gnu -O2 -s -municode -Wl,--subsystem,windows launcher.c icon.rc -o DriftChat.exe
```

From the repository root run `python packaging/portable.py INPUT_DIRECTORY dist/DriftChat` with a fresh output directory. Zip the entire DriftChat directory. Launch DriftChat.exe after extraction.
