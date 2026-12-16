import sys
from html import escape
from time import monotonic
from itertools import cycle

from PySide6.QtCore import Qt, QTimer, QSettings, QRect
from PySide6.QtGui import QColor, QPainter, QTextDocument, QTextOption, QGuiApplication
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QLineEdit, QSlider, QCheckBox)

from gateway import Feed, APP_ID

COLORS = ['#52f5cf', '#ffaf89', '#c4a2ff', '#ffe17e', '#80ceff', '#ff91c7']
DEMO = [('Nova', 'Did you see that?!', 0), ('Salem', 'يا جماعة شنو صار 😂', 1),
        ('Pixel', 'REPLAY REPLAY', 2), ('Rook', 'One more round?', 3),
        ('Juno', 'That was way too close 🔥', 4), ('Mochi', 'gg everyone', 5)]


class Overlay(QWidget):
    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint |
                         Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setMinimumSize(240, 140)
        self.rows = []
        self.offset = 0
        self.editing = True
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
        color = COLORS[uid % len(COLORS)]
        body = escape(' '.join(text.split()))
        doc.setHtml(f'<span style="font-size:{self.size_px}px;font-weight:600;color:white">'
                    f'<b style="color:{color}">{escape(name)}</b> &nbsp;{body}</span>')
        doc.setTextWidth(self.width() - 28)
        return doc

    def add(self, data):
        doc = self.document(data)
        self.rows.append([data, monotonic(), doc])
        self.rows = self.rows[-40:]
        self.offset = min(self.height() * .65, self.offset + doc.size().height() + 6)
        self.advance()

    def clear(self):
        self.rows.clear()
        self.offset = 0
        self.tick.stop()
        self.update()

    def advance(self):
        now = monotonic()
        self.offset *= .76 ** (min(.05, now - self.last) * 60)
        self.last = now
        if self.lifetime:
            self.rows = [r for r in self.rows if now - r[1] < self.lifetime]
        self.update()
        if self.offset > .4 or (self.lifetime and self.rows):
            self.tick.start(16 if self.offset > .4 else 50)
        else:
            self.tick.stop()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(7, 11, 19, max(70 if self.editing else 0,
                                                       round(self.opacity * 2.55))))
        if self.editing:
            p.setPen(QColor('#52f5cf'))
            p.drawRect(self.rect().adjusted(0, 0, -1, -1))
            p.fillRect(0, 0, self.width(), 30, QColor('#121a26'))
            p.drawText(12, 20, 'DRIFT   /   Drag to move')
            p.drawText(self.width()-80, self.height()-7, 'Resize  ◢')
            p.setClipRect(0, 31, self.width(), self.height()-54)
        y = self.height() - (26 if self.editing else 12) + self.offset
        for _, born, doc in reversed(self.rows):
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
            # Paint a shadow under the real text for bright video frames.
            from PySide6.QtGui import QAbstractTextDocumentLayout, QTextCharFormat, QTextCursor
            layout = doc.documentLayout()
            ctx = QAbstractTextDocumentLayout.PaintContext()
            sel = QAbstractTextDocumentLayout.Selection()
            cursor = QTextCursor(doc)
            cursor.select(QTextCursor.Document)
            sel.cursor = cursor
            fmt = QTextCharFormat()
            fmt.setForeground(QColor('#ee000000'))
            sel.format = fmt
            ctx.selections = [sel]
            for dx, dy in [(1, 2), (-1, 1), (0, -1)]:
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
            self.drag = (e.globalPosition().toPoint(), self.geometry(),
                         e.position().x() > self.width()-85 and e.position().y() > self.height()-32)

    def mouseMoveEvent(self, e):
        if self.drag:
            start, box, sizing = self.drag
            delta = e.globalPosition().toPoint() - start
            if sizing:
                self.resize(box.width()+delta.x(), box.height()+delta.y())
            else:
                self.move(box.topLeft()+delta)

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


STYLE = """
QWidget { background:#10151e; color:#edf3fa; font-size:14px; }
QLabel#title { font-size:29px; font-weight:800; }
QLabel#section { color:#99aabf; font-weight:700; font-size:12px; }
QLabel#status { color:#5be8c8; }
QPushButton,QComboBox,QLineEdit { background:#212c3b; border:1px solid #334256;
 border-radius:7px; padding:9px; }
QPushButton:hover { background:#35465c; }
QPushButton:checked,QPushButton#go { background:#5be8c8; color:#08191b; font-weight:700; }
QPushButton:disabled,QComboBox:disabled { color:#8998aa; background:#1b2330; }
QSlider::groove:horizontal { height:5px; border-radius:2px; background:#344156; }
QSlider::sub-page:horizontal { background:#5be8c8; }
QSlider::handle:horizontal { background:white; width:14px; margin:-5px 0; border-radius:7px; }
"""


