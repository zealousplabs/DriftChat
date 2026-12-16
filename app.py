import sys
from html import escape
from time import monotonic
from itertools import cycle

from PySide6.QtCore import Qt, QTimer, QSettings, QRect
from PySide6.QtGui import QColor, QPainter, QTextDocument, QTextOption, QGuiApplication
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QSlider,
    QCheckBox,
)

from PySide6.QtWidgets import QFrame, QStackedWidget, QScrollArea, QFontComboBox
from PySide6.QtGui import QIcon, QFont
from PySide6.QtCore import QRectF, QSize
from words import LANGS, WORDS
from keys import Hotkeys
from design import glyph, Scene, style, ACCENTS, INK
from gateway import Feed, APP_ID

COLORS = ["#52f5cf", "#ffaf89", "#c4a2ff", "#ffe17e", "#80ceff", "#ff91c7"]
DEMO = [
    ("Nova", "Did you see that?!", 0),
    ("Salem", "يا جماعة شنو صار 😂", 1),
    ("Pixel", "REPLAY REPLAY", 2),
    ("Rook", "One more round?", 3),
    ("Juno", "That was way too close 🔥", 4),
    ("Mochi", "gg everyone", 5),
]


class Overlay(QWidget):
    def __init__(self, parent=None):
        super().__init__(
            parent,
            Qt.Widget
            if parent
            else (
                Qt.Tool
                | Qt.FramelessWindowHint
                | Qt.WindowStaysOnTopHint
                | Qt.WindowDoesNotAcceptFocus
            ),
        )
        self.embedded = bool(parent)
        self.translate = lambda x: x
        self.accent = ACCENTS[0]
        if parent:
            self.setAttribute(Qt.WA_TransparentForMouseEvents)
        else:
            self.setAttribute(Qt.WA_TranslucentBackground)
            self.setAttribute(Qt.WA_ShowWithoutActivating)
            self.setMinimumSize(240, 140)
        self.rows = []
        self.offset = 0
        self.editing = not self.embedded
        self.drag = None
        self.tick = QTimer(self)
        self.tick.timeout.connect(self.advance)
        self.last = monotonic()

    def configure(self, size, opacity, lifetime):
        self.size_px, self.opacity, self.lifetime = size, opacity, lifetime
        for row in self.rows:
            row[2] = self.document(row[0])
        self.update()

    def document(self, data):
        name, text, uid = data
        doc = QTextDocument()
        doc.setDocumentMargin(0)
        opt = doc.defaultTextOption()
        opt.setWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
        doc.setDefaultTextOption(opt)
        doc.setDefaultFont(self.face)
        color = COLORS[uid % len(COLORS)] if self.colored else self.accent
        body = escape(" ".join(text.split()))
        doc.setHtml(
            f'<span style="font-size:{self.size_px}px;font-weight:600;color:{self.foreground}">'
            f'<b style="color:{color}">{escape(name)}</b> &nbsp;{body}</span>'
        )
        doc.setTextWidth(
            max(30, self.width() - 28 - (self.size_px + 12 if self.initials else 0))
        )
        return doc

    def add(self, data):
        doc = self.document(data)
        self.rows.append([data, monotonic(), doc])
        self.rows = self.rows[-40:]
        self.offset = (
            0
            if not self.motion
            else min(self.height() * 0.65, self.offset + doc.size().height() + 6)
        )
        self.advance()

    def clear(self):
        self.rows.clear()
        self.offset = 0
        self.tick.stop()
        self.update()

    def advance(self):
        now = monotonic()
        self.offset *= 0.76 ** (min(0.05, now - self.last) * 60)
        self.last = now
        if self.lifetime:
            self.rows = [r for r in self.rows if now - r[1] < self.lifetime]
        self.update()
        if self.offset > 0.4 or (self.lifetime and self.rows):
            self.tick.start(16 if self.offset > 0.4 else 50)
        else:
            self.tick.stop()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self.embedded:
            from PySide6.QtGui import QPainterPath

            clip = QPainterPath()
            clip.addRoundedRect(QRectF(self.rect()), 12, 12)
            p.setClipPath(clip)
        p.fillRect(
            self.rect(),
            QColor(7, 7, 8, max(70 if self.editing else 0, round(self.opacity * 2.55))),
        )
        if self.editing:
            p.setPen(QColor(self.accent))
            p.drawRect(self.rect().adjusted(0, 0, -1, -1))
            p.fillRect(0, 0, self.width(), 30, QColor("#121a26"))
            p.drawText(12, 20, self.translate("Drag to move"))
            p.drawText(
                self.width() - 80, self.height() - 7, self.translate("Resize") + " ◢"
            )
            p.setClipRect(0, 31, self.width(), self.height() - 54)
        y = self.height() - (26 if self.editing else 12) + self.offset
        for data, born, doc in reversed(self.rows):
            h = doc.size().height()
            y -= h
            if y < 0 and h > self.height() - 65:
                y = 34 if self.editing else 5
            if y + h < 0:
                break
            p.save()
            if self.lifetime:
                p.setOpacity(max(0, min(1, born + self.lifetime - monotonic())))
            p.translate(14, y)
            if self.initials:
                k = self.size_px + 3
                p.save()
                p.setBrush(
                    QColor(
                        COLORS[data[2] % len(COLORS)] if self.colored else self.accent
                    )
                )
                p.setPen(Qt.NoPen)
                p.drawEllipse(QRectF(0, 0, k, k))
                p.setPen(QColor("#111111"))
                f = QFont(self.face)
                f.setPixelSize(int(k * 0.6))
                f.setBold(True)
                p.setFont(f)
                p.drawText(QRectF(0, 0, k, k), Qt.AlignCenter, data[0][:1].upper())
                p.restore()
                p.translate(k + 9, 0)
            # Paint a shadow under the real text for bright video frames.
            from PySide6.QtGui import (
                QAbstractTextDocumentLayout,
                QTextCharFormat,
                QTextCursor,
            )

            layout = doc.documentLayout()
            ctx = QAbstractTextDocumentLayout.PaintContext()
            sel = QAbstractTextDocumentLayout.Selection()
            cursor = QTextCursor(doc)
            cursor.select(QTextCursor.Document)
            sel.cursor = cursor
            fmt = QTextCharFormat()
            fmt.setForeground(QColor("#ee000000"))
            sel.format = fmt
            ctx.selections = [sel]
            offsets = [(1, 2), (1, 3)] if self.shadow else []
            if self.outline:
                offsets += [(-1, 0), (0, -1), (1, 0), (0, 1)]
            for dx, dy in offsets:
                p.save()
                p.translate(dx, dy)
                layout.draw(p, ctx)
                p.restore()
            doc.drawContents(p)
            p.restore()
            if h > self.height() - 65:
                break
            y -= 6
        p.end()

    def resizeEvent(self, event):
        for row in self.rows:
            row[2] = self.document(row[0])

    def mousePressEvent(self, e):
        if self.editing:
            self.drag = (
                e.globalPosition().toPoint(),
                self.geometry(),
                e.position().x() > self.width() - 85
                and e.position().y() > self.height() - 32,
            )

    def mouseMoveEvent(self, e):
        if self.drag:
            start, box, sizing = self.drag
            delta = e.globalPosition().toPoint() - start
            if sizing:
                self.resize(box.width() + delta.x(), box.height() + delta.y())
            else:
                self.move(box.topLeft() + delta)

    def mouseReleaseEvent(self, e):
        self.drag = None

    def lock(self, locked):
        self.editing = not locked
        was_visible = self.isVisible()
        box = self.geometry()
        self.setWindowFlag(Qt.WindowTransparentForInput, locked)
        self.setGeometry(box)
        if was_visible:
            self.show()
        self.update()


