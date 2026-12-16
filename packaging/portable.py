"""Assemble an x64 portable folder from a launcher, Python embed ZIP and pinned wheels."""

from pathlib import Path
import shutil
import sys
import zipfile

inputs = Path(sys.argv[1])
dest = Path(sys.argv[2])
runtime = dest / "runtime"
runtime.mkdir(exist_ok=True, parents=True)
for pattern in [
    "py.zip",
    "pyside6_essentials-6.9.3-*-win_amd64.whl",
    "shiboken6-6.9.3-*-win_amd64.whl",
]:
    with zipfile.ZipFile(next(inputs.glob(pattern))) as z:
        for name in z.namelist():
            if name.startswith("PySide6/"):
                if name.endswith(".pyd") and Path(name).stem not in [
                    "QtCore",
                    "QtGui",
                    "QtWidgets",
                    "QtNetwork",
                ]:
                    continue
                if (
                    name.startswith("PySide6/Qt6")
                    and name.endswith(".dll")
                    and Path(name).stem
                    not in [
                        "Qt6Core",
                        "Qt6Gui",
                        "Qt6Widgets",
                        "Qt6Network",
                        "Qt6OpenGL",
                        "Qt6Svg",
                    ]
                ):
                    continue
                if (
                    name.startswith("PySide6/plugins/")
                    and "/platforms/qwindows.dll" not in name
                    and "/imageformats/qico.dll" not in name
                ):
                    continue
                if name.startswith(
                    (
                        "PySide6/qml/",
                        "PySide6/translations/",
                        "PySide6/include/",
                        "PySide6/typesystems/",
                    )
                ):
                    continue
                if name.endswith(
                    (".exe", ".lib", ".pyi", "opengl32sw.dll", "pyside6qml.abi3.dll")
                ):
                    continue
            z.extract(name, runtime)
for file in [
    "app.py",
    "words.py",
    "gateway.py",
    "keys.py",
    "design.py",
    "packaging/start.py",
]:
    shutil.copy(file, runtime)
shutil.copy(inputs / "DriftChat.exe", dest)
shutil.copy("README.md", dest)
shutil.copytree("notices", dest / "notices", dirs_exist_ok=True)
