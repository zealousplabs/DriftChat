"""Register only four accelerator combinations. Fall back to Qt within the panel."""

import sys
import os
from PySide6.QtCore import QAbstractNativeEventFilter, QTimer
from PySide6.QtGui import QShortcut, QKeySequence
from PySide6.QtWidgets import QApplication

KEYS = ["O", "L", "Up", "Down"]


class Hotkeys(QAbstractNativeEventFilter):
    def __init__(self, panel, callbacks):
        super().__init__()
        self.callbacks = callbacks
        self.ids = []
        self.display = None
        self.shortcuts = []
        self.clock = QTimer(panel)
        self.global_ok = False
        try:
            if sys.platform == "win32":
                import ctypes

                self.api = ctypes.windll.user32
                for i, key in enumerate([79, 76, 38, 40]):
                    if not self.api.RegisterHotKey(None, 300 + i, 0x4003, key):
                        raise RuntimeError
                    self.ids.append(300 + i)
                QApplication.instance().installNativeEventFilter(self)
            elif (
                sys.platform.startswith("linux")
                and QApplication.platformName() == "xcb"
                and os.getenv("XDG_SESSION_TYPE") != "wayland"
            ):
                from Xlib import X, XK, display

                self.display = d = display.Display()
                root = d.screen().root
                errors = []
                self.codes = {}
                for key, action in zip(KEYS, callbacks):
                    code = d.keysym_to_keycode(
                        XK.string_to_keysym(key.lower() if len(key) == 1 else key)
                    )
                    if not code:
                        raise RuntimeError
                    self.codes[code] = action
                    for extra in (0, X.LockMask, X.Mod2Mask, X.LockMask | X.Mod2Mask):
                        root.grab_key(
                            code,
                            X.ControlMask | X.Mod1Mask | extra,
                            False,
                            X.GrabModeAsync,
                            X.GrabModeAsync,
                            onerror=lambda *args: errors.append(1) or True,
                        )
                d.sync()
                if errors:
                    raise RuntimeError
                self.clock.timeout.connect(self.poll)
                self.clock.start(50)
            else:
                raise RuntimeError
            self.global_ok = True
        except Exception:
            self.close()
            for key, action in zip(KEYS, callbacks):
                shortcut = QShortcut(QKeySequence("Ctrl+Alt+" + key), panel)
                shortcut.activated.connect(action)
                self.shortcuts.append(shortcut)

    def nativeEventFilter(self, kind, message):
        if sys.platform == "win32":
            import ctypes.wintypes as wt

            msg = wt.MSG.from_address(int(message))
            if msg.message == 0x312 and msg.wParam in self.ids:
                QTimer.singleShot(0, self.callbacks[msg.wParam - 300])
                return True, 0
        return False, 0

    def poll(self):
        from Xlib import X

        while self.display.pending_events():
            event = self.display.next_event()
            if event.type == X.KeyPress and event.detail in self.codes:
                self.codes[event.detail]()

    def close(self):
        self.clock.stop()
        if self.ids:
            QApplication.instance().removeNativeEventFilter(self)
            for i in self.ids:
                self.api.UnregisterHotKey(None, i)
            self.ids.clear()
        if self.display:
            self.display.close()
            self.display = None
