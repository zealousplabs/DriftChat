import ctypes
import os
from pathlib import Path
import runpy

home = Path(__file__).resolve().parent
os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = str(home / "PySide6/plugins/platforms")
try:
    runpy.run_path(str(home / "app.py"), run_name="__main__")
except Exception as error:
    ctypes.windll.user32.MessageBoxW(
        None,
        f"Launch failed ({type(error).__name__}). Extract the complete archive, then retry.",
        "DriftChat",
        16,
    )