class Arrow:
    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        from PySide6.QtGui import QPen

        p.setPen(QPen(QColor("#939398"), 1.6))
        x = 14 if self.layoutDirection() == Qt.RightToLeft else self.width() - 15
        y = self.height() // 2
        p.drawLine(x - 4, y - 2, x, y + 2)
        p.drawLine(x, y + 2, x + 4, y - 2)
        p.end()


class Combo(Arrow, QComboBox):
    pass


class Fonts(Arrow, QFontComboBox):
    pass


class Switch(QCheckBox):
    def sizeHint(self):
        return QSize(40, 24)

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QColor("#888888") if self.hasFocus() else Qt.NoPen)
        p.setBrush(QColor(self.accent if self.isChecked() else "#74747d"))
        p.drawRoundedRect(QRectF(1, 1, 38, 22), 11, 11)
        p.setBrush(QColor("#111111" if self.isChecked() else "#ffffff"))
        p.drawEllipse(QRectF(20 if self.isChecked() else 4, 4, 16, 16))
        p.end()


class ResponsivePage(QScrollArea):
    """Adapt to the actual widths Qt needs for the installed fonts and locale."""

    def reflow(self):
        if not self.widget() or not self.widget().layout():
            return
        row = self.widget().layout()
        required = (
            sum(row.itemAt(i).minimumSize().width() for i in range(row.count()))
            + row.spacing()
        )
        direction = (
            QHBoxLayout.Direction.TopToBottom
            if required > self.width() - 20
            else QHBoxLayout.Direction.LeftToRight
        )
        if row.direction() != direction:
            row.setDirection(direction)
            row.activate()
            self.widget().adjustSize()
        self.widget().resize(self.viewport().size().expandedTo(row.minimumSize()))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.reflow()

    def showEvent(self, event):
        super().showEvent(event)
        self.reflow()


