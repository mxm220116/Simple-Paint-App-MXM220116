import glob
import os
import random
import sys

from collections import deque
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QSlider, QLabel, QColorDialog, QFrame, QGridLayout
from PyQt5.QtGui import QImage, QPen, QPainter, QColor
from PyQt5.QtCore import Qt, QPoint, QRect, QUrl
from PyQt5.QtMultimedia import QSoundEffect, QMediaPlayer, QMediaPlaylist, QMediaContent

# PHASE 1: implementing multiple layers (bottom-to-top list of QImages)
# using the following references (will update as i work):
    # https://www.pythonguis.com/tutorials/pyqt6-bitmap-graphics/
    # https://www.geeksforgeeks.org/python/pyqt5-create-paint-application/
    # https://www.youtube.com/watch?v=Mu1qi5kswxc
    # https://doc.qt.io/qt-5/qpainter.html#CompositionMode-enum
    # https://doc.qt.io/qt-5/qpainter.html#setOpacity
    # https://doc.qt.io/qt-5/qsoundeffect.html
    # https://www.pythonguis.com/tutorials/pyqt-dialogs/
    # https://doc.qt.io/archives/qt-5.15/qmediaplaylist.html


class CanvasWidget(QWidget):
    def __init__(self, width=800, height=600, on_color_picked=None):
        super().__init__()
        self.setFixedSize(width, height)
        self.on_color_picked=on_color_picked

        self.layers=[]
        self.layer_opacities=[]
        self.active_layer_index=0

        #create base/canvas background (solid white at 100% opacity)
        drawing_layer=QImage(self.size(), QImage.Format_ARGB32)
        drawing_layer.fill(Qt.white)
        self.layers.append(drawing_layer)
        self.layer_opacities.append(1.0)

        #create transparent drawing layer 1 on top of the base
        drawing_layer=QImage(self.size(), QImage.Format_ARGB32)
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
        self.brush_size=4

    def set_active_layer_opacity(self, opacity_float):
        self.layer_opacities[self.active_layer_index]=opacity_float
        self.update()

    def add_layer(self):
        #adds new transparent layer to the top of the stack
        new_layer=QImage(self.size(), QImage.Format_ARGB32)
        new_layer.fill(Qt.transparent)
        self.layers.append(new_layer)
        self.layer_opacities.append(1.0)
        self.active_layer_index=len(self.layers)-1
        self.update()

    def pick_color_at(self, pos):
        if not self.rect().contains(pos):
            return
        composite=QImage(self.size(), QImage.Format_ARGB32)
        painter=QPainter(composite)
        for layer, opacity in zip(self.layers, self.layer_opacities):
            painter.setOpacity(opacity)
            painter.drawImage(0, 0, layer)
        painter.end()

        picked=QColor(composite.pixel(pos))
        self.brush_color=picked
        if self.on_color_picked:
            self.on_color_picked(picked)

    def flood_fill(self, start_pos):
        if not self.rect().contains(start_pos):
            return
        img=self.layers[self.active_layer_index]
        target_rgba=img.pixel(start_pos)
        replacement_rgba=self.brush_color.rgba()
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

        if self.current_tool=="eraser":
            painter.setCompositionMode(QPainter.CompositionMode_Clear)
            pen=QPen(Qt.transparent, self.brush_size, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            painter.setPen(pen)
            painter.drawLine(self.last_point, pos)
        elif self.current_tool=="pencil":
            pen=QPen(self.brush_color, 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            painter.setPen(pen)
            painter.drawLine(self.last_point, pos)
        elif self.current_tool=="spray":
            painter.setPen(QPen(self.brush_color, 2))
            radius=max(6, self.brush_size*2)
            for _ in range(radius*2):
                dx=random.randint(-radius, radius)
                dy=random.randint(-radius, radius)
                if dx*dx+dy*dy<=radius*radius:
                    painter.drawPoint(pos.x()+dx, pos.y()+dy)
        else:  # standard brush
            pen=QPen(self.brush_color, self.brush_size, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            painter.setPen(pen)
            painter.drawLine(self.last_point, pos)

        painter.end()
        self.last_point=pos
        self.update()

    def draw_shape(self, painter, p1, p2):
        pen=QPen(self.brush_color, self.brush_size, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen)
        rect=QRect(p1, p2).normalized()
        if self.current_tool=="line":
            painter.drawLine(p1, p2)
        elif self.current_tool=="rect":
            painter.drawRect(rect)
        elif self.current_tool=="ellipse":
            painter.drawEllipse(rect)

    #mouse event tracking 
    def mousePressEvent(self, event):
        if event.button()!=Qt.LeftButton:
            return
        pos=event.pos()
        if self.current_tool=="dropper":
            self.pick_color_at(pos)
            return
        if self.current_tool=="bucket":
            self.flood_fill(pos)
            return

        self.drawing = True
        self.start_point = pos
        self.last_point = pos
        self.current_point = pos
        if self.current_tool in ("pencil", "brush", "spray", "eraser"):
            self.draw_freehand_step(pos)

    def mouseMoveEvent(self, event):
        if not ((event.buttons() & Qt.LeftButton) and self.drawing):
            return
        self.current_point=event.pos()
        if self.current_tool in ("pencil" "brush", "spray", "eraser"):
            self.draw_freehand_step(event.pos)
        else:
            self.update()
 
    def mouseReleaseEvent(self, event):
        if event.button()==Qt.LeftButton and self.drawing():
            if self.current_tool in ("line", "rect", "ellipse"):
                painter=QPainter(self.layers[self.active_layer_index])
                self.draw_shape(painter, self.start_point, event.pos())
                painter.end()
            self.drawing=False
            self.update()

    #compositing layers
    def paintEvent(self, event):
        canvas_painter=QPainter(self)
        for layer, opacity in zip(self.layers, self.layer_opacities):
            canvas_painter.setOpacity(opacity)
            canvas_painter.drawImage(self.rect(), layer, layer.rect())
        canvas_painter.setOpacity(1.0)
        if self.drawing and self.current_tool in ("line", "rect", "ellipse"):
            self.draw_shape(canvas_painter, self.start_point, self. current_point)
        canvas_painter.end()


#program window
class FunPadWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FunPad-Phase 2 Prototype")

        self.click_sound=QSoundEffect()
        sound_path=os.path.join(os.path.dirname(__file__), "water splash.mp3")
        if os.path.exists(sound_path):
            self.click_sound.setSource(QUrl.fromLocalFile(sound_path))
            self.click_sound.setVolume(0.5)

        central_widget=QWidget()
        main_layout=QVBoxLayout()
        toolbar_layout=QHBoxLayout()
        self.canvas=CanvasWidget(800, 600)
        #self.setCentralWidget(self.canvas)

        self.color_btn=QPushButton("Brush Color")
        self.update_color_button_style(self.canvas.brush_color)
        self.color_btn.clicked.connect(self.choose_color)
        toolbar_layout.addWidget(self.color_btn)

        self.eraser_btn=QPushButton("Mode: Pen")
        self.eraser_btn.setCheckable(True)
        self.eraser_btn.setStyleSheet("padding:6px; font-weight:bold;")
        self.eraser_btn.clicked.connect(self.toggle_eraser)
        toolbar_layout.addWidget(self.eraser_btn)

        main_layout.addLayout(toolbar_layout)
        main_layout.addWidget(self.canvas)
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
    

    def play_ui_sound(self):
        if self.click_sound.source().isValid():
            self.click_sound.play()

    def update_color_button_style(self, color):
        text_color="white" if color.lightness()<128 else "black"
        self.color_btn.setStyleSheet(f"background-color: {color.name()}; color: {text_color}; padding: 6px; font-weight: bold;")

    def choose_color(self):
        self.play_ui_sound()
        color=QColorDialog.getColor(self.canvas.brush_color, self, "Select Brush Color")
        if color.isValid():
            self.canvas.brush_color=color
            self.canvas.eraser_mode=False
            self.eraser_btn.setChecked(False)
            self.eraser_btn.setText("Mode: Pen")
            self.eraser_btn.setStyleSheet("padding: 6px; font-weight: bold;")
            self.update_color_button_style(color)

    def toggle_eraser(self):
        self.play_ui_sound()
        self.canvas.eraser_mode=self.eraser_btn.isChecked()
        if self.canvas.eraser_mode:
            self.eraser_btn.setText("Mode: Eraser")
            self.eraser_btn.setStyleSheet("background-color: #ffcccc; color: #900; padding: 6px; font-weight: bold;")
        else:
            self.eraser_btn.setText("Mode: Pen")
            self.eraser_btn.setStyleSheet("padding: 6px; font-weight:bold;")



if __name__=="__main__":
    app=QApplication(sys.argv)
    window=FunPadWindow()
    window.show()
    sys.exit(app.exec_())