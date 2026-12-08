import glob
import os
import random
import sys
import math
import json

from collections import deque
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QSlider, QLabel, QColorDialog, QFrame, QGridLayout,
    QListWidget, QMessageBox, QShortcut, QDialog, QLineEdit,
    QFontComboBox, QSpinBox, QCheckBox, QDialogButtonBox, QFileDialog,
    QComboBox, QScrollArea, QInputDialog
)
from PyQt5.QtGui import (
    QImage, QPen, QPainter, QColor, QPolygonF, QPolygon, QPainterPath,
    QKeySequence, QFont, QFontMetrics, QPixmap, QIcon, QCursor,
    QLinearGradient, QRadialGradient, QBrush, QTransform
)
from PyQt5.QtCore import Qt, QPoint, QPointF, QRect, QRectF, QUrl, QSize, QTimer
from PyQt5.QtMultimedia import QSoundEffect, QMediaPlayer, QMediaPlaylist, QMediaContent


THEMES={
    "Aqua Aero": {"bg_top": "#d8f3ff", "bg_bot": "#89d4ff", "panel": "rgba(255, 255, 255, 195)", "border": "#38a3d1", "btn_top": "#ffffff", "btn_bot": "#bce8ff", "accent": "#0077b6", "text": "#003554"},
    "Eco Lime": {"bg_top": "#e8ffd8", "bg_bot": "#9ee37d", "panel": "rgba(255, 255, 255, 195)", "border": "#4ea832", "btn_top": "#ffffff", "btn_bot": "#ccf5b8", "accent": "#2d6a4f", "text": "#1b4332"},
    "Sunset Vista": {"bg_top": "#fff0db", "bg_bot": "#ffb482", "panel": "rgba(255, 255, 255, 195)", "border": "#e07a3f", "btn_top": "#ffffff", "btn_bot": "#ffd6ba", "accent": "#c8553d", "text": "#5c2018"},
    "Lavender Glass": {"bg_top": "#f3e8ff", "bg_bot": "#c8b6ff", "panel": "rgba(255, 255, 255, 195)", "border": "#8367c7", "btn_top": "#ffffff", "btn_bot": "#e2d4ff", "accent": "#5e548e", "text": "#231942"},
}

STICKER_CATEGORIES={
    "Aero Dream": [("bubble", "Bubble"), ("fish", "Tropical Fish"), ("music", "Music Note"), ("sparkle", "Sparkle")],
    "Nature": [("flower", "Flower"), ("leaf", "Eco Leaf"), ("cloud", "Cloud"), ("star", "Star")],
    "Fun": [("smile", "Smiley"), ("heart", "Heart"), ("cd", "Shiny CD"), ("custom_symbol", "4-Point Star")],
}