class Panel(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("root")
        self.setWindowTitle("DriftChat 0.3.0 · Beta")
        self.settings = QSettings(
            QSettings.IniFormat, QSettings.UserScope, "DriftChat", "Overlay"
        )
        self.overlay = Overlay()
        self.feed = None
        self.next_demo = 0
        self.samples = cycle(DEMO)
        self.state = "Offline"
        self.attempts = 0
        self.restore = None
        self.keep_hidden = False
        self.retry = QTimer(self, singleShot=True)
        self.retry.timeout.connect(self.connect_rpc)
        self.strings, self.icons, self.switches = [], [], {}
        self.controls = {}
        self.colors = []
        self.index = self.settings.value("lang", 0, type=int) % 4
        self.tint = self.settings.value("tint", 0, type=int) % 5
        self.setMinimumSize(740, 450)
        self.resize(834, min(665, self.screen().availableGeometry().height() - 60))
        main = QVBoxLayout(self)
        main.setContentsMargins(22, 16, 22, 20)
        main.setSpacing(16)

        def line(layout, *widgets):
            row = QHBoxLayout()
            row.setSpacing(10)
            for w in widgets:
                if w is None:
                    row.addStretch()
                elif isinstance(w, QVBoxLayout):
                    row.addLayout(w, 1)
                else:
                    row.addWidget(w)
            layout.addLayout(row)
            return row

        def label(key, role=""):
            w = QLabel(objectName=role)
            w.setWordWrap(True)
            self.strings.append((w, key))
            return w

        def button(key, role="", toggle=False):
            w = QPushButton(objectName=role, checkable=toggle)
            w.setCursor(Qt.PointingHandCursor)
            self.strings.append((w, key))
            return w

        def card(layout, title, icon, action=None):
            box = QFrame(objectName="card")
            layout.addWidget(box)
            v = QVBoxLayout(box)
            v.setContentsMargins(18, 16, 18, 17)
            v.setSpacing(12)
            mark = QLabel()
            self.icons.append((mark, icon))
            line(v, mark, label(title, "head"), None, *([action] if action else []))
            return v

        def switch(layout, key, title, default=True, extra=None):
            w = Switch()
            w.setFixedSize(40, 24)
            w.setCursor(Qt.PointingHandCursor)
            w.setChecked(self.settings.value(key, default, type=bool))
            w.toggled.connect(self.apply)
            self.switches[key] = w
            l = label(title)
            l.setBuddy(w)
            line(layout, l, None, *([extra] if extra else []), w)
            self.strings.append((w, title))
            return w

        self.logo = QLabel()
        self.nav = QPushButton()
        self.nav.setCursor(Qt.PointingHandCursor)
        self.nav.clicked.connect(self.navigate)
        self.status = QLabel(objectName="status")
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.PlainText)
        line(
            main,
            self.logo,
            QLabel("DriftChat", objectName="title"),
            None,
            self.status,
            self.nav,
        )
        self.detail = QLabel(objectName="muted")
        self.detail.setTextFormat(Qt.PlainText)
        self.detail.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.detail.setWordWrap(True)
        self.detail.hide()
        main.addWidget(self.detail)
        self.pages = QStackedWidget()
        main.addWidget(self.pages)

        def page():
            scroll = ResponsivePage()
            scroll.setWidgetResizable(True)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
            container = QWidget()
            scroll.setWidget(container)
            self.pages.addWidget(scroll)
            row = QHBoxLayout(container)
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(16)
            cols = []
            for n in (10, 11):
                col = QVBoxLayout()
                col.setSpacing(14)
                row.addLayout(col, n)
                cols.append(col)
            return cols

        left, right = page()
        self.connect_btn = button("Connect to Discord", "go")
        source = card(left, "Discord desktop", "chat")
        source.addWidget(self.connect_btn)
        self.server, self.room = Combo(), Combo()
        for box in (self.server, self.room):
            box.setEnabled(False)
            box.setMinimumContentsLength(8)
            box.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
            source.addWidget(box)
        look = card(left, "Chat appearance", "sliders")
        for key, title, low, high, default, unit in [
            ("size", "Text size", 12, 42, 19, "px"),
            ("opacity", "Background", 0, 100, 0, "%"),
            ("life", "Fade after", 0, 90, 18, "s"),
        ]:
            slider = QSlider(Qt.Horizontal)
            slider.setRange(low, high)
            slider.setValue(self.settings.value(key, default, type=int))
            value = QLabel(objectName="status")
            self.controls[key] = slider, value, unit
            l = label(title)
            l.setBuddy(slider)
            line(look, l, None, value)
            look.addWidget(slider)
            slider.valueChanged.connect(self.apply)
        left.setStretch(1, 1)
        self.demo = button("Try demo", "flat", True)
        view = card(right, "Preview", "monitor", self.demo)
        self.scene = Scene()
        view.addWidget(self.scene, 1)
        self.sample = self.scene.chat = Overlay(self.scene)
        self.reset_btn = button("Reset position", "flat")
        floating = card(right, "Overlay", "eye", self.reset_btn)
        self.locked = switch(floating, "locked", "Click through")
        self.locked.setChecked(True)
        hint = label("Turn off to move or resize the overlay.", "muted")
        hint.setWordWrap(True)
        floating.addWidget(hint)
        self.toggle = button("Show overlay", "go", True)
        floating.addWidget(self.toggle)
        right.setStretch(0, 1)
        a, b = page()
        ui = card(a, "Interface", "gear")
        self.language = Combo()
        self.language.addItems(LANGS)
        self.language.setCurrentIndex(self.index)
        line(ui, label("Language"), None, self.language)
        self.dark = switch(ui, "dark", "Dark mode")
        ui.addWidget(label("Accent color", "muted"))
        swatches = QHBoxLayout()
        for i, color in enumerate(ACCENTS):
            sw = QPushButton()
            sw.setFixedSize(40, 34)
            sw.setCursor(Qt.PointingHandCursor)
            sw.clicked.connect(lambda _, n=i: self.recolor(n))
            swatches.addWidget(sw)
            self.colors.append(sw)
        ui.addLayout(swatches)
        conn = card(a, "Connection", "chat")
        self.auto = switch(conn, "auto", "Auto reconnect")
        self.remember = switch(conn, "remember", "Remember channel")
        self.remember.toggled.connect(self.remember_changed)
        options = card(b, "Chat style", "sliders")
        self.fonts = Fonts()
        self.fonts.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.fonts.setMinimumContentsLength(9)
        self.fonts.setMaximumWidth(195)
        self.fonts.setCurrentFont(
            QFont(self.settings.value("font", self.font().family()))
        )
        self.fore = Combo()
        self.fore.addItems(["White", "Cream", "Mint"])
        self.fore.setCurrentIndex(self.settings.value("fore", 0, type=int) % 3)
        line(options, label("Font"), None, self.fonts)
        line(options, label("Text color"), None, self.fore)
        for key, title, default in [
            ("names", "Color usernames", True),
            ("initials", "Message initials", False),
            ("outline", "Text outline", True),
            ("shadow", "Shadow", True),
            ("motion", "Smooth scrolling", True),
        ]:
            switch(options, key, title, default)
        shortcuts = card(a, "Shortcuts", "monitor")
        for key, combo in [
            ("Toggle overlay", "O"),
            ("Toggle click through", "L"),
            ("Opacity", "↑ / ↓"),
        ]:
            text = QLabel("Ctrl + Alt + " + combo, objectName="muted")
            text.setLayoutDirection(Qt.LeftToRight)
            line(shortcuts, label(key), None, text)
        self.keys = Hotkeys(
            self,
            [
                self.toggle.click,
                self.locked.click,
                lambda: self.adjust_opacity(5),
                lambda: self.adjust_opacity(-5),
            ],
        )
        shortcuts.addWidget(
            label(
                "Global shortcuts" if self.keys.global_ok else "In-app shortcuts only",
                "muted",
            )
        )
        a.addStretch()
        self.mini_scene = Scene()
        self.mini_scene.setMinimumHeight(120)
        self.mini = self.mini_scene.chat = Overlay(self.mini_scene)
        b.addWidget(self.mini_scene, 1)
        self.language.currentIndexChanged.connect(self.translate)
        self.fonts.currentFontChanged.connect(self.apply)
        self.fore.currentIndexChanged.connect(self.apply)
        self.dark.toggled.connect(self.recolor)
        self.translate(self.index)
        self.reset()
        box = self.settings.value("geometry")
        if isinstance(box, QRect) and any(
            s.availableGeometry().contains(box) for s in QGuiApplication.screens()
        ):
            self.overlay.setGeometry(box)
        self.overlay.lock(True)
        self.toggle.toggled.connect(self.show_overlay)
        self.locked.toggled.connect(self.overlay.lock)
        self.reset_btn.clicked.connect(self.reset)
        self.demo.toggled.connect(self.preview)
        self.connect_btn.clicked.connect(self.connect_rpc)
        self.server.currentIndexChanged.connect(self.channels)
        self.room.currentIndexChanged.connect(self.select)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.timer.start(75)

    def t(self, key):
        return WORDS[key][self.index] if key in WORDS else key

    def navigate(self):
        self.pages.setCurrentIndex(1 - self.pages.currentIndex())
        self.buttons()

    def buttons(self):
        back = self.pages.currentIndex() == 1
        self.nav.setText(self.t("Back" if back else "Settings"))
        self.nav.setIcon(QIcon(glyph("back" if back else "gear", self.ink, 18)))
        self.demo.setText(self.t("Stop demo" if self.demo.isChecked() else "Try demo"))
        self.demo.setIcon(
            QIcon() if self.demo.isChecked() else QIcon(glyph("play", self.ink, 16))
        )
        self.toggle.setText(
            self.t("Hide overlay" if self.toggle.isChecked() else "Show overlay")
        )
        self.connect_btn.setText(
            self.t(
                "Disconnect"
                if self.feed or self.retry.isActive()
                else "Connect to Discord"
            )
        )
        self.status.setText(self.t(self.state))

    def translate(self, i):
        self.index = i
        self.settings.setValue("lang", i)
        self.setLayoutDirection(Qt.RightToLeft if i == 1 else Qt.LeftToRight)
        self.overlay.setLayoutDirection(self.layoutDirection())
        for obj, key in self.strings:
            if isinstance(obj, Switch):
                obj.setAccessibleName(self.t(key))
            else:
                obj.setText(self.t(key))
        for n, key in enumerate(["White", "Cream", "Mint"]):
            self.fore.setItemText(n, self.t(key))
        for n, key in enumerate(["Orange", "Mint", "Violet", "Blue", "Rose"]):
            self.colors[n].setToolTip(self.t(key))
            self.colors[n].setAccessibleName(self.t(key))
        for obj, key in [
            (self.server, "Choose a server"),
            (self.room, "Choose a channel"),
        ]:
            obj.setPlaceholderText(self.t(key))
            obj.setAccessibleName(self.t(key))
        messages = [
            "Did you see that?!",
            "One more round?",
            "That was close!",
            "Great game",
            "Replay please",
            "We did it!",
        ]
        self.demo_data = [
            (name, self.t(messages[n]), uid) for n, (name, _, uid) in enumerate(DEMO)
        ]
        self.samples = cycle(self.demo_data)
        if self.demo.isChecked():
            self.overlay.clear()
        self.recolor()
        for sample in (self.sample, self.mini):
            sample.clear()
            for data in self.demo_data[:3]:
                sample.add(data)
            sample.offset = 0

    def recolor(self, n=None):
        if type(n) is int:
            self.tint = n
        self.settings.setValue("tint", self.tint)
        accent = ACCENTS[self.tint]
        self.ink = accent if self.dark.isChecked() else INK[self.tint]
        self.setStyleSheet(style(self.dark.isChecked(), accent, self.ink))
        self.logo.setPixmap(glyph("brand", accent, 36))
        self.setWindowIcon(QIcon(glyph("brand", accent, 96)))
        for mark, icon in self.icons:
            mark.setPixmap(glyph(icon, self.ink, 20))
        for sw in self.switches.values():
            sw.accent = accent
            sw.update()
        for i, sw in enumerate(self.colors):
            border = (
                ("#eeeeee" if self.dark.isChecked() else "#111111")
                if i == self.tint
                else "transparent"
            )
            sw.setStyleSheet(
                f"background:{ACCENTS[i]};border:2px solid {border};padding:0;color:black;"
            )
            sw.setText("✓" if i == self.tint else "")
        for i in range(self.pages.count()):
            self.pages.widget(i).reflow()
        self.scene.accent = accent
        self.scene.update()
        self.mini_scene.accent = accent
        self.mini_scene.update()
        self.buttons()
        self.apply()

    def report(self, key, detail=""):
        self.state = key
        self.status.setText(self.t(key))
        self.detail.setText(detail)
        self.detail.setVisible(bool(detail))

    def adjust_opacity(self, amount):
        slider = self.controls["opacity"][0]
        slider.setValue(slider.value() + amount)

    def apply(self, *unused):
        if not hasattr(self, "fore") or "motion" not in self.switches:
            return
        for key, (slider, value, unit) in self.controls.items():
            n = slider.value()
            value.setText(
                self.t("Never")
                if key == "life" and not n
                else str(n) + " " + self.t(unit)
            )
            self.settings.setValue(key, n)
        for key, sw in self.switches.items():
            self.settings.setValue(key, sw.isChecked())
        self.settings.setValue("font", self.fonts.currentFont().family())
        self.settings.setValue("fore", self.fore.currentIndex())
        for o in [self.overlay, self.sample, self.mini]:
            o.translate = self.t
            o.accent = ACCENTS[self.tint]
            o.face = self.fonts.currentFont()
            o.foreground = ["#ffffff", "#ffebce", "#bdffef"][self.fore.currentIndex()]
            o.colored = self.switches["names"].isChecked()
            for k in ["motion", "shadow", "outline", "initials"]:
                setattr(o, k, self.switches[k].isChecked())
            if not o.motion:
                o.offset = 0
            o.configure(
                self.controls["size"][0].value(),
                self.controls["opacity"][0].value(),
                0 if o.embedded else self.controls["life"][0].value(),
            )
            o.advance()
        if not self.auto.isChecked() and self.retry.isActive():
            self.retry.stop()
            self.report("Offline")
            self.buttons()

    def reset(self):
        screen = self.screen().availableGeometry()
        self.overlay.setGeometry(
            screen.right() - 425, screen.top() + 55, 400, min(440, screen.height() - 65)
        )

    def show_overlay(self, enabled):
        self.buttons()
        self.overlay.setVisible(enabled)
        if not enabled:
            self.overlay.clear()

    def preview(self, enabled):
        self.retry.stop()
        self.overlay.clear()
        self.report("Demo" if enabled else "Offline")
        if enabled:
            self.toggle.setChecked(True)
            self.overlay.add(next(self.samples))
            self.next_demo = monotonic() + 1
        else:
            self.toggle.setChecked(False)
        self.buttons()

    def poll(self):
        if not self.toggle.isChecked():
            if self.feed:
                self.feed.pending.clear()
            return
        if self.demo.isChecked() and monotonic() >= self.next_demo:
            self.overlay.add(next(self.samples))
            self.next_demo = monotonic() + 1.35
        elif self.feed and self.feed.pending:
            channel, data = self.feed.pending.popleft()
            if channel == self.room.currentData():
                self.overlay.add(data)

    def connect_rpc(self):
        if self.feed or self.retry.isActive():
            self.retry.stop()
            self.disconnect()
            return
        if self.sender() is not self.retry:
            self.attempts = 0
            self.keep_hidden = False
        else:
            self.keep_hidden = not self.toggle.isChecked()
        self.demo.setChecked(False)
        self.demo.setEnabled(False)
        self.report("Connecting…")
        self.feed = Feed(APP_ID)
        self.feed.channels.connect(self.show_channels)
        self.feed.listening.connect(self.subscribed)
        self.feed.status.connect(self.connection_status)
        self.feed.rooms.connect(self.populate)
        self.feed.finished.connect(self.failed)
        self.buttons()
        self.feed.thread.start()

    def connection_status(self, msg):
        if self.sender() is self.feed:
            self.report(msg)

    def failed(self, msg):
        if self.sender() is not self.feed:
            return
        lost = msg.startswith(
            ("Discord connection lost", "Discord desktop disconnected")
        )
        missing = msg.startswith("Discord desktop not found")
        retry = (
            self.auto.isChecked()
            and (lost or (self.attempts and missing))
            and self.attempts < 5
        )
        self.disconnect()
        if retry:
            self.attempts += 1
            self.retry.start(min(30, 2**self.attempts) * 1000)
            self.report("Reconnecting…")
            self.buttons()
        elif missing:
            self.report(
                "Connection error", self.t("Open Discord desktop and try again.")
            )
        else:
            self.report("Connection error", msg)

    def disconnect(self):
        if self.feed:
            self.feed.stopping.set()
        self.feed = None
        self.restore = None
        self.server.clear()
        self.room.clear()
        self.server.setEnabled(False)
        self.room.setEnabled(False)
        self.overlay.clear()
        self.demo.setEnabled(True)
        self.report("Offline")
        self.buttons()

    def remember_changed(self, enabled):
        if not enabled:
            self.settings.remove("accounts")
            self.restore = None
        elif self.feed and self.feed.selected and self.state == "Listening":
            self.save_choice()

    def save_choice(self):
        if self.remember.isChecked() and self.feed.account:
            self.settings.setValue(
                "accounts/" + self.feed.account, [self.feed.guild, self.feed.selected]
            )

    def populate(self, servers):
        if self.sender() is not self.feed:
            return
        self.server.clear()
        for gid, name in servers.items():
            self.server.addItem(name, gid)
        self.server.setCurrentIndex(-1)
        self.server.setEnabled(bool(servers))
        self.report("Connected" if servers else "No servers found")
        if self.feed.account and self.remember.isChecked():
            previous = self.settings.value("accounts/" + self.feed.account)
            if (
                isinstance(previous, list)
                and len(previous) == 2
                and previous[0] in servers
            ):
                self.restore = previous
                self.server.setCurrentIndex(self.server.findData(previous[0]))

    def channels(self):
        self.room.clear()
        self.room.setEnabled(False)
        self.overlay.clear()
        if self.feed:
            self.feed.selected = None
            self.feed.pending.clear()
            self.feed.guild = self.server.currentData()
            if self.feed.guild:
                self.report("Loading text channels…")

    def show_channels(self, guild, rooms):
        if self.sender() is not self.feed or self.server.currentData() != guild:
            return
        self.room.clear()
        for label, cid in rooms:
            self.room.addItem(label, cid)
        self.room.setCurrentIndex(-1)
        self.room.setEnabled(bool(rooms))
        self.report("Connected" if rooms else "No channels found")
        if self.restore and guild == self.restore[0]:
            self.room.setCurrentIndex(self.room.findData(self.restore[1]))
        self.restore = None

    def select(self):
        if self.feed:
            self.feed.selected = self.room.currentData()
            self.feed.pending.clear()
            self.overlay.clear()
            if self.feed.selected:
                self.report("Subscribing to channel…")
                if not (self.restore and self.keep_hidden):
                    self.toggle.setChecked(True)
                self.keep_hidden = False

    def subscribed(self, cid):
        if self.sender() is self.feed and self.room.currentData() == cid:
            self.attempts = 0
            self.report("Listening")
            self.save_choice()

    def closeEvent(self, event):
        self.retry.stop()
        self.timer.stop()
        self.keys.close()
        if self.feed:
            self.feed.stopping.set()
        self.settings.setValue("geometry", self.overlay.geometry())
        self.overlay.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    panel = Panel()
    panel.show()
    if "--demo" in sys.argv:
        panel.demo.setChecked(True)
    sys.exit(app.exec())
