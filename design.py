"""Scalable artwork shared by the desktop preview and application icon."""

from math import sin
from random import Random
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import (
    QColor,
    QPainter,
    QPixmap,
    QLinearGradient,
    QPolygonF,
    QPainterPath,
    QPen,
)
from PySide6.QtCore import Qt, QPointF, QRectF

ACCENTS = ["#ff782e", "#51deb1", "#b595ff", "#63b3ff", "#ff87ac"]
INK = ["#b63f00", "#007356", "#6634bd", "#075eab", "#b12259"]


def glyph(name, color, size=22):
    img = QPixmap(size * 2, size * 2)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.scale(size / 12, size / 12)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor(color), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    if name == "brand":
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(color))
        shape = QPainterPath()
        shape.addRoundedRect(QRectF(1, 2, 22, 17), 5, 5)
        tail = QPainterPath()
        tail.addPolygon(QPolygonF([QPointF(4, 16), QPointF(4, 23), QPointF(12, 17)]))
        p.drawPath(shape.united(tail))
        p.setCompositionMode(QPainter.CompositionMode_Clear)
        for x in (6, 11):
            p.drawPolygon(
                QPolygonF(
                    [
                        QPointF(x, 14),
                        QPointF(x + 3, 7),
                        QPointF(x + 6, 7),
                        QPointF(x + 3, 14),
                    ]
                )
            )
    elif name == "gear":
        p.drawEllipse(QPointF(12, 12), 7.3, 7.3)
        p.drawEllipse(QPointF(12, 12), 2.5, 2.5)
        p.translate(12, 12)
        for i in range(8):
            p.drawLine(0, 8, 0, 10)
            p.rotate(45)
    elif name == "back":
        p.drawLine(3, 12, 20, 12)
        p.drawLine(3, 12, 10, 5)
        p.drawLine(3, 12, 10, 19)
    elif name == "monitor":
        p.drawRoundedRect(QRectF(2, 3, 20, 14), 2, 2)
        p.drawLine(12, 17, 12, 21)
        p.drawLine(8, 21, 16, 21)
    elif name == "sliders":
        for y, x in ((6, 8), (12, 16), (18, 10)):
            p.drawLine(3, y, x - 2, y)
            p.drawLine(x + 2, y, 21, y)
            p.drawEllipse(QPointF(x, y), 2, 2)
    elif name == "play":
        p.drawPolygon(QPolygonF([QPointF(6, 4), QPointF(19, 12), QPointF(6, 20)]))
    elif name == "chat":
        p.drawRoundedRect(QRectF(2, 3, 20, 16), 4, 4)
        for x in [7, 12, 17]:
            p.drawPoint(x, 11)
    elif name == "eye":
        path = QPainterPath(QPointF(2, 12))
        path.cubicTo(8, 1, 16, 1, 22, 12)
        path.cubicTo(16, 23, 8, 23, 2, 12)
        p.drawPath(path)
        p.drawEllipse(QPointF(12, 12), 3, 3)
    p.end()
    img.setDevicePixelRatio(2)
    return img


class Scene(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(195)
        self.accent = ACCENTS[0]
        self.chat = None

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(0, 0, w, h), 12, 12)
        p.setClipPath(clip)
        g = QLinearGradient(0, 0, 0, h * 0.8)
        g.setColorAt(0, QColor("#181827"))
        g.setColorAt(0.38, QColor(self.accent).darker(180))
        g.setColorAt(0.73, QColor(self.accent))
        g.setColorAt(1, QColor("#ffce86"))
        p.fillRect(self.rect(), g)
        rng = Random(12)
        p.setPen(QColor("#affff1df"))
        for _ in range(75):
            p.drawPoint(int(rng.random() * w), int(rng.random() * h * 0.35))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#ffffcf9b"))
        r = min(w * 0.129, h * 0.21)
        p.drawEllipse(QPointF(0.71 * w, 0.375 * h), r, r)
        for i, col in enumerate(["#673845", "#37263a", "#211c2a", "#13141c"]):
            c = QColor(col)
            c.setHsl(QColor(self.accent).hslHue(), 105 - i * 17, 68 - i * 15)
            pts = [QPointF(0, h)]
            for x in range(w + 3):
                t = x / w
                y = (
                    0.48
                    + i * 0.085
                    + 0.12 * sin(5 * t - i * 1.4)
                    + 0.034 * sin(17 * t + i)
                    + 0.013 * sin(49 * t + i * 4)
                )
                pts.append(QPointF(x, h * y + rng.random() * 2))
            p.setBrush(c)
            p.drawPolygon(QPolygonF(pts + [QPointF(w, h)]))
        p.setBrush(QColor("#101019"))
        for x in range(0, w, 5):
            y = h * (0.76 + 0.13 * sin(x * 5 / w - 1))
            k = rng.uniform(0.04, 0.25) * h * (0.5 + abs(x / w - 0.5))
            for j in range(3):
                p.drawPolygon(
                    QPolygonF(
                        [
                            QPointF(x, y - k + j * k * 0.24),
                            QPointF(x - k * 0.14, y - k * 0.46 + j * k * 0.24),
                            QPointF(x + k * 0.14, y - k * 0.46 + j * k * 0.24),
                        ]
                    )
                )
            p.fillRect(int(x) - 3, int(y), 7, h, QColor("#101019"))
        p.end()
        if self.chat:
            self.chat.setGeometry(self.rect())


def style(dark, accent, ink):
    bg, card, field, line, fg, sub = (
        ("#0c0c0e", "#171719", "#222225", "#343438", "#faf9f7", "#b3b2b7")
        if dark
        else ("#f2f2f4", "#ffffff", "#f5f5f6", "#d6d6da", "#19191c", "#595961")
    )
    return f"""
    QWidget {{ color:{fg}; background:transparent; font-size:14px; }}
    QWidget#root, QScrollArea {{background:{bg};border:none;}}
    QFrame#card {{background:{card}; border:1px solid {line};border-radius:16px;}}
    QLabel#title {{font-size:25px;font-weight:800;}}
    QLabel#head {{font-size:17px;font-weight:700;}}
    QLabel#muted {{color:{sub};font-size:13px;}}
    QLabel#status {{color:{ink};font-weight:600;}}
    QPushButton,QComboBox {{background:{field};border:1px solid {line};border-radius:9px;
          min-height:20px;padding:8px 12px;font-weight:500;}}
    QComboBox::drop-down {{border:none;width:25px;}}
    QComboBox QAbstractItemView {{ background:{field};color:{fg}; selection-background-color:{accent};selection-color:black;}}
    QPushButton:hover,QComboBox:hover,QPushButton:focus,QComboBox:focus {{border-color:{ink};}}
    QPushButton#go {{background:{accent};color:#140e0a;border:none;font-weight:700;padding:11px;}}
    QPushButton#go:hover {{background:{QColor(accent).lighter(117).name()};}}
    QPushButton#flat {{color:{ink};background:transparent;border:none;font-weight:600;padding:5px;}}
    QPushButton:disabled,QComboBox:disabled {{ color:{sub}; }}
    QSlider::groove:horizontal {{ background:{line};height:6px;border-radius:3px; }}
    QSlider::sub-page:horizontal {{ background:{accent};border-radius:3px; }}
    QSlider::handle:horizontal {{width:16px;background:{fg};margin:-5px 0;border-radius:8px;}}
    QScrollBar:vertical {{background:{bg};width:8px;}}
    QScrollBar::handle:vertical {{background:{line};border-radius:4px;min-height:16px;}}
    QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{height:0;}}
    """