def create_aero_icon(kind, accent="#0077b6"):
    pm=QPixmap(28, 28)
    pm.fill(Qt.transparent)
    p=QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    grad=QLinearGradient(0, 2, 0, 26)
    grad.setColorAt(0.0, QColor("#ffffff"))
    grad.setColorAt(0.45, QColor("#d9f4ff"))
    grad.setColorAt(1.0, QColor(accent).lighter(145))
    p.setBrush(QBrush(grad))
    p.setPen(QPen(QColor(accent), 1.4))
    p.drawRoundedRect(2, 2, 24, 24, 7, 7)

    fg=QPen(QColor("#003554"), 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(fg)
    p.setBrush(Qt.NoBrush)
    if kind=="pencil":
        p.drawLine(8, 20, 19, 9)
    elif kind=="brush":
        p.setPen(QPen(QColor("#003554"), 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.setBrush(QColor("#ffb703"))
        p.drawPolygon(QPolygonF([
            QPointF(7, 20), QPointF(9, 21), QPointF(15, 14), QPointF(13, 13)
        ]))
        p.setBrush(QColor("#adb5bd"))
        p.drawPolygon(QPolygonF([
            QPointF(13, 13), QPointF(15, 14), QPointF(17, 12), QPointF(15, 11)
        ]))
        p.setBrush(QColor(accent))
        bristle=QPainterPath(QPointF(15, 11))
        bristle.quadTo(QPointF(17, 7), QPointF(21, 7))
        bristle.quadTo(QPointF(21, 11), QPointF(17, 12))
        bristle.closeSubpath()
        p.drawPath(bristle)
    elif kind=="spray":
        p.drawRect(9, 13, 6, 8)
        for dx, dy in [(18, 9), (21, 11), (19, 14)]:
            p.drawPoint(dx, dy)
    elif kind=="eraser":
        p.setBrush(QColor("#ff8fab"))
        p.drawRoundedRect(8, 11, 12, 7, 2, 2)
    elif kind=="bucket":
        p.drawPolygon(QPolygon([QPoint(9, 13), QPoint(14, 8), QPoint(19, 13), QPoint(14, 18)]))
        p.drawArc(10, 6, 8, 7, 0, 180*16)
        p.setBrush(QColor(accent))
        p.drawEllipse(18, 16, 4, 5)
    elif kind=="dropper":
        p.drawLine(9, 19, 17, 11)
        p.drawEllipse(16, 8, 4, 4)
    elif kind=="lasso":
        p.setPen(QPen(QColor("#003554"), 1.7, Qt.DashLine))
        p.drawEllipse(7, 8, 14, 11)
    elif kind=="move":
        p.drawLine(14, 6, 14, 22)
        p.drawLine(6, 14, 22, 14)
        p.drawPolyline(QPolygon([QPoint(11, 9), QPoint(14, 6), QPoint(17, 9)]))
        p.drawPolyline(QPolygon([QPoint(11, 19), QPoint(14, 22), QPoint(17, 19)]))
        p.drawPolyline(QPolygon([QPoint(9, 11), QPoint(6, 14), QPoint(9, 17)]))
        p.drawPolyline(QPolygon([QPoint(19, 11), QPoint(22, 14), QPoint(19, 17)]))
    elif kind=="text":
        p.setFont(QFont("Trebuchet MS", 13, QFont.Bold))
        p.drawText(QRect(2, 2, 24, 24), Qt.AlignCenter, "T")
    elif kind=="line":
        p.drawLine(8, 20, 20, 8)
    elif kind=="rect":
        p.drawRect(8, 9, 12, 10)
    elif kind=="round_rect":
        p.drawRoundedRect(8, 9, 12, 10, 4, 4)
    elif kind=="ellipse":
        p.drawEllipse(8, 9, 12, 10)
    elif kind=="triangle":
        p.drawPolygon(QPolygon([QPoint(14, 8), QPoint(8, 20), QPoint(20, 20)]))
    elif kind=="star":
        pts=[QPointF(14+(7 if i % 2==0 else 3)*math.cos(math.radians(-90+i*36)),
                       14+(7 if i % 2==0 else 3)*math.sin(math.radians(-90+i*36))) for i in range(10)]
        p.drawPolygon(QPolygonF(pts))
    elif kind=="polygon":
        p.drawPolygon(QPolygon([QPoint(14, 7), QPoint(20, 12), QPoint(18, 20), QPoint(10, 20), QPoint(8, 12)]))
    elif kind=="curve":
        path=QPainterPath(QPointF(8, 19))
        path.quadTo(QPointF(14, 5), QPointF(20, 18))
        p.drawPath(path)
    elif kind=="sticker":
        p.setBrush(QColor("#72efdd"))
        p.drawEllipse(7, 8, 10, 10)
        p.setBrush(QColor("#ffd166"))
        p.drawEllipse(15, 13, 6, 6)
    p.end()
    return QIcon(pm)

def create_retro_cursor():
    pm=QPixmap(28, 28)
    pm.fill(Qt.transparent)
    p=QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    arrow=QPolygon([QPoint(2, 2), QPoint(2, 21), QPoint(7, 16), QPoint(11, 24), QPoint(14, 22), QPoint(10, 14), QPoint(17, 14)])
    grad=QLinearGradient(2, 2, 16, 22)
    grad.setColorAt(0.0, QColor("#ffffff"))
    grad.setColorAt(0.5, QColor("#72efdd"))
    grad.setColorAt(1.0, QColor("#0077b6"))
    p.setBrush(QBrush(grad))
    p.setPen(QPen(QColor("#003554"), 1.5))
    p.drawPolygon(arrow)
    p.end()
    return QCursor(pm, 2, 2)

class TextToolDialog(QDialog):
    def __init__(self, initial_color, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add WordArt / Text")
        self.text_color=QColor(initial_color)
        layout=QVBoxLayout(self)

        layout.addWidget(QLabel("Enter Text:"))
        self.text_input=QLineEdit()
        layout.addWidget(self.text_input)

        row=QHBoxLayout()
        self.font_box=QFontComboBox()
        self.size_spin=QSpinBox()
        self.size_spin.setRange(8, 144)
        self.size_spin.setValue(28)
        row.addWidget(self.font_box)
        row.addWidget(QLabel("Size:"))
        row.addWidget(self.size_spin)
        layout.addLayout(row)

        style_row=QHBoxLayout()
        self.bold_chk=QCheckBox("Bold")
        self.italic_chk=QCheckBox("Italic")
        self.color_btn=QCheckBox("Text Color")
        self.color_btn.clicked.connect(self.pick_text_color)
        self._refresh_color_btn()
        style_row.addWidget(self.bold_chk)
        style_row.addWidget(self.italic_chk)
        style_row.addWidget(self.color_btn)
        layout.addLayout(style_row)

        #effects
        effect_row=QHBoxLayout()
        effect_row.addWidget(QLabel("Retro Style:"))
        self.effect_combo=QComboBox()
        self.effect_combo.addItems(["Normal", "Wavy (MS Paint)", "Arc / Rainbow", "Drop Shadow", "Bubble Outline"])
        effect_row.addWidget(self.effect_combo)
        layout.addLayout(effect_row)

        buttons=QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _refresh_color_btn(self):
        fg="white" if self.text_color.lightness()<128 else "black"
        self.color_btn.setStyleSheet(f"background-color: {self.text_color.name()}; color: {fg}; font-weight: bold;")

    def pick_text_color(self):
        c=QColorDialog.getColor(self.text_color, self, "Select Text Color")
        if c.isValid():
            self.text_color=c
            self._refresh_color_btn()


    def get_text_data(self):
        font=self.font_box.currentFont()
        font.setPointSize(self.size_spin.value())
        font.setBold(self.bold_chk.isChecked())
        font.setItalic(self.italic_chk.isChecked())
        return self.text_input.text(), font, self.text_color, self.effect_combo.currentText()

class CanvasSizeDialog(QDialog):
    def __init__(self, current_size, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Resize Canvas")
        self.aspect=current_size.width()/max(1, current_size.height())
        self._syncing=False

        layout=QVBoxLayout(self)
        grid=QGridLayout()
        grid.addWidget(QLabel("Width (px):"), 0, 0)
        self.w_spin=QSpinBox()
        self.w_spin.setRange(100, 4000)
        self.w_spin.setValue(current_size.width())
        grid.addWidget(self.w_spin, 0, 1)

        grid.addWidget(QLabel("Height (px):"), 1, 0)
        self.h_spin=QSpinBox()
        self.h_spin.setRange(100, 4000)
        self.h_spin.setValue(current_size.height())
        grid.addWidget(self.h_spin, 1, 1)
        layout.addLayout(grid)

        self.lock_chk=QCheckBox("Lock Aspect Ratio")
        self.lock_chk.setChecked(True)
        self.scale_chk=QCheckBox("Scale Existing Artwork")
        self.scale_chk.setChecked(True)
        layout.addWidget(self.lock_chk)
        layout.addWidget(self.scale_chk)

        self.w_spin.valueChanged.connect(self._on_w_changed)
        self.h_spin.valueChanged.connect(self._on_h_changed)

        buttons=QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_w_changed(self, w):
        if self.lock_chk.isChecked() and not self._syncing:
            self._syncing=True
            self.h_spin.setValue(max(100, int(round(w/self.aspect))))
            self._syncing=False

    def _on_h_changed(self, h):
        if self.lock_chk.isChecked() and not self._syncing:
            self._syncing=True
            self.w_spin.setValue(max(100, int(round(h*self.aspect))))
            self._syncing=False

    def get_resize_data(self):
        return QSize(self.w_spin.value(), self.h_spin.value()), self.scale_chk.isChecked()

class AeroAquariumOverlay(QWidget):
    def __init__(self, parent, on_bubble_pop=None):
        super().__init__(parent)
        self.on_bubble_pop=on_bubble_pop
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.bubbles=[self._new_bubble(random.randint(50, 600), i%2==0) for i in range(14)]
        self.fish=[
            {"x": 120.0, "y": 54.0, "vx": 1.3, "c1": "#ff9e00", "c2": "#ff5400", "size": 16},
            {"x": 680.0, "y": 58.0, "vx": -1.1, "c1": "#00f5d4", "c2": "#00bbf9", "size": 14},
            {"x": 420.0, "y": 690.0, "vx": 0.9, "c1": "#ff70a6", "c2": "#ff9770", "size": 15},
        ]
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(35)

    def _new_bubble(self, start_y=None, left_side=None):
        w, h=max(200, self.width()), max(200, self.height())
        if left_side is None:
            left_side=random.choice([True, False])
        margin=random.randint(8, 26)
        return {
            "left": left_side,
            "margin": margin,
            "x": float(margin if left_side else w-margin),
            "y": float(start_y if start_y is not None else h-10),
            "r": random.randint(5, 11),
            "vy": random.uniform(0.7, 1.6),
            "phase": random.uniform(0, 6.28),
        }

    def tick(self):
        w, h=max(200, self.width()), max(200, self.height())
        for b in self.bubbles:
            b["y"]-=b["vy"]
            b["phase"]+=0.08
            base_x=b["margin"] if b["left"] else (w-b["margin"])
            b["x"]=base_x+math.sin(b["phase"])*4.0
            if b["y"]<42:
                b.update(self._new_bubble(h-8, b["left"]))
        self.fish[2]["y"]=float(h-16)
        for f in self.fish:
            f["x"]+=f["vx"]
            if f["x"]>w-35: f["vx"]=-abs(f["vx"])
            elif f["x"]<35: f["vx"]=abs(f["vx"])
        self.update()

    def _hit_entity(self, pos):
        for i, b in enumerate(self.bubbles):
            if math.hypot(pos.x()-b["x"], pos.y()-b["y"])<=b["r"]+6:
                return ("bubble", i)
        for i, f in enumerate(self.fish):
            if math.hypot(pos.x()-f["x"], pos.y()-f["y"])<=f["size"]+8:
                return ("fish", i)
        return None

    def mouseMoveEvent(self, event):
        self.mouse_pos=event.pos()
        if not self._hit_entity(event.pos()):
            event.ignore()

    def mousePressEvent(self, event):
        hit=self._hit_entity(event.pos())
        if hit:
            kind, idx=hit
            if kind=="bubble": self.bubbles[idx]=self._new_bubble()
            elif kind=="fish": self.fish[idx]["vx"]*= -1.5
            if self.on_bubble_pop: self.on_bubble_pop()
            self.update()
        else:
            event.ignore()

    def paintEvent(self, event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        for b in self.bubbles:
            cx, cy, r=b["x"], b["y"], b["r"]
            grad=QRadialGradient(cx-r*0.3, cy-r*0.3, r*1.2)
            grad.setColorAt(0.0, QColor(255, 255, 255, 220))
            grad.setColorAt(0.6, QColor(144, 224, 239, 130))
            grad.setColorAt(1.0, QColor(0, 180, 216, 180))
            p.setBrush(QBrush(grad))
            p.setPen(QPen(QColor(255, 255, 255, 200), 1))
            p.drawEllipse(QPointF(cx, cy), r, r)
        for f in self.fish:
            cx, cy, s=f["x"], f["y"], f["size"]
            d=1 if f["vx"]>=0 else -1
            grad=QLinearGradient(cx-s, cy-s*0.5, cx+s, cy+s*0.5)
            grad.setColorAt(0.0, QColor(f["c1"]))
            grad.setColorAt(1.0, QColor(f["c2"]))
            p.setBrush(QBrush(grad))
            p.setPen(QPen(QColor(255, 255, 255, 210), 1.2))
            p.drawEllipse(QPointF(cx, cy), s, s*0.52)
            p.drawPolygon(QPolygonF([QPointF(cx-d*s*0.8, cy), QPointF(cx-d*s*1.5, cy-s*0.45), QPointF(cx-d*s*1.5, cy+s*0.45)]))
        p.end()

def draw_sticker_graphic(painter, center, size, kind, accent=QColor("#00bbf9")):
    painter.save()
    painter.setRenderHint(QPainter.Antialiasing, True)
    cx, cy=float(center.x()), float(center.y())
    r=size/2.0

    if kind=="bubble":
        grad=QRadialGradient(cx-r*0.3, cy-r*0.3, r*1.2)
        grad.setColorAt(0.0, QColor(255, 255, 255, 240))
        grad.setColorAt(0.55, QColor(144, 224, 239, 150))
        grad.setColorAt(1.0, QColor(0, 180, 216, 210))
        painter.setBrush(QBrush(grad))
        painter.setPen(QPen(QColor(0, 119, 182, 220), 1.8))
        painter.drawEllipse(QPointF(cx, cy), r, r)
        painter.setBrush(QColor(255, 255, 255, 220))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPointF(cx-r*0.35, cy-r*0.35), r*0.22, r*0.16)
    elif kind=="fish":
        grad=QLinearGradient(cx-r, cy-r*0.5, cx+r, cy+r*0.5)
        grad.setColorAt(0.0, QColor("#ffb703"))
        grad.setColorAt(1.0, QColor("#fb8500"))
        painter.setBrush(QBrush(grad))
        painter.setPen(QPen(QColor("#023047"), 1.6))
        painter.drawEllipse(QPointF(cx+r*0.1, cy), r*0.72, r*0.45)
        painter.drawPolygon(QPolygonF([QPointF(cx-r*0.55, cy), QPointF(cx-r, cy-r*0.4), QPointF(cx-r, cy+r*0.4)]))
        painter.setBrush(Qt.white)
        painter.drawEllipse(QPointF(cx+r*0.45, cy-r*0.1), r*0.13, r*0.13)
        painter.setBrush(Qt.black)
        painter.drawEllipse(QPointF(cx+r*0.48, cy-r*0.1), r*0.06, r*0.06)
    elif kind=="star":
        grad=QLinearGradient(cx, cy-r, cx, cy+r)
        grad.setColorAt(0.0, QColor("#fff3b0"))
        grad.setColorAt(1.0, QColor("#ffbe0b"))
        painter.setBrush(QBrush(grad))
        painter.setPen(QPen(QColor("#fb8500"), 1.6))
        pts=[QPointF(cx+(r if i%2==0 else r*0.42)*math.cos(math.radians(-90+i*36)),
                     cy+(r if i%2==0 else r*0.42)*math.sin(math.radians(-90+i*36))) for i in range(10)]
        painter.drawPolygon(QPolygonF(pts))
    elif kind=="heart":
        grad=QLinearGradient(cx, cy-r, cx, cy+r)
        grad.setColorAt(0.0, QColor("#ff8fab"))
        grad.setColorAt(1.0, QColor("#fb6f92"))
        painter.setBrush(QBrush(grad))
        painter.setPen(QPen(QColor("#c9184a"), 1.6))
        path=QPainterPath(QPointF(cx, cy+r*0.8))
        path.cubicTo(QPointF(cx-r*1.2, cy+r*0.1), QPointF(cx-r*0.6, cy-r*0.85), QPointF(cx, cy-r*0.25))
        path.cubicTo(QPointF(cx+r*0.6, cy-r*0.85), QPointF(cx+r*1.2, cy+r*0.1), QPointF(cx, cy+r*0.8))
        painter.drawPath(path)
    elif kind=="flower":
        painter.setPen(QPen(QColor("#d63384"), 1.4))
        painter.setBrush(QColor("#ffccd5"))
        for i in range(6):
            ang=math.radians(i*60)
            painter.drawEllipse(QPointF(cx+r*0.45*math.cos(ang), cy+r*0.45*math.sin(ang)), r*0.36, r*0.36)
        painter.setBrush(QColor("#ffd166"))
        painter.drawEllipse(QPointF(cx, cy), r*0.3, r*0.3)
    elif kind=="sparkle":
        painter.setBrush(QColor("#72efdd"))
        painter.setPen(QPen(QColor("#0077b6"), 1.4))
        pts=[QPointF(cx, cy-r), QPointF(cx+r*0.25, cy-r*0.25), QPointF(cx+r, cy), QPointF(cx+r*0.25, cy+r*0.25),
             QPointF(cx, cy+r), QPointF(cx-r*0.25, cy+r*0.25), QPointF(cx-r, cy), QPointF(cx-r*0.25, cy-r*0.25)]
        painter.drawPolygon(QPolygonF(pts))
    elif kind=="music":
        painter.setBrush(QColor("#72efdd"))
        painter.setPen(QPen(QColor("#0077b6"), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.drawEllipse(QPointF(cx-r*0.2, cy+r*0.42), r*0.34, r*0.25)
        painter.drawLine(QPointF(cx+r*0.12, cy+r*0.42), QPointF(cx+r*0.12, cy-r*0.65))
        painter.drawLine(QPointF(cx+r*0.12, cy-r*0.65), QPointF(cx+r*0.55, cy-r*0.35))
    elif kind=="leaf":
        grad=QLinearGradient(cx-r, cy-r, cx+r, cy+r)
        grad.setColorAt(0.0, QColor("#b7e4c7"))
        grad.setColorAt(1.0, QColor("#40916c"))
        painter.setBrush(QBrush(grad))
        painter.setPen(QPen(QColor("#1b4332"), 1.6))
        path=QPainterPath(QPointF(cx-r*0.8, cy+r*0.6))
        path.quadTo(QPointF(cx-r*0.5, cy-r*0.8), QPointF(cx+r*0.85, cy-r*0.75))
        path.quadTo(QPointF(cx+r*0.6, cy+r*0.65), QPointF(cx-r*0.8, cy+r*0.6))
        painter.drawPath(path)
        painter.drawLine(QPointF(cx-r*0.7, cy+r*0.5), QPointF(cx+r*0.6, cy-r*0.5))
    elif kind=="cd":
        grad=QLinearGradient(cx-r, cy-r, cx+r, cy+r)
        grad.setColorAt(0.0, QColor("#e0fbfc"))
        grad.setColorAt(0.5, QColor("#cdb4db"))
        grad.setColorAt(1.0, QColor("#a2d2ff"))
        painter.setBrush(QBrush(grad))
        painter.setPen(QPen(QColor("#0077b6"), 1.6))
        painter.drawEllipse(QPointF(cx, cy), r, r)
        painter.setBrush(Qt.white)
        painter.drawEllipse(QPointF(cx, cy), r*0.28, r*0.28)
    elif kind=="smile":
        painter.setBrush(QColor("#ffd166"))
        painter.setPen(QPen(QColor("#e07a3f"), 1.8))
        painter.drawEllipse(QPointF(cx, cy), r, r)
        painter.setBrush(QColor("#3d2c2e"))
        painter.drawEllipse(QPointF(cx-r*0.32, cy-r*0.22), r*0.11, r*0.14)
        painter.drawEllipse(QPointF(cx+r*0.32, cy-r*0.22), r*0.11, r*0.14)
        painter.setBrush(Qt.NoBrush)
        painter.drawArc(QRectF(cx-r*0.45, cy-r*0.2, r*0.9, r*0.65), 200*16, 140*16)
    elif kind=="cloud":
        p1=QPainterPath()
        p1.addRoundedRect(QRectF(cx-r*0.85, cy-r*0.05, r*1.7, r*0.62), r*0.31, r*0.31)
        p2=QPainterPath()
        p2.addEllipse(QPointF(cx-r*0.2, cy-r*0.18), r*0.44, r*0.42)
        p3=QPainterPath()
        p3.addEllipse(QPointF(cx+r*0.28, cy-r*0.08), r*0.34, r*0.34)
        cloud=p1.united(p2).united(p3)
        painter.setBrush(QColor("#e0f7fa"))
        painter.setPen(QPen(QColor("#0096c7"), 1.6))
        painter.drawPath(cloud)
    elif kind=="custom_symbol":
        font=QFont()
        font.setFamilies(["Segoe UI Symbol", "DejaVu Sans", "Arial Unicode MS"])
        font.setPixelSize(int(size*0.82))
        painter.setFont(font)
        painter.setPen(QPen(accent))
        painter.drawText(QRectF(cx-r, cy-r, size, size), Qt.AlignCenter | Qt.TextDontClip, "✦")
    painter.restore()

class CanvasWidget(QWidget):
    def __init__(self, width=800, height=600, on_color_picked=None, on_selection_action=None):
        super().__init__()
        self.base_canvas_size=QSize(width, height)
        self.zoom_factor=1.0
        self.setFixedSize(width, height)
        self.on_color_picked=on_color_picked

        self.layers=[]
        self.layer_opacities=[]
        self.active_layer_index=0

        #create base/canvas background (solid white at 100% opacity)
        drawing_layer=QImage(self.base_canvas_size, QImage.Format_ARGB32)
        drawing_layer.fill(Qt.white)
        self.layers.append(drawing_layer)
        self.layer_opacities.append(1.0)

        #create transparent drawing layer 1 on top of the base
        drawing_layer=QImage(self.base_canvas_size, QImage.Format_ARGB32)
        drawing_layer.fill(Qt.transparent)
        self.layers.append(drawing_layer)
        self.layer_opacities.append(1.0)
        self.active_layer_index=1

        #state variables
        self.current_tool="brush"
        self.drawing=False
        self.start_point=QPoint()
        self.last_point=QPoint()
        self.current_point=QPoint()
        self.brush_color=QColor(Qt.black)
        self.secondary_color=QColor(Qt.white)
        self.active_draw_color=self.brush_color
        self.brush_size=4
        self.layer_names=["Background", "Layer 1"]
        self.layer_visible=[True, True]

        self.undo_stack=[]
        self.redo_stack=[]

        #tool options
        self.eraser_shape="circle"
        self.spray_shape="circle"
        self.pencil_style="hb"
        self.brush_style="round"
        self.tool_opacity=1.0
        self.line_style="solid"
        self.shape_line_style="solid"
        self.line_cap="round"
        self.shape_mode="outline"
        self.active_sticker="bubble"
        self.sticker_mode="stamp"
        self.last_sticker_pos=None

        #curves
        self.curve_stage=0
        self.curve_start=QPoint()
        self.curve_end=QPoint()
        self.curve_control=QPoint()

        #polygon
        self.poly_points=[]

        #lasso
        self.lasso_points=[]
        self.lasso_path=None
        self.lasso_floating=None
        self.lasso_offset=QPoint()
        self.lasso_dragging=False
        self.lasso_drag_start=QPoint()
        self.layer_moving=False
        self.layer_move_start=QPoint()
        self.layer_move_offset=QPoint()

        #transform
        self.transform_angle=0
        self.transform_scale=1.0
        self.transform_base_img=None
        self.transform_layer_snapshot=None
        self.on_selection_action=on_selection_action
        self._init_floating_selection_bar()

    def set_zoom(self, factor):
        self.zoom_factor=max(0.5, min(4.0, factor))
        self.setFixedSize(
            int(self.base_canvas_size.width()*self.zoom_factor),
            int(self.base_canvas_size.height()*self.zoom_factor)
        )
        self.update()

    def _canvas_pos(self, event_pos):
        return QPoint(
            int(round(event_pos.x()/self.zoom_factor)),
            int(round(event_pos.y()/self.zoom_factor))
        )

    def resize_canvas(self, new_size, scale_contents=True):
        if new_size==self.base_canvas_size:
            return
        self.commit_lasso()
        self.commit_transform()
        self.save_undo_state()
        new_layers=[]
        for idx, layer in enumerate(self.layers):
            target=QImage(new_size, QImage.Format_ARGB32)
            target.fill(Qt.white if idx==0 else Qt.transparent)
            p=QPainter(target)
            p.setRenderHint(QPainter.SmoothPixmapTransform, True)
            if scale_contents:
                p.drawImage(QRect(QPoint(0, 0), new_size), layer)
            else:
                p.drawImage(0, 0, layer)
            p.end()
            new_layers.append(target)
        self.layers=new_layers
        self.base_canvas_size=QSize(new_size)
        self.set_zoom(self.zoom_factor)

    def set_active_layer_opacity(self, opacity_float):
        self.layer_opacities[self.active_layer_index]=opacity_float
        self.update()

    def add_layer(self):
        #adds new transparent layer to the top of the stack
        new_layer=QImage(self.base_canvas_size, QImage.Format_ARGB32)
        new_layer.fill(Qt.transparent)
        self.layers.append(new_layer)
        self.layer_opacities.append(1.0)
        self.active_layer_index=len(self.layers)-1
        self.update()

    def move_layer(self, direction):
        #+1 moves layer up, -1 moves down
        idx=self.active_layer_index
        target=idx+direction
        #keep index 0 locked at the bottom
        if idx==0 or target<1 or target>=len(self.layers):
            return False
        self.commit_lasso()
        self.save_undo_state()
        for seq in (self.layers, self.layer_opacities, self.layer_names, self.layer_visible):
            seq[idx], seq[target]=seq[target], seq[idx]
        self.active_layer_index=target
        self.update()
        return True

    def pick_color_at(self, pos, use_secondary=False):
        if not QRect(QPoint(0, 0), self.base_canvas_size).contains(pos):
            return
        composite=QImage(self.base_canvas_size, QImage.Format_ARGB32)
        painter=QPainter(composite)
        for layer, opacity, visible in zip(self.layers, self.layer_opacities, self.layer_visible):
            if not visible:
                continue
            painter.setOpacity(opacity)
            painter.drawImage(0, 0, layer)
        painter.end()

        picked=QColor(composite.pixel(pos))
        if use_secondary:
            self.secondary_color=picked
        else:
            self.brush_color=picked
            
        if self.on_color_picked:
            self.on_color_picked(picked)

    def _apply_tool_alpha(self, color, base_alpha=255):
        c=QColor(color)
        c.setAlpha(max(5, min(255, int(base_alpha*self.tool_opacity))))
        return c

    def _get_line_pen_style(self, style_name=None):
        return {
            "solid": Qt.SolidLine,
            "dash": Qt.DashLine,
            "dot": Qt.DotLine,
            "dashdot": Qt.DashDotLine,
        }.get(style_name or self.line_style, Qt.SolidLine)

    def _apply_shape_pen_and_brush(self, painter):
        cap=Qt.RoundCap if self.line_cap=="round" else Qt.SquareCap
        stroke_c=self._apply_tool_alpha(self.active_draw_color)
        pen=QPen(stroke_c, self.brush_size, self._get_line_pen_style(self.shape_line_style), cap, Qt.RoundJoin)
        if self.shape_mode=="fill":
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(stroke_c))
        elif self.shape_mode=="both":
            painter.setPen(pen)
            raw_fill=self.brush_color if self.active_draw_color==self.secondary_color else self.secondary_color
            painter.setBrush(QBrush(self._apply_tool_alpha(raw_fill)))
        else:
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)

    def delete_lasso_selection(self):
        if self.lasso_floating is not None:
            self.lasso_points=[]
            self.lasso_path=None
            self.lasso_floating=None
            self.lasso_offset=QPoint()
            self.lasso_dragging=False
            self.commit_transform()
            self.update()
    
    def flood_fill(self, start_pos):
        if not QRect(QPoint(0, 0), self.base_canvas_size).contains(start_pos):
            return
        img=self.layers[self.active_layer_index]
        target_rgba=img.pixel(start_pos)
        replacement_rgba=self.active_draw_color.rgba()
        if target_rgba==replacement_rgba:
            return

        w, h=img.width(), img.height()
        queue=deque([(start_pos.x(), start_pos.y())])
        visited={(start_pos.x(), start_pos.y())}

        while queue:
            x, y=queue.popleft()
            img.setPixel(x, y, replacement_rgba)
            for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if 0<=nx<w and 0<=ny<h and (nx, ny) not in visited:
                    if img.pixel(nx, ny)==target_rgba:
                        visited.add((nx, ny))
                        queue.append((nx, ny))
        self.update()

    def draw_freehand_step(self, pos):
        active_image=self.layers[self.active_layer_index]
        painter=QPainter(active_image)
        painter.setRenderHint(QPainter.Antialiasing, True)

        if self.current_tool=="eraser":
            painter.setCompositionMode(QPainter.CompositionMode_Clear if self.active_layer_index>0 else QPainter.CompositionMode_SourceOver)
            erase_col=Qt.transparent if self.active_layer_index>0 else Qt.white
            cap=Qt.RoundCap if self.eraser_shape=="circle" else Qt.SquareCap
            join=Qt.RoundJoin if self.eraser_shape=="circle" else Qt.MiterJoin
            painter.setPen(QPen(erase_col, self.brush_size, Qt.SolidLine, cap, join))
            painter.drawLine(self.last_point, pos)
        elif self.current_tool=="pencil":
            if self.pencil_style=="pixel":
                painter.setRenderHint(QPainter.Antialiasing, False)
                painter.setPen(QPen(self._apply_tool_alpha(self.active_draw_color), 1, Qt.SolidLine))
                painter.drawLine(self.last_point, pos)
            elif self.pencil_style=="2b":
                painter.setPen(QPen(self._apply_tool_alpha(self.active_draw_color, 195), max(2, self.brush_size), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
                painter.drawLine(self.last_point, pos)
            elif self.pencil_style=="sketch":
                painter.setPen(QPen(self._apply_tool_alpha(self.active_draw_color, 150), max(1, self.brush_size//2), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
                painter.drawLine(self.last_point, pos)
                painter.drawLine(self.last_point+QPoint(2, -1), pos+QPoint(2, -1))
            else:
                painter.setPen(QPen(self._apply_tool_alpha(self.active_draw_color), max(1, self.brush_size//2), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
                painter.drawLine(self.last_point, pos)
        elif self.current_tool=="spray":
            painter.setPen(QPen(self._apply_tool_alpha(self.active_draw_color, 180), 2))
            radius=max(6, self.brush_size*2)
            for _ in range(radius*2):
                dx=random.randint(-radius, radius)
                dy=random.randint(-radius, radius)
                if self.spray_shape=="rect" or dx*dx+dy*dy<=radius*radius:
                    painter.drawPoint(pos.x()+dx, pos.y()+dy)
        else:
            if self.brush_style=="flat":
                pen=QPen(self._apply_tool_alpha(self.active_draw_color), self.brush_size, Qt.SolidLine, Qt.FlatCap, Qt.RoundJoin)
                painter.setPen(pen)
                painter.drawLine(self.last_point, pos)
            elif self.brush_style=="marker":
                pen=QPen(self._apply_tool_alpha(self.active_draw_color, 115), self.brush_size, Qt.SolidLine, Qt.SquareCap, Qt.RoundJoin)
                painter.setPen(pen)
                painter.drawLine(self.last_point, pos)
            elif self.brush_style=="watercolor":
                painter.setPen(QPen(self._apply_tool_alpha(self.active_draw_color, 45), int(self.brush_size*1.4), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
                painter.drawLine(self.last_point, pos)
                painter.setPen(QPen(self._apply_tool_alpha(self.active_draw_color, 85), max(1, int(self.brush_size*0.7)), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
                painter.drawLine(self.last_point, pos)
            else:
                pen=QPen(self._apply_tool_alpha(self.active_draw_color), self.brush_size, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
                painter.setPen(pen)
                painter.drawLine(self.last_point, pos)

        painter.end()
        self.last_point=pos
        self.update()

    def draw_shape(self, painter, p1, p2):
        self._apply_shape_pen_and_brush(painter)
        rect=QRect(p1, p2).normalized()
        if self.current_tool=="line":
            cap=Qt.RoundCap if self.line_cap=="round" else Qt.SquareCap
            stroke_c=self._apply_tool_alpha(self.active_draw_color)
            line_pen=QPen(
                stroke_c,
                self.brush_size,
                self._get_line_pen_style(),
                cap,
                Qt.RoundJoin,
            )
            painter.setPen(line_pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawLine(p1, p2)
        elif self.current_tool=="rect":
            painter.drawRect(rect)
        elif self.current_tool=="ellipse":
            painter.drawEllipse(rect)
        elif self.current_tool=="star":
            cx, cy=rect.center().x(), rect.center().y()
            rx, ry=rect.width()/2.0, rect.height()/2.0
            points=[]
            for i in range(10):
                angle=math.radians(-90+i*36)
                scale=1.0 if i%2==0 else 0.4
                points.append(
                    QPointF(
                        cx+rx*scale*math.cos(angle),
                        cy+ry*scale*math.sin(angle),
                    )
                )
            painter.drawPolygon(QPolygonF(points))
        elif self.current_tool=="round_rect":
            painter.drawRoundedRect(rect, 15, 15)
        elif self.current_tool=="triangle":
            top=QPoint(rect.center().x(), rect.top())
            bl=QPoint(rect.left(), rect.bottom())
            br=QPoint(rect.right(), rect.bottom())
            painter.drawPolygon(QPolygon([top, bl, br]))

    def _stamp_sticker_at(self, pos):
        painter=QPainter(self.layers[self.active_layer_index])
        painter.setOpacity(self.tool_opacity)
        stamp_px=max(28, self.brush_size*6)
        draw_sticker_graphic(painter, pos, stamp_px, self.active_sticker, self.active_draw_color)
        painter.end()
        self.last_sticker_pos=pos
        self.update()

    #mouse event tracking 
    def mousePressEvent(self, event):
        if self.current_tool not in ("lasso", "move") and self.lasso_floating is not None: 
            self.commit_lasso()
        if event.button() not in (Qt.LeftButton, Qt.RightButton):
            return
        
        is_right=(event.button()==Qt.RightButton)
        self.active_draw_color=self.secondary_color if is_right else self.brush_color
        pos=self._canvas_pos(event.pos())

        if not self.layer_visible[self.active_layer_index] and self.current_tool!="dropper":
            return

        if self.current_tool=="move":
          if self.lasso_floating is not None:
              self.lasso_dragging=True
              self.lasso_drag_start=pos
          else:
              self.save_undo_state()
              self.layer_moving=True
              self.layer_move_start=pos
              self.layer_move_offset=QPoint(0, 0)
          self.update()
          return

        if self.current_tool=="dropper":
            self.pick_color_at(pos, use_secondary=is_right)
            return
        if self.current_tool=="bucket":
            self.save_undo_state()
            self.flood_fill(pos)
            return
        if self.current_tool=="sticker":
            self.save_undo_state()
            self._stamp_sticker_at(pos)
            if self.sticker_mode=="brush":
                self.drawing=True
            return
        if self.current_tool=="text":
            dlg=TextToolDialog(self.active_draw_color, self)
            if dlg.exec_()==QDialog.Accepted:
                text, font, color, effect=dlg.get_text_data()
                if text.strip():
                    self.save_undo_state()
                    painter=QPainter(self.layers[self.active_layer_index])
                    self.draw_styled_text(painter, pos, text, font, color, effect)
                    painter.end()
                    self.update()
            return
        if self.current_tool=="polygon":
            self.poly_points.append(pos)
            self.current_point=pos
            self.update()
            return
        if self.current_tool=="lasso":
            if self.lasso_path is not None and self.lasso_path.translated(self.lasso_offset).contains(pos):
                self.lasso_dragging=True
                self.lasso_drag_start=pos
            else:
                self.commit_lasso()
                self.lasso_points=[pos]
                self.drawing=True
            self.update()
            return

        self.save_undo_state()

        if self.current_tool=="curve":
          if self.curve_stage==0:
              self.curve_start=pos
              self.curve_end=pos
              self.curve_control=pos
              self.curve_stage=1
          elif self.curve_stage==2:
              self.curve_control=pos
          self.drawing=True
          return

        self.drawing=True
        self.start_point=pos
        self.last_point=pos
        self.current_point=pos
        if self.current_tool in ("pencil", "brush", "spray", "eraser"):
            self.draw_freehand_step(pos)

    def mouseMoveEvent(self, event):
        pos=self._canvas_pos(event.pos())
        if self.current_tool=="move":
          if self.lasso_dragging:
              self.lasso_offset+=(pos-self.lasso_drag_start)
              self.lasso_drag_start=pos
              self.update()
          elif self.layer_moving:
              self.layer_move_offset=pos-self.layer_move_start
              self.update()
          return

        if self.current_tool=="polygon" and self.poly_points:
            self.current_point=pos
            self.update()
            return
        if self.current_tool=="lasso":
            if self.lasso_dragging:
                self.lasso_offset+=(pos-self.lasso_drag_start)
                self.lasso_drag_start=pos
                self.update()
                return
            elif (event.buttons()&(Qt.LeftButton | Qt.RightButton)) and self.drawing:
                self.lasso_points.append(pos)
                self.update()
                return

        if not ((event.buttons()&(Qt.LeftButton | Qt.RightButton)) and self.drawing):
            return
        self.current_point=pos
        if self.current_tool=="sticker" and self.sticker_mode=="brush":
            spacing=max(22, int(self.brush_size*4.5))
            if self.last_sticker_pos is None or math.hypot(pos.x()-self.last_sticker_pos.x(), pos.y()-self.last_sticker_pos.y())>=spacing:
                self._stamp_sticker_at(pos)
            return
        if self.current_tool in ("pencil", "brush", "spray", "eraser"):
            self.draw_freehand_step(pos)
        else:
            self.update()
 
    def mouseReleaseEvent(self, event):
        pos=self._canvas_pos(event.pos())

        if event.button() not in (Qt.LeftButton, Qt.RightButton):
            return
        if self.current_tool=="move":
          if self.lasso_dragging:
              self.lasso_dragging=False
          elif self.layer_moving:
              shifted=QImage(self.base_canvas_size, QImage.Format_ARGB32)
              shifted.fill(Qt.white if self.active_layer_index==0 else Qt.transparent)
              p=QPainter(shifted)
              p.drawImage(self.layer_move_offset, self.layers[self.active_layer_index])
              p.end()
              self.layers[self.active_layer_index]=shifted
              self.layer_moving=False
              self.layer_move_offset=QPoint()
          self.update()
          return
        
        if self.current_tool=="lasso":
            if self.lasso_dragging:
                self.lasso_dragging=False
                self.update()
                return
            if self.drawing and len(self.lasso_points)>=3:
                self.save_undo_state()
                path=QPainterPath(QPointF(self.lasso_points[0]))
                for pt in self.lasso_points[1:]:
                    path.lineTo(QPointF(pt))
                path.closeSubpath()
                self.lasso_path=path

                active_img=self.layers[self.active_layer_index]
                cutout=QImage(self.base_canvas_size, QImage.Format_ARGB32)
                cutout.fill(Qt.transparent)
                p_cut=QPainter(cutout)
                p_cut.setClipPath(path)
                p_cut.drawImage(0, 0, active_img)
                p_cut.end()

                p_clear=QPainter(active_img)
                p_clear.setClipPath(path)
                p_clear.setCompositionMode(QPainter.CompositionMode_Clear)
                p_clear.fillRect(QRect(QPoint(0, 0), self.base_canvas_size), Qt.transparent)
                p_clear.end()

                self.lasso_floating=cutout
                self.lasso_offset=QPoint(0, 0)
            self.drawing=False
            self.update()
            return

        if self.drawing:
            if self.current_tool in ("line", "rect", "ellipse", "star", "round_rect", "triangle"):
                painter=QPainter(self.layers[self.active_layer_index])
                self.draw_shape(painter, self.start_point, pos)
                painter.end()
            elif self.current_tool=="curve":
                if self.curve_stage==1:
                    self.curve_end=pos
                    self.curve_control=QPoint(
                        (self.curve_start.x()+self.curve_end.x())//2,
                        (self.curve_start.y()+self.curve_end.y())//2
                    )
                    self.curve_stage=2
                elif self.curve_stage==2:
                    painter=QPainter(self.layers[self.active_layer_index])
                    painter.setPen(QPen(self._apply_tool_alpha(self.active_draw_color), self.brush_size, self._get_line_pen_style(), Qt.RoundCap, Qt.RoundJoin))
                    path=QPainterPath(self.curve_start)
                    path.quadTo(pos, self.curve_end)
                    painter.drawPath(path)
                    painter.end()
                    self.curve_stage=0
            self.drawing=False
            self.update()

    #polygon confirm shape 
    def mouseDoubleClickEvent(self, event):
        if event.button()==Qt.LeftButton and self.current_tool=="polygon":
            self.finish_polygon()

    #compositing layers
    def paintEvent(self, event):
        canvas_painter=QPainter(self)
        canvas_painter.scale(self.zoom_factor, self.zoom_factor)
        for idx, (layer, opacity, visible) in enumerate(zip(self.layers, self.layer_opacities, self.layer_visible)):
            if not visible:
                continue
            canvas_painter.setOpacity(opacity)
            offset=self.layer_move_offset if (self.layer_moving and idx==self.active_layer_index) else QPoint(0, 0)
            canvas_painter.drawImage(offset, layer)
        canvas_painter.setOpacity(1.0)

        if self.drawing and self.current_tool in ("line", "rect", "ellipse", "star", "round_rect", "triangle"):
            self.draw_shape(canvas_painter, self.start_point, self. current_point)
        elif self.current_tool=="curve" and self.curve_stage>0:
            canvas_painter.setPen(QPen(self._apply_tool_alpha(self.active_draw_color), self.brush_size, self._get_line_pen_style(), Qt.RoundCap, Qt.RoundJoin))
            path=QPainterPath(self.curve_start)
            ctrl=self.current_point if self.curve_stage==2 else self.curve_control
            end=self.current_point if self.curve_stage==1 else self.curve_end
            path.quadTo(ctrl, end)
            canvas_painter.drawPath(path)

        if self.lasso_floating is not None:
            canvas_painter.drawImage(self.lasso_offset, self.lasso_floating)
        if self.lasso_path is not None:
            canvas_painter.setPen(QPen(Qt.darkBlue, 1, Qt.DashLine))
            canvas_painter.drawPath(self.lasso_path.translated(self.lasso_offset))
        elif self.current_tool=="lasso" and len(self.lasso_points)>1:
            canvas_painter.setPen(QPen(Qt.darkBlue, 1, Qt.DashLine))
            canvas_painter.drawPolyline(QPolygon(self.lasso_points))
        elif self.current_tool=="polygon" and self.poly_points:
            canvas_painter.setPen(QPen(self._apply_tool_alpha(self.active_draw_color), self.brush_size, self._get_line_pen_style(self.shape_line_style), Qt.RoundCap, Qt.RoundJoin))
            canvas_painter.drawPolyline(QPolygon(self.poly_points+[self.current_point]))
        
        self._update_floating_bar_position()
        canvas_painter.end()

    def save_undo_state(self):
        snapshot=(
            [layer.copy() for layer in self.layers],
            list(self.layer_opacities),
            list(self.layer_names),
            list(self.layer_visible),
            self.active_layer_index
        )
        self.undo_stack.append(snapshot)
        if len(self.undo_stack)>20:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def undo(self):
        if not self.undo_stack:
            return False
        current=(
            [layer.copy() for layer in self.layers],
            list(self.layer_opacities),
            list(self.layer_names),
            list(self.layer_visible),
            self.active_layer_index
        )
        self.redo_stack.append(current)
        self.layers, self.layer_opacities, self.layer_names, self.layer_visible, self.active_layer_index=self.undo_stack.pop()
        self.lasso_points=[]
        self.lasso_path=None
        self.lasso_floating=None
        self.lasso_offset=QPoint()
        self.lasso_dragging=False
        self.commit_transform()
        self.update()
        return True

    def redo(self):
        if not self.redo_stack:
            return False
        current=(
            [layer.copy() for layer in self.layers],
            list(self.layer_opacities),
            list(self.layer_names),
            list(self.layer_visible),
            self.active_layer_index
        )
        self.undo_stack.append(current)
        self.layers, self.layer_opacities, self.layer_names, self.layer_visible, self.active_layer_index=self.redo_stack.pop()
        self.lasso_points=[]
        self.lasso_path=None
        self.lasso_floating=None
        self.lasso_offset=QPoint()
        self.lasso_dragging=False
        self.commit_transform()
        self.update()
        return True

    def clear_all_layers(self):
        self.save_undo_state()
        for i, layer in enumerate(self.layers):
            layer.fill(Qt.white if i==0 else Qt.transparent)
        self.update()

    def save_session(self, folder_path):
        os.makedirs(folder_path, exist_ok=True)
        meta=[]
        for idx, (layer, opacity, name, vis) in enumerate(zip(self.layers, self.layer_opacities, self.layer_names, self.layer_visible)):
            fname=f"layer_{idx}.png"
            layer.save(os.path.join(folder_path, fname), "PNG")
            meta.append({"file": fname, "opacity": opacity, "name": name, "visible": vis})
        with open(os.path.join(folder_path, "session.json"), "w") as f:
            json.dump({"active": self.active_layer_index, "layers": meta}, f)

    def load_session(self, folder_path):
        meta_file=os.path.join(folder_path, "session.json")
        if not os.path.exists(meta_file):
            return False
        with open(meta_file, "r") as f:
            data=json.load(f)
        loaded_layers, loaded_opacities, loaded_names, loaded_vis=[], [], [], []
        for item in data["layers"]:
            img=QImage(os.path.join(folder_path, item["file"]))
            if img.isNull():
                return False
            loaded_layers.append(img.convertToFormat(QImage.Format_ARGB32))
            loaded_opacities.append(item["opacity"])
            loaded_names.append(item["name"])
            loaded_vis.append(item.get("visible", True))
        if loaded_layers:
            self.layers=loaded_layers
            self.base_canvas_size=loaded_layers[0].size()
            self.set_zoom(self.zoom_factor)
            self.layer_opacities=loaded_opacities
            self.layer_names=loaded_names
            self.layer_visible=loaded_vis
            self.active_layer_index=min(data.get("active", 1), len(self.layers)-1)
            self.update()
            return True
        return False
    
    def commit_lasso(self):
        if self.lasso_floating is not None:
            painter=QPainter(self.layers[self.active_layer_index])
            painter.drawImage(self.lasso_offset, self.lasso_floating)
            painter.end()
        self.lasso_points=[]
        self.lasso_path=None
        self.lasso_floating=None
        self.lasso_offset=QPoint()
        self.lasso_dragging=False
        self.commit_transform()
        self.update()

    def apply_transform(self, angle_delta=0, scale_val=None, flip_h=False, flip_v=False):
        if self.transform_base_img is None:
            if self.lasso_floating is not None:
                self.transform_base_img=self.lasso_floating.copy()
            else:
                self.save_undo_state()
                self.transform_layer_snapshot=self.layers[self.active_layer_index].copy()
                self.transform_base_img=self.transform_layer_snapshot.copy()
            self.transform_angle=0
            self.transform_scale=1.0

        self.transform_angle=(self.transform_angle+angle_delta)%360
        if scale_val is not None:
            self.transform_scale=max(0.2, min(4.0, scale_val))

        src=self.transform_base_img
        if flip_h or flip_v:
            src=src.mirrored(flip_h, flip_v)
            self.transform_base_img=src

        if self.lasso_floating is not None and self.lasso_path is not None:
            rect=self.lasso_path.boundingRect()
            cx, cy=rect.center().x(), rect.center().y()
        else:
            cx, cy=src.width()/2.0, src.height()/2.0

        t=QTransform()
        t.translate(cx, cy)
        t.rotate(self.transform_angle)
        t.scale(self.transform_scale, self.transform_scale)
        t.translate(-cx, -cy)

        if self.lasso_floating is not None:
            result=QImage(self.base_canvas_size, QImage.Format_ARGB32)
            result.fill(Qt.transparent)
            p=QPainter(result)
            p.setRenderHint(QPainter.SmoothPixmapTransform)
            p.setTransform(t)
            p.drawImage(0, 0, src)
            p.end()
            self.lasso_floating=result
        else:
            result=QImage(self.base_canvas_size, QImage.Format_ARGB32)
            result.fill(Qt.white if self.active_layer_index==0 else Qt.transparent)
            p=QPainter(result)
            p.setRenderHint(QPainter.SmoothPixmapTransform)
            p.setTransform(t)
            p.drawImage(0, 0, src)
            p.end()
            self.layers[self.active_layer_index]=result
        self.update()

    def commit_transform(self):
        self.transform_base_img=None
        self.transform_layer_snapshot=None
        self.transform_angle=0
        self.transform_scale=1.0

    def cancel_transform_or_lasso(self):
        if self.lasso_floating is not None:
            self.delete_lasso_selection()
            return
        if self.transform_layer_snapshot is not None:
            self.layers[self.active_layer_index]=self.transform_layer_snapshot.copy()
        self.layer_moving=False
        self.layer_move_offset=QPoint()
        self.commit_transform()
        self.update()

    def _init_floating_selection_bar(self):
        self.selection_bar=QFrame(self)
        self.selection_bar.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 235);
                border: 1.5px solid #0077b6;
                border-radius: 8px;
            }
            QPushButton {
                padding: 2px 6px;
                font-size: 11px;
                min-width: 24px;
            }
        """)
        lay=QHBoxLayout(self.selection_bar)
        lay.setContentsMargins(4, 3, 4, 3)
        lay.setSpacing(3)

        actions=[
            ("↺", "Rotate 90° CCW", lambda: self.apply_transform(angle_delta=-90)),
            ("↻", "Rotate 90° CW", lambda: self.apply_transform(angle_delta=90)),
            ("−", "Shrink Selection (-15%)", lambda: self.apply_transform(scale_val=self.transform_scale*0.85)),
            ("+", "Grow Selection (+15%)", lambda: self.apply_transform(scale_val=self.transform_scale*1.15)),
            ("⇄", "Flip Horizontal", lambda: self.apply_transform(flip_h=True)),
            ("⇅", "Flip Vertical", lambda: self.apply_transform(flip_v=True)),
            ("✔", "Confirm Selection", self._confirm_floating_bar),
            ("✖", "Delete Selection", self._cancel_floating_bar),
        ]
        for label, tip, fn in actions:
            b=QPushButton(label)
            b.setToolTip(tip)
            b.clicked.connect(fn)
            lay.addWidget(b)

        self.selection_bar.adjustSize()
        self.selection_bar.hide()

    def _confirm_floating_bar(self):
        self.commit_lasso()
        if self.on_selection_action:
            self.on_selection_action("confirm")

    def _cancel_floating_bar(self):
        self.delete_lasso_selection()
        if self.on_selection_action:
            self.on_selection_action("cancel")

    def _update_floating_bar_position(self):
        if self.lasso_floating is None or self.lasso_path is None:
            self.selection_bar.hide()
            return
        self.selection_bar.adjustSize()
        bounds=self.lasso_path.boundingRect().translated(self.lasso_offset)
        bar_w, bar_h=self.selection_bar.width(), self.selection_bar.height()

        x=int(bounds.right()*self.zoom_factor)+8
        y=int(bounds.top()*self.zoom_factor)
        if x+bar_w>self.width()-4:
            x=max(4, int(bounds.left()*self.zoom_factor))
            y=int(bounds.bottom()*self.zoom_factor)+8
        if y+bar_h>self.height()-4:
            y=max(4, int(bounds.top()*self.zoom_factor)-bar_h-8)

        self.selection_bar.move(max(4, min(self.width()-bar_w-4, x)), max(4, min(self.height()-bar_h-4, y)))
        self.selection_bar.show()
        self.selection_bar.raise_()

    def finish_polygon(self):
        if len(self.poly_points)>=3:
            self.save_undo_state()
            painter=QPainter(self.layers[self.active_layer_index])
            self._apply_shape_pen_and_brush(painter)
            painter.drawPolygon(QPolygon(self.poly_points))
            painter.end()
        self.poly_points=[]
        self.update()

    def export_image(self, file_path, transparent_bg=False):
        composite=QImage(self.base_canvas_size, QImage.Format_ARGB32)
        composite.fill(Qt.transparent if transparent_bg else Qt.white)
        painter=QPainter(composite)
        for idx, (layer, opacity, visible) in enumerate(zip(self.layers, self.layer_opacities, self.layer_visible)):
            if not visible or (transparent_bg and idx==0):
                continue
            painter.setOpacity(opacity)
            painter.drawImage(0, 0, layer)
        painter.end()
        return composite.save(file_path)

    def import_image_as_layer(self, file_path):
        img=QImage(file_path)
        if img.isNull(): return False
        self.commit_lasso()
        self.save_undo_state()
        scaled=img.convertToFormat(QImage.Format_ARGB32).scaled(self.base_canvas_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        new_layer=QImage(self.base_canvas_size, QImage.Format_ARGB32)
        new_layer.fill(Qt.transparent)
        p=QPainter(new_layer)
        p.drawImage((self.base_canvas_size.width()-scaled.width())//2, (self.base_canvas_size.height()-scaled.height())//2, scaled)
        p.end()
        self.layers.append(new_layer)
        self.layer_opacities.append(1.0)
        self.layer_names.append(os.path.splitext(os.path.basename(file_path))[0][:14])
        self.layer_visible.append(True)
        self.active_layer_index=len(self.layers)-1
        self.update()
        return True

    def copy_selection_to_clipboard(self):
        cb=QApplication.clipboard()
        if self.lasso_floating is not None:
            out=QImage(self.base_canvas_size, QImage.Format_ARGB32)
            out.fill(Qt.transparent)
            p=QPainter(out)
            p.drawImage(self.lasso_offset, self.lasso_floating)
            p.end()
            cb.setImage(out)
        else:
            cb.setImage(self.layers[self.active_layer_index])
        return True

    def paste_from_clipboard(self):
        img=QApplication.clipboard().image()
        if img.isNull(): return False
        self.commit_lasso()
        self.save_undo_state()
        pasted=img.convertToFormat(QImage.Format_ARGB32)
        if pasted.size()!=self.base_canvas_size:
            pasted=pasted.scaled(self.base_canvas_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.lasso_floating=pasted
        self.lasso_offset=QPoint(18, 18)
        path=QPainterPath()
        path.addRect(QRectF(0, 0, pasted.width(), pasted.height()))
        self.lasso_path=path
        self.update()
        return True

    def draw_styled_text(self, painter, pos, text, font, color, effect):
        painter.setFont(font)
        fm=QFontMetrics(font)
        if effect=="Drop Shadow":
            painter.setPen(QPen(QColor(0, 40, 70, 140)))
            painter.drawText(pos+QPoint(3, 3), text)
        elif effect=="Bubble Outline":
            painter.setPen(QPen(Qt.white))
            for dx, dy in [(-2,0),(2,0),(0,-2),(0,2),(-2,-2),(2,2),(-2,2),(2,-2)]:
                painter.drawText(pos+QPoint(dx, dy), text)
        if effect in ("Wavy (MS Paint)", "Arc / Rainbow"):
            x, n=pos.x(), max(1, len(text)-1)
            for idx, ch in enumerate(text):
                y_off=int(math.sin(idx*0.65)*max(5, font.pointSize()//3)) if effect=="Wavy (MS Paint)" else -int(math.sin((idx/n)*math.pi)*max(12, font.pointSize()))
                painter.setPen(QPen(color))
                painter.drawText(QPoint(x, pos.y()+y_off), ch)
                x += fm.horizontalAdvance(ch)
        else:
            painter.setPen(QPen(color))
            painter.drawText(pos, text)


class WavyMusicLabel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.text="♫ Loading soundtrack..."
        self.color=QColor("#004e7c")
        self.phase=0.0
        self.scroll_x=0.0
        self.setMinimumHeight(28)
        self.timer=QTimer(self)
        self.timer.timeout.connect(self._step)
        self.timer.start(45)

    def setText(self, text):
        self.text=text
        self.scroll_x=0.0
        self.update()

    def setColor(self, hex_color):
        self.color=QColor(hex_color)
        self.update()

    def _step(self):
        self.phase=(self.phase+0.18)%(2*math.pi)
        font=QFont("Trebuchet MS", 10, QFont.Bold)
        fm=QFontMetrics(font)
        text_w=fm.horizontalAdvance(self.text)
        if text_w>self.width()-8:
            gap=40
            self.scroll_x=(self.scroll_x+1.2)%(text_w+gap)
        else:
            self.scroll_x=0.0
        self.update()

    def paintEvent(self, event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setClipRect(self.rect())
        font=QFont("Trebuchet MS", 10, QFont.Bold)
        p.setFont(font)
        fm=QFontMetrics(font)
        p.setPen(self.color)
        base_y=(self.height()+fm.ascent()-fm.descent())//2
        text_w=fm.horizontalAdvance(self.text)
        needs_scroll=text_w>self.width()-8

        offsets=[4.0-self.scroll_x]
        if needs_scroll:
            offsets.append(4.0-self.scroll_x+text_w+40)

        for start_x in offsets:
            x=start_x
            for i, ch in enumerate(self.text):
                cw=fm.horizontalAdvance(ch)
                if x+cw>=0 and x<=self.width():
                    y_off=int(math.sin(self.phase+i*0.45)*3.0)
                    p.drawText(int(x), base_y+y_off, ch)
                x+=cw
        p.end()


#program window
class FunPadWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FunPad!")
        self.setCursor(create_retro_cursor())
        self.current_theme="Aqua Aero"
        self.base_dir=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        self.sfx_volume=0.55
        self.sfx_muted=False
        self.sfx_bank={}
        self.load_sfx_bank()

        self.playlist=QMediaPlaylist()
        self.music_player=QMediaPlayer()
        self.is_single_loop=False

        central_widget=QWidget()
        central_widget.setObjectName("central")
        main_layout=QVBoxLayout()

        music_bar=QHBoxLayout()
        self.now_playing_label=WavyMusicLabel()
        music_bar.addWidget(self.now_playing_label, stretch=1)

        self.prev_btn=QPushButton("⏮")
        self.prev_btn.setToolTip("Previous Track")
        self.prev_btn.clicked.connect(self.prev_track)
        music_bar.addWidget(self.prev_btn)

        self.play_pause_btn=QPushButton("⏸")
        self.play_pause_btn.setToolTip("Pause/Play")
        self.play_pause_btn.clicked.connect(self.toggle_music_playback)
        music_bar.addWidget(self.play_pause_btn)

        self.skip_btn=QPushButton("⏭")
        self.skip_btn.setToolTip("Next Track")
        self.skip_btn.clicked.connect(self.skip_track)
        music_bar.addWidget(self.skip_btn)

        self.loop_btn=QPushButton("🔁")
        self.loop_btn.setToolTip("Loop: Playlist")
        self.loop_btn.clicked.connect(self.toggle_loop_mode)
        music_bar.addWidget(self.loop_btn)

        self.bgm_slider=QSlider(Qt.Horizontal)
        self.bgm_slider.setRange(0, 100)
        self.bgm_slider.setValue(35)
        self.bgm_slider.setFixedWidth(90)
        self.bgm_slider.valueChanged.connect(self.music_player.setVolume)
        music_bar.addWidget(QLabel("BGM:"))
        music_bar.addWidget(self.bgm_slider)

        self.sfx_mute_btn=QPushButton("🔊")
        self.sfx_mute_btn.setToolTip("Mute/Unmute SFX")
        self.sfx_mute_btn.clicked.connect(self.toggle_sfx_mute)
        music_bar.addWidget(self.sfx_mute_btn)

        self.sfx_slider=QSlider(Qt.Horizontal)
        self.sfx_slider.setRange(0, 100)
        self.sfx_slider.setValue(55)
        self.sfx_slider.setFixedWidth(80)
        self.sfx_slider.valueChanged.connect(self.change_sfx_volume)
        music_bar.addWidget(QLabel("SFX:"))
        music_bar.addWidget(self.sfx_slider)

        music_bar.addWidget(QLabel("Theme:"))
        self.theme_combo=QComboBox()
        self.theme_combo.addItems(list(THEMES.keys()))
        self.theme_combo.currentTextChanged.connect(self.apply_theme)
        music_bar.addWidget(self.theme_combo)
        main_layout.addLayout(music_bar)

        workspace_layout=QHBoxLayout()
        left_widget=QWidget()
        left_widget.setFixedWidth(185)
        tool_panel=QVBoxLayout(left_widget)
        tool_panel.setContentsMargins(0, 0, 0, 0)
        tool_grid=QGridLayout()
        self.tool_buttons={}

        tool_defs=[
            ("pencil", "✏", "Pencil", "pencil.wav"),
            ("brush", "🖌", "Brush", "paint.wav"),
            ("spray", "💨", "Airbrush", "spray.wav"),
            ("eraser", "🧽", "Eraser", "eraser.wav"),
            ("bucket", "🪣", "Fill Bucket", "bucket.wav"),
            ("dropper", "💉", "Eyedropper", "dropper.wav"),
            ("lasso", "✂", "Lasso Select", "lasso select.wav"),
            ("move", "✥", "Move Selection/Layer", "pop.wav"),
            ("text", "T", "Text Tool", "text.wav"),
            ("sticker", "🫧", "Sticker Stamp", "pop.wav"),
            ("line", "╱", "Line", "line.wav"),
            ("rect", "▭", "Rectangle", "rectangle.wav"),
            ("ellipse", "◯", "Ellipse", "circle.wav"),
            ("triangle", "△", "Triangle", "triangle.wav"),
            ("star", "★", "Star", "star.wav"),
            ("round_rect", "▢", "Rounded Rectangle", "shape.wav"),
            ("polygon", "⬠", "Polygon", "polygon.wav"),
            ("curve", "〰", "Curve", "curve.wav"),
            
        ]
        for idx, (key, glyph, tooltip, sfx_name) in enumerate(tool_defs):
            btn=QPushButton()
            btn.setIcon(create_aero_icon(key))
            btn.setIconSize(QSize(24, 24))
            btn.setToolTip(tooltip)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, k=key, s=sfx_name: self.select_tool(k, s))
            self.tool_buttons[key]=btn
            tool_grid.addWidget(btn, idx//3, idx%3)
        tool_panel.addLayout(tool_grid)
        self.tool_options_layout=QVBoxLayout()
        tool_panel.addLayout(self.tool_options_layout)
        
        color_box=QHBoxLayout()
        self.primary_color_btn=QPushButton("Color 1")
        self.primary_color_btn.setToolTip("Primary Color (Left-Click)")
        self.primary_color_btn.clicked.connect(lambda: self.choose_color(secondary=False))

        self.secondary_color_btn=QPushButton("Color 2")
        self.secondary_color_btn.setToolTip("Secondary Color (Right-Click)")
        self.secondary_color_btn.clicked.connect(lambda: self.choose_color(secondary=True))

        swap_btn=QPushButton("⇄")
        swap_btn.setToolTip("Swap Colors (X)")
        swap_btn.setFixedWidth(30)
        swap_btn.clicked.connect(self.swap_colors)

        color_box.addWidget(self.primary_color_btn)
        color_box.addWidget(self.secondary_color_btn)
        color_box.addWidget(swap_btn)
        tool_panel.addLayout(color_box)
        QShortcut(QKeySequence("X"), self, self.swap_colors)


        self.size_label=QLabel("Brush Size: 4px")
        self.size_slider=QSlider(Qt.Horizontal)
        self.size_slider.setRange(1, 50)
        self.size_slider.setValue(4)
        self.size_slider.valueChanged.connect(self.change_brush_size)
        tool_panel.addWidget(self.size_label)
        tool_panel.addWidget(self.size_slider)

        self.tool_opacity_label=QLabel("Tool Opacity: 100%")
        self.tool_opacity_slider=QSlider(Qt.Horizontal)
        self.tool_opacity_slider.setRange(5, 100)
        self.tool_opacity_slider.setValue(100)
        self.tool_opacity_slider.valueChanged.connect(self.change_tool_opacity)
        tool_panel.addWidget(self.tool_opacity_label)
        tool_panel.addWidget(self.tool_opacity_slider)

        self.opacity_label=QLabel("Layer Opacity: 100%")
        self.opacity_slider=QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(0, 100)
        self.opacity_slider.setValue(100)
        self.opacity_slider.valueChanged.connect(self.change_layer_opacity)
        tool_panel.addWidget(self.opacity_label)
        tool_panel.addWidget(self.opacity_slider)
        zoom_row=QHBoxLayout()
        zoom_out_btn=QPushButton("−")
        zoom_out_btn.clicked.connect(lambda: self.set_canvas_zoom(self.canvas.zoom_factor-0.25))
        self.zoom_reset_btn=QPushButton("100%")
        self.zoom_reset_btn.clicked.connect(lambda: self.set_canvas_zoom(1.0))
        zoom_in_btn=QPushButton("+")
        zoom_in_btn.clicked.connect(lambda: self.set_canvas_zoom(self.canvas.zoom_factor+0.25))
        zoom_row.addWidget(zoom_out_btn)
        zoom_row.addWidget(self.zoom_reset_btn)
        zoom_row.addWidget(zoom_in_btn)
        tool_panel.addLayout(zoom_row)
        tool_panel.addStretch()

        right_panel=QVBoxLayout()
        history_row=QHBoxLayout()
        undo_btn=QPushButton("↩ Undo")
        undo_btn.clicked.connect(self.handle_undo)
        redo_btn=QPushButton("↪ Redo")
        redo_btn.clicked.connect(self.handle_redo)
        history_row.addWidget(undo_btn)
        history_row.addWidget(redo_btn)
        right_panel.addLayout(history_row)

        clip_row=QHBoxLayout()
        copy_btn=QPushButton("📋 Copy")
        copy_btn.clicked.connect(self.handle_copy)
        paste_btn=QPushButton("📥 Paste")
        paste_btn.clicked.connect(self.handle_paste)
        clip_row.addWidget(copy_btn)
        clip_row.addWidget(paste_btn)
        right_panel.addLayout(clip_row)

        QShortcut(QKeySequence("Ctrl+Z"), self, self.handle_undo)
        QShortcut(QKeySequence("Ctrl+Y"), self, self.handle_redo)
        QShortcut(QKeySequence("Ctrl+Shift+Z"), self, self.handle_redo)
        QShortcut(QKeySequence("Ctrl+C"), self, self.handle_copy)
        QShortcut(QKeySequence("Ctrl+V"), self, self.handle_paste)
        QShortcut(QKeySequence("Ctrl+S"), self, self.export_artwork)


        right_panel.addWidget(QLabel("Layers (Top to Bottom):"))

        self.layer_list=QListWidget()
        self.layer_list.setFixedWidth(165)
        self.layer_list.currentRowChanged.connect(self.on_layer_selected)
        self.layer_list.itemDoubleClicked.connect(self.rename_active_layer)
        right_panel.addWidget(self.layer_list)

        layer_btns=QHBoxLayout()
        add_layer_btn=QPushButton("+ Layer")
        add_layer_btn.clicked.connect(self.add_new_layer)
        del_layer_btn=QPushButton("- Del")
        del_layer_btn.clicked.connect(self.delete_active_layer)
        vis_layer_btn=QPushButton("👁")
        vis_layer_btn.setToolTip("Hide / Show Layer")
        vis_layer_btn.clicked.connect(self.toggle_layer_visibility)
        up_layer_btn=QPushButton("▲")
        up_layer_btn.setToolTip("Move Layer Up")
        up_layer_btn.clicked.connect(lambda: self.reorder_layer(1))
        down_layer_btn=QPushButton("▼")
        down_layer_btn.setToolTip("Move Layer Down")
        down_layer_btn.clicked.connect(lambda: self.reorder_layer(-1))
        for b in (add_layer_btn, del_layer_btn, vis_layer_btn, up_layer_btn, down_layer_btn):
            layer_btns.addWidget(b)
        right_panel.addLayout(layer_btns)

        resize_btn=QPushButton("📐 Canvas Size")
        resize_btn.clicked.connect(self.open_canvas_size_dialog)
        right_panel.addWidget(resize_btn)
        clear_btn=QPushButton("🗑 Clear Canvas")
        clear_btn.clicked.connect(self.confirm_clear_canvas)
        right_panel.addWidget(clear_btn)
        import_btn=QPushButton("🖼 Import Image")
        import_btn.clicked.connect(self.import_artwork)
        right_panel.addWidget(import_btn)
        export_btn=QPushButton("💾 Export Image")
        export_btn.clicked.connect(self.export_artwork)
        right_panel.addWidget(export_btn)

        self.canvas=CanvasWidget(
            800, 600,
            on_color_picked=self.update_color_button_style,
            on_selection_action=lambda kind: self.play_sfx("confirm success.wav" if kind=="confirm" else "close menu.wav")
        )
        
        self.update_color_button_style(self.canvas.brush_color)

        QShortcut(QKeySequence("Return"), self, self.canvas.finish_polygon)
        QShortcut(QKeySequence("Escape"), self, self.canvas.commit_lasso)
        QShortcut(QKeySequence("Delete"), self, self.canvas.delete_lasso_selection)


        self.scroll_area=QScrollArea()
        self.scroll_area.setWidget(self.canvas)
        self.scroll_area.setAlignment(Qt.AlignCenter)

        workspace_layout.addWidget(left_widget)
        workspace_layout.addWidget(self.scroll_area, stretch=1)
        workspace_layout.addLayout(right_panel)

        main_layout.addLayout(workspace_layout)

        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        self.select_tool("brush", "paint.wav")
        self.init_background_music()
        self.canvas.load_session(os.path.join(self.base_dir, "autosave"))
        self.refresh_layer_list()

        self.apply_theme(self.current_theme)
        self.aquarium=AeroAquariumOverlay(self, on_bubble_pop=lambda: self.play_sfx("pop.wav"))
        self.aquarium.setGeometry(self.rect())
        self.aquarium.raise_()

    def apply_theme(self, theme_name):
        self.current_theme=theme_name
        t=THEMES[theme_name]
        self.now_playing_label.setColor(t["text"])

        self.now_playing_label.setStyleSheet(f"font-weight: bold; color: {t['text']};")
        for key, btn in self.tool_buttons.items():
            btn.setIcon(create_aero_icon(key, t["accent"]))
        self.setStyleSheet(f"""
            QMainWindow, QWidget#central {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {t['bg_top']}, stop:1 {t['bg_bot']});
                color: {t['text']};
                font-family: "Trebuchet MS", "Segoe UI", sans-serif;
            }}
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {t['btn_top']}, stop:1 {t['btn_bot']});
                border: 1px solid {t['border']};
                border-radius: 6px;
                padding: 5px 8px;
                color: {t['text']};
                font-weight: bold;
            }}
            QPushButton:hover {{
                border: 2px solid {t['accent']};
            }}
            QPushButton:checked {{
                background: {t['accent']};
                color: white;
            }}
            QListWidget, QComboBox, QScrollArea {{
                background-color: {t['panel']};
                border: 1px solid {t['border']};
                border-radius: 6px;
            }}
        """)
        self.update_color_button_style()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "aquarium"):
            self.aquarium.setGeometry(self.rect())

    def load_sfx_bank(self):
        sfx_folder=os.path.join(self.base_dir, "sound", "sfx")
        for wav_path in glob.glob(os.path.join(sfx_folder, "*.wav")):
            effect=QSoundEffect()
            effect.setSource(QUrl.fromLocalFile(wav_path))
            effect.setVolume(0.55)
            self.sfx_bank[os.path.basename(wav_path)]=effect

    def play_sfx(self, filename):
        if self.sfx_muted:
            return
        effect=self.sfx_bank.get(filename)
        if effect and effect.source().isValid():
            effect.play()

    def change_sfx_volume(self, value):
        self.sfx_volume=value/100.0
        for effect in self.sfx_bank.values():
            effect.setVolume(self.sfx_volume)

    def toggle_sfx_mute(self):
        self.sfx_muted=not self.sfx_muted
        self.sfx_mute_btn.setText("🔇" if self.sfx_muted else "🔊")
        if not self.sfx_muted:
            self.play_sfx("pop.wav")

    def init_background_music(self):
        music_folder=os.path.join(self.base_dir, "sound", "music")
        wav_files=glob.glob(os.path.join(music_folder, "*.wav"))
        if not wav_files:
            self.now_playing_label.setText("♫ No .wav files found in sound/music/")
            return
        random.shuffle(wav_files)
        for path in wav_files:
            self.playlist.addMedia(QMediaContent(QUrl.fromLocalFile(path)))
        self.playlist.setPlaybackMode(QMediaPlaylist.Loop)
        self.playlist.currentMediaChanged.connect(self.update_now_playing_display)
        self.music_player.setPlaylist(self.playlist)
        self.music_player.setVolume(35)
        self.music_player.play()
        self.update_now_playing_display(self.playlist.currentMedia())

    def update_now_playing_display(self, media_content):
        if not media_content.isNull():
            name=os.path.splitext(os.path.basename(media_content.canonicalUrl().toLocalFile()))[0]
            self.now_playing_label.setText(f"♫ Now Playing: {name}")

    def prev_track(self):
        self.play_sfx("pop.wav")
        self.playlist.previous()
        if self.music_player.state()!=QMediaPlayer.PlayingState:
            self.music_player.play()
            self.play_pause_btn.setText("⏸")

    def toggle_music_playback(self):
        self.play_sfx("pop.wav")
        if self.music_player.state()==QMediaPlayer.PlayingState:
            self.music_player.pause()
            self.play_pause_btn.setText("▶")
        else:
            self.music_player.play()
            self.play_pause_btn.setText("⏸")

    def skip_track(self):
        self.play_sfx("pop.wav")
        self.playlist.next()
        if self.music_player.state()!=QMediaPlayer.PlayingState:
            self.music_player.play()
            self.play_pause_btn.setText("⏸")

    def toggle_loop_mode(self):
        self.play_sfx("pop.wav")
        self.is_single_loop=not self.is_single_loop
        if self.is_single_loop:
            self.playlist.setPlaybackMode(QMediaPlaylist.CurrentItemInLoop)
            self.loop_btn.setText("🔂")
            self.loop_btn.setToolTip("Loop: Single Song")
        else:
            self.playlist.setPlaybackMode(QMediaPlaylist.Loop)
            self.loop_btn.setText("🔁")
            self.loop_btn.setToolTip("Loop: Playlist")

    def select_tool(self, tool_key, sfx_filename):
        self.play_sfx(sfx_filename)
        self.canvas.current_tool=tool_key
        self.canvas.commit_lasso()
        self.canvas.poly_points=[]
        for key, btn in self.tool_buttons.items():
            btn.setChecked(key==tool_key)
        self.rebuild_tool_options(tool_key)

    def change_tool_opacity(self, value):
        self.tool_opacity_label.setText(f"Tool Opacity: {value}%")
        self.canvas.tool_opacity=value/100.0

    def rebuild_tool_options(self, tool_key):
        def clear_layout(layout):
            while layout.count():
                item=layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
                elif item.layout():
                    clear_layout(item.layout())
        clear_layout(self.tool_options_layout)

        def add_combo(label_text, items, current_val, setter):
            self.tool_options_layout.addWidget(QLabel(label_text))
            cb=QComboBox()
            for val, display in items:
                cb.addItem(display, val)
            idx=cb.findData(current_val)
            if idx>=0:
                cb.setCurrentIndex(idx)
            cb.currentIndexChanged.connect(lambda i: setter(cb.itemData(i)))
            self.tool_options_layout.addWidget(cb)

        if tool_key=="pencil":
            add_combo("Pencil Type:", [("hb", "HB Standard"), ("2b", "2B Soft"), ("pixel", "1px Pixel"), ("sketch", "Sketchy")],
                      self.canvas.pencil_style, lambda v: setattr(self.canvas, "pencil_style", v))
        elif tool_key=="brush":
            add_combo("Brush Kind:", [("round", "Round"), ("flat", "Flat Chisel"), ("marker", "Marker"), ("watercolor", "Watercolor")],
                      self.canvas.brush_style, lambda v: setattr(self.canvas, "brush_style", v))
        elif tool_key=="eraser":
            add_combo("Eraser Tip:", [("circle", "Round"), ("square", "Square")],
                      self.canvas.eraser_shape, lambda v: setattr(self.canvas, "eraser_shape", v))
        elif tool_key=="spray":
            add_combo("Spray Nozzle:", [("circle", "Round"), ("rect", "Square")],
                      self.canvas.spray_shape, lambda v: setattr(self.canvas, "spray_shape", v))
        elif tool_key in ("line", "curve"):
            add_combo("Line Style:", [("solid", "Solid"), ("dash", "Dashed"), ("dot", "Dotted"), ("dashdot", "Dash-Dot")],
                      self.canvas.line_style, lambda v: setattr(self.canvas, "line_style", v))
        elif tool_key in ("rect", "round_rect", "ellipse", "triangle", "star", "polygon"):
            add_combo("Fill Mode:", [("outline", "Outline Only"), ("fill", "Solid Fill (1°)"), ("both", "Outline+2° Fill")],
                      self.canvas.shape_mode, lambda v: setattr(self.canvas, "shape_mode", v))
            add_combo("Border Style:", [("solid", "Solid"), ("dash", "Dashed"), ("dot", "Dotted"), ("dashdot", "Dash-Dot")],
                      self.canvas.shape_line_style, lambda v: setattr(self.canvas, "shape_line_style", v))
        elif tool_key=="sticker":
            add_combo("Sticker Mode:", [("stamp", "Stamp"), ("brush", "Drag Brush")],
                      self.canvas.sticker_mode, lambda v: setattr(self.canvas, "sticker_mode", v))

            self.tool_options_layout.addWidget(QLabel("Sticker Pack:"))
            cat_cb=QComboBox()
            cat_cb.addItems(list(STICKER_CATEGORIES.keys()))
            self.tool_options_layout.addWidget(cat_cb)

            grid_holder=QWidget()
            sticker_grid=QGridLayout(grid_holder)
            sticker_grid.setContentsMargins(0, 2, 0, 2)
            self.tool_options_layout.addWidget(grid_holder)

            def make_sticker_icon(kind):
                pm=QPixmap(28, 28)
                pm.fill(Qt.transparent)
                p=QPainter(pm)
                draw_sticker_graphic(p, QPoint(14, 14), 22, kind)
                p.end()
                return QIcon(pm)

            def populate_stickers(cat_name):
                while sticker_grid.count():
                    it=sticker_grid.takeAt(0)
                    if it.widget():
                        it.widget().deleteLater()
                for idx, (kind, tip) in enumerate(STICKER_CATEGORIES[cat_name]):
                    b=QPushButton()
                    b.setIcon(make_sticker_icon(kind))
                    b.setIconSize(QSize(24, 24))
                    b.setToolTip(tip)
                    b.setFixedSize(36, 36)
                    b.clicked.connect(lambda _, k=kind: (
                        setattr(self.canvas, "active_sticker", k),
                        self.play_sfx("pop.wav")
                    ))
                    sticker_grid.addWidget(b, idx//4, idx%4)

            cat_cb.currentTextChanged.connect(populate_stickers)
            populate_stickers(cat_cb.currentText())

        elif tool_key=="move":
            self.tool_options_layout.addWidget(QLabel("Transform:"))
            rot_row=QHBoxLayout()
            ccw_btn=QPushButton("↺ 90°")
            ccw_btn.clicked.connect(lambda: self.canvas.apply_transform(angle_delta=-90))
            cw_btn=QPushButton("↻ 90°")
            cw_btn.clicked.connect(lambda: self.canvas.apply_transform(angle_delta=90))
            fh_btn=QPushButton("⇄")
            fh_btn.setToolTip("Flip Horizontal")
            fh_btn.clicked.connect(lambda: self.canvas.apply_transform(flip_h=True))
            fv_btn=QPushButton("⇅")
            fv_btn.setToolTip("Flip Vertical")
            fv_btn.clicked.connect(lambda: self.canvas.apply_transform(flip_v=True))
            for b in (ccw_btn, cw_btn, fh_btn, fv_btn):
                rot_row.addWidget(b)
            self.tool_options_layout.addLayout(rot_row)

            scale_lbl=QLabel("Scale: 100%")
            scale_sl=QSlider(Qt.Horizontal)
            scale_sl.setRange(25, 250)
            scale_sl.setValue(100)
            scale_sl.valueChanged.connect(lambda v: (
                scale_lbl.setText(f"Scale: {v}%"),
                self.canvas.apply_transform(scale_val=v/100.0)
            ))
            self.tool_options_layout.addWidget(scale_lbl)
            self.tool_options_layout.addWidget(scale_sl)

            self.tool_options_layout.addWidget(QLabel("Layer Transform:"))
            confirm_row=QHBoxLayout()
            ok_btn=QPushButton("✔ Apply")
            ok_btn.setToolTip("Confirm Transform")
            ok_btn.clicked.connect(lambda: (
                self.canvas.commit_lasso(),
                self.play_sfx("confirm success.wav"),
                self.rebuild_tool_options(tool_key)
            ))
            cancel_btn=QPushButton("✖ Revert")
            cancel_btn.setToolTip("Revert Transform")
            cancel_btn.clicked.connect(lambda: (
                self.canvas.cancel_transform_or_lasso(),
                self.play_sfx("close menu.wav"),
                self.rebuild_tool_options(tool_key)
            ))
            confirm_row.addWidget(ok_btn)
            confirm_row.addWidget(cancel_btn)
            self.tool_options_layout.addLayout(confirm_row)

    def set_canvas_zoom(self, factor):
        self.canvas.set_zoom(factor)
        self.zoom_reset_btn.setText(f"{int(round(self.canvas.zoom_factor*100))}%")

    def wheelEvent(self, event):
        if event.modifiers() & Qt.ControlModifier:
            step=0.25 if event.angleDelta().y()>0 else -0.25
            self.set_canvas_zoom(self.canvas.zoom_factor+step)
            event.accept()
        else:
            super().wheelEvent(event)
    

    def update_color_button_style(self, _color=None):
        for btn, col in [(self.primary_color_btn, self.canvas.brush_color), (self.secondary_color_btn, self.canvas.secondary_color)]:
            text_color="white" if col.lightness()<128 else "black"
            btn.setStyleSheet(
                f"background-color: {col.name()}; color: {text_color}; padding: 5px 2px; font-weight: bold;"
            )

    def choose_color(self, secondary=False):
        self.play_sfx("open menu.wav")
        current=self.canvas.secondary_color if secondary else self.canvas.brush_color
        title="Select Secondary Color (Right-Click)" if secondary else "Select Primary Color (Left-Click)"
        color=QColorDialog.getColor(current, self, title)
        if color.isValid():
            self.play_sfx("confirm success.wav")
            if secondary:
                self.canvas.secondary_color=color
            else:
                self.canvas.brush_color=color
            self.update_color_button_style(color)
            if self.canvas.current_tool in ("eraser", "dropper"):
                self.select_tool("brush", "paint.wav")
        else:
            self.play_sfx("close menu.wav")

    def swap_colors(self):
        self.play_sfx("pop.wav")
        self.canvas.brush_color, self.canvas.secondary_color=self.canvas.secondary_color, self.canvas.brush_color
        self.update_color_button_style()

    def change_brush_size(self, value):
        self.canvas.brush_size=value
        self.size_label.setText(f"Brush Size: {value}px")

    def change_layer_opacity(self, value):
        self.opacity_label.setText(f"Layer Opacity: {value}%")
        self.canvas.set_active_layer_opacity(value/100.0)

    def refresh_layer_list(self):
        self.layer_list.blockSignals(True)
        self.layer_list.clear()
        for i in range(len(self.canvas.layers)-1, -1, -1):
            eye="👁" if self.canvas.layer_visible[i] else "🚫"
            self.layer_list.addItem(f"{eye} {self.canvas.layer_names[i]}")
        ui_row=len(self.canvas.layers)-1-self.canvas.active_layer_index
        self.layer_list.setCurrentRow(ui_row)
        self.opacity_slider.setValue(int(self.canvas.layer_opacities[self.canvas.active_layer_index]*100))
        self.layer_list.blockSignals(False)

    def on_layer_selected(self, ui_row):
        if ui_row<0:
            return
        self.canvas.active_layer_index=len(self.canvas.layers)-1-ui_row
        self.opacity_slider.setValue(int(self.canvas.layer_opacities[self.canvas.active_layer_index]*100))

    def add_new_layer(self):
        self.play_sfx("new layer.wav")
        self.canvas.save_undo_state()
        self.canvas.add_layer()
        self.canvas.layer_names.append(f"Layer {len(self.canvas.layers)-1}")
        self.canvas.layer_visible.append(True)
        self.refresh_layer_list()

    def delete_active_layer(self):
        if len(self.canvas.layers)<=1 or self.canvas.active_layer_index==0:
            return 
        self.play_sfx("delete layer.wav")
        self.canvas.save_undo_state()
        idx=self.canvas.active_layer_index
        self.canvas.layers.pop(idx)
        self.canvas.layer_opacities.pop(idx)
        self.canvas.layer_names.pop(idx)
        self.canvas.layer_visible.pop(idx)
        self.canvas.active_layer_index=max(0, idx-1)
        self.canvas.update()
        self.refresh_layer_list()

    def toggle_layer_visibility(self):
        self.play_sfx("pop.wav")
        idx=self.canvas.active_layer_index
        self.canvas.layer_visible[idx]=not self.canvas.layer_visible[idx]
        self.canvas.update()
        self.refresh_layer_list()

    def rename_active_layer(self, _item=None):
        idx=self.canvas.active_layer_index
        if idx==0:
            return
        self.play_sfx("open menu.wav")
        current_name=self.canvas.layer_names[idx]
        new_name, ok=QInputDialog.getText(
            self, "Rename Layer", "Layer name:", text=current_name
        )
        if ok and new_name.strip():
            self.canvas.save_undo_state()
            self.canvas.layer_names[idx]=new_name.strip()[:20]
            self.play_sfx("confirm success.wav")
            self.refresh_layer_list()
        else:
            self.play_sfx("close menu.wav")

    def reorder_layer(self, direction):
        if self.canvas.move_layer(direction):
            self.play_sfx("pop.wav")
            self.refresh_layer_list()

    def handle_undo(self):
        if self.canvas.undo():
            self.play_sfx("undo.wav")
            self.refresh_layer_list()

    def handle_redo(self):
        if self.canvas.redo():
            self.play_sfx("redo.wav")
            self.refresh_layer_list()

    def open_canvas_size_dialog(self):
        self.play_sfx("open menu.wav")
        dlg=CanvasSizeDialog(self.canvas.base_canvas_size, self)
        if dlg.exec_()==QDialog.Accepted:
            new_size, scale_contents=dlg.get_resize_data()
            self.canvas.resize_canvas(new_size, scale_contents)
            self.play_sfx("confirm success.wav")
        else:
            self.play_sfx("close menu.wav")

    def confirm_clear_canvas(self):
        self.play_sfx("open menu.wav")
        reply=QMessageBox.question(
            self, "Clear Canvas", "Clear all layers? This can be undone with Undo.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply==QMessageBox.Yes:
            self.play_sfx("eraser.wav")
            self.canvas.clear_all_layers()
        else:
            self.play_sfx("close menu.wav")

    def handle_copy(self):
        if self.canvas.copy_selection_to_clipboard():
            self.play_sfx("copy.wav")

    def handle_paste(self):
        if self.canvas.paste_from_clipboard():
            self.play_sfx("paste.wav")

    def import_artwork(self):
        self.play_sfx("open menu.wav")
        file_path, _=QFileDialog.getOpenFileName(
            self, "Import Image as Layer", self.base_dir,
            "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if file_path:
            if self.canvas.import_image_as_layer(file_path):
                self.play_sfx("confirm success.wav")
                self.refresh_layer_list()
        else:
            self.play_sfx("close menu.wav")

    def export_artwork(self):
      self.canvas.commit_lasso()
      self.play_sfx("open menu.wav")
      file_path, selected_filter=QFileDialog.getSaveFileName(
          self, "Export Artwork", os.path.join(self.base_dir, "funpad_art.png"),
          "PNG Image (*.png);;Transparent PNG (*.png);;JPEG Image (*.jpg *.jpeg)"
      )
      if file_path:
          transparent=("Transparent PNG" in selected_filter)
          if self.canvas.export_image(file_path, transparent_bg=transparent):
                self.play_sfx("saved.wav")
                QMessageBox.information(self, "Exported!", f"Saved artwork to:\n{file_path}")
      else:
          self.play_sfx("close menu.wav")

    def closeEvent(self, event):
        self.play_sfx("confirm pending.wav")
        reply=QMessageBox.question(
            self, "Exit FunPad", "Save your drawing session before closing?",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel, QMessageBox.Save
        )
        if reply==QMessageBox.Save:
            self.canvas.save_session(os.path.join(self.base_dir, "autosave"))
            event.accept()
        elif reply==QMessageBox.Discard:
            event.accept()
        else:
            self.play_sfx("close menu.wav")
            event.ignore()


def main():
    app=QApplication(sys.argv)
    window=FunPadWindow()
    window.show()
    sys.exit(app.exec_())

if __name__=="__main__":
    main()