class Panel(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('DriftChat 0.2.3 · RPC beta')
        self.setStyleSheet(STYLE)
        self.setMinimumWidth(435)
        self.settings = QSettings(QSettings.IniFormat, QSettings.UserScope, 'DriftChat', 'Overlay')
        self.overlay = Overlay()
        self.feed = None
        self.samples = cycle(DEMO)
        self.next_demo = 0
        main = QVBoxLayout(self)
        main.setContentsMargins(24, 22, 24, 24)
        main.setSpacing(12)

        def line(*items):
            row = QHBoxLayout()
            for item in items:
                row.addWidget(item) if item else row.addStretch()
            main.addLayout(row)

        def section(text):
            main.addSpacing(5)
            main.addWidget(QLabel(text, objectName='section'))

        self.demo = QPushButton('Try demo', checkable=True)
        self.demo.setMinimumWidth(116)
        line(QLabel('DriftChat', objectName='title'), None, self.demo)
        self.status = QLabel('Offline  ·  Open the Discord desktop app', objectName='status')
        self.status.setTextFormat(Qt.PlainText)
        self.status.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.status.setWordWrap(True)
        main.addWidget(self.status)
        section('DISCORD DESKTOP  /  RPC BETA')
        self.app_id = QLineEdit(placeholderText='Public Discord Application ID')
        self.app_id.setText(APP_ID or self.settings.value('rpcId', '', type=str))
        self.app_id.setVisible(not APP_ID)
        main.addWidget(self.app_id)
        self.connect_btn = QPushButton('Connect to Discord')
        main.addWidget(self.connect_btn)
        self.server, self.room = QComboBox(), QComboBox()
        for box, hint in [(self.server, 'Choose a server'), (self.room, 'Choose a text channel')]:
            box.setPlaceholderText(hint)
            box.setEnabled(False)
            box.setMinimumContentsLength(20)
            box.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
            main.addWidget(box)
        section('APPEARANCE')
        self.controls = {}
        for key, label, low, high, default, unit in [
                ('size','Text size',12,42,21,' px'), ('opacity','Background',0,100,0,'%'),
                ('life','Fade after',0,90,18,' s')]:
            slider = QSlider(Qt.Horizontal)
            slider.setRange(low, high)
            slider.setValue(self.settings.value(key, default, type=int))
            name, value = QLabel(label), QLabel()
            name.setFixedWidth(100)
            value.setFixedWidth(52)
            value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.controls[key] = slider, value, unit
            line(name, slider, value)
            slider.valueChanged.connect(self.apply)
        self.apply()
        section('OVERLAY')
        self.locked = QCheckBox('Click through')
        self.locked.setChecked(True)
        reset = QPushButton('Reset position')
        line(self.locked, None, reset)
        hint = QLabel('Uncheck to drag the overlay or resize its bottom-right corner.')
        hint.setWordWrap(True)
        main.addWidget(hint)
        self.toggle = QPushButton('Show overlay', checkable=True, objectName='go')
        main.addWidget(self.toggle)
        self.reset()
        box = self.settings.value('geometry')
        if isinstance(box, QRect) and any(s.availableGeometry().contains(box)
                                          for s in QGuiApplication.screens()):
            self.overlay.setGeometry(box)
        self.overlay.lock(True)
        self.toggle.toggled.connect(self.show_overlay)
        self.locked.toggled.connect(self.overlay.lock)
        reset.clicked.connect(self.reset)
        self.demo.toggled.connect(self.preview)
        self.connect_btn.clicked.connect(self.connect_rpc)
        self.app_id.returnPressed.connect(self.connect_btn.click)
        self.server.currentIndexChanged.connect(self.channels)
        self.room.currentIndexChanged.connect(self.select)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.timer.start(75)

    def reset(self):
        screen = self.screen().availableGeometry()
        self.overlay.setGeometry(screen.right()-425, screen.top()+55, 400, min(440,screen.height()-65))

    def apply(self):
        for key, (slider, value, unit) in self.controls.items():
            n = slider.value()
            value.setText('Never' if key == 'life' and not n else str(n)+unit)
            self.settings.setValue(key, n)
        self.overlay.configure(*(s.value() for s, _, _ in self.controls.values()))
        self.overlay.advance()

    def show_overlay(self, enabled):
        self.toggle.setText('Hide overlay' if enabled else 'Show overlay')
        self.overlay.setVisible(enabled)
        if not enabled:
            self.overlay.clear()

    def preview(self, enabled):
        self.overlay.clear()
        self.demo.setText('Stop demo' if enabled else 'Try demo')
        self.status.setText('Demo  ·  Simulated messages' if enabled else 'Offline')
        if enabled:
            self.toggle.setChecked(True)
            self.overlay.add(next(self.samples))
            self.next_demo = monotonic()+1

    def poll(self):
        if not self.toggle.isChecked():
            if self.feed:
                self.feed.pending.clear()
            return
        if self.demo.isChecked() and monotonic() >= self.next_demo:
            self.overlay.add(next(self.samples))
            self.next_demo = monotonic()+1.35
        elif self.feed and self.feed.pending:
            channel, data = self.feed.pending.popleft()
            if channel == self.room.currentData():
                self.overlay.add(data)

    def connect_rpc(self):
        if self.feed:
            self.disconnect('Disconnected')
            return
        app_id = self.app_id.text().strip()
        if not (app_id.isascii() and app_id.isdecimal() and 15 <= len(app_id) <= 20):
            self.status.setText('Enter the public Application ID from General Information.')
            return
        self.settings.setValue('rpcId', app_id)
        self.demo.setChecked(False)
        self.demo.setEnabled(False)
        self.app_id.setEnabled(False)
        self.status.setText('Looking for Discord desktop…')
        self.connect_btn.setText('Disconnect')
        self.feed = Feed(app_id)
        self.feed.channels.connect(self.show_channels)
        self.feed.listening.connect(self.subscribed)
        self.feed.status.connect(self.connection_status)
        self.feed.rooms.connect(self.populate)
        self.feed.finished.connect(self.failed)
        self.feed.thread.start()

    def connection_status(self, msg):
        if self.sender() is self.feed:
            self.status.setText(msg)

    def failed(self, msg):
        if self.sender() is self.feed:
            self.disconnect(msg)

    def disconnect(self, msg):
        self.feed.stopping.set()
        self.feed = None
        self.server.clear()
        self.room.clear()
        self.server.setEnabled(False)
        self.room.setEnabled(False)
        self.overlay.clear()
        self.app_id.setEnabled(True)
        self.demo.setEnabled(True)
        self.connect_btn.setText('Connect to Discord')
        self.status.setText(msg)

    def populate(self, servers):
        if self.sender() is not self.feed:
            return
        self.server.clear()
        for gid, name in servers.items():
            self.server.addItem(name, gid)
        self.server.setCurrentIndex(-1)
        self.server.setEnabled(bool(servers))
        self.status.setText('Connected  ·  Choose a server' if servers else
                            'Discord returned no servers for this app.')

    def channels(self):
        self.room.clear()
        self.room.setEnabled(False)
        self.overlay.clear()
        if self.feed:
            self.feed.selected = None
            self.feed.pending.clear()
            self.feed.guild = self.server.currentData()
            if self.feed.guild:
                self.status.setText('Loading text channels…')

    def show_channels(self, guild, rooms):
        if self.sender() is not self.feed or self.server.currentData() != guild:
            return
        self.room.clear()
        for label, cid in rooms:
            self.room.addItem(label, cid)
        self.room.setCurrentIndex(-1)
        self.room.setEnabled(bool(rooms))
        self.status.setText('Connected  ·  Choose a channel' if rooms else
                            'No text channels returned for this server.')

    def select(self):
        if self.feed:
            self.feed.selected = self.room.currentData()
            self.feed.pending.clear()
            self.overlay.clear()
            if self.feed.selected:
                self.status.setText('Subscribing to channel…')
                self.toggle.setChecked(True)

    def subscribed(self, cid):
        if self.sender() is self.feed and self.room.currentData() == cid:
            self.status.setText('Connected  ·  Listening for new messages')

    def closeEvent(self, event):
        if self.feed:
            self.feed.stopping.set()
        self.settings.setValue('geometry', self.overlay.geometry())
        self.overlay.close()
        event.accept()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    panel = Panel()
    panel.show()
    if '--demo' in sys.argv:
        panel.demo.setChecked(True)
    sys.exit(app.exec())
