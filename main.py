import os
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QSlider, QLabel, QColorDialog
from PyQt5.QtGui import QImage, QPen, QPainter, QColor
from PyQt5.QtCore import Qt, QPoint, QUrl
from PyQt5.QtMultimedia import QSoundEffect

# PHASE 1: implementing multiple layers (bottom-to-top list of QImages)
# using the following references (will update as i work):
    # https://www.pythonguis.com/tutorials/pyqt6-bitmap-graphics/
    # https://www.geeksforgeeks.org/python/pyqt5-create-paint-application/
    # https://www.youtube.com/watch?v=Mu1qi5kswxc
    # https://doc.qt.io/qt-5/qpainter.html#CompositionMode-enum
    # https://doc.qt.io/qt-5/qpainter.html#setOpacity
    # https://doc.qt.io/qt-5/qsoundeffect.html


class CanvasWidget(QWidget):
    def __init__(self, width=800, height=600):
        super().__init__()
        self.setFixedSize(width, height)

        self.layers=[]
        self.layer_opacities=[]
        self.active_layer_index=0

        #create base/canvas background (solid white at 100% opacity)
        drawing_layer=QImage(self.size(), QImage.Format_ARGB32)
        drawing_layer.fill(Qt.transparent)
        self.layers.append(drawing_layer)
        self.layer_opacities.append(1.0)

        #create transparent drawing layer 1 on top of the base
        drawing_layer=QImage(self.size(), QImage.Format_ARGB32)
        drawing_layer.fill(Qt.transparent)
        self.layers.append(drawing_layer)
        self.active_layer_index=1

        #state variables
        self.drawing=False
        self.last_point=QPoint()
        self.brush_color=QColor(Qt.black)
        self.brush_size=4
        self.eraser_mode=False

    def set_active_layer_opacity(self, opacity_float):
        self.layer_opacities[self.active_layer_index]=opacity_float
        self.update()

    def add_layer(self):
        #adds new transparent layer to the top of the stack
        new_layer=QImage(self.size(), QImage.Format_ARGB32)
        new_layer.fill(Qt.transparent)
        self.layers.append(new_layer)
        self.active_layer_index=len(self.layers)-1
        self.update()

    #mouse event tracking 
    def mousePressEvent(self, event):
        if event.button()==Qt.LeftButton:
            self.drawing=True
            self.last_point=event.pos()

    def mouseMoveEvent(self, event):
        if (event.buttons() & Qt.LeftButton) and self.drawing:
            #draw directly onto currently active layer
            active_image=self.layers[self.active_layer_index]
            painter=QPainter(active_image)

            #erasing
            if self.eraser_mode:
                painter.setCompositionMode(QPainter.CompositionMode_Clear)
                pen=QPen(Qt.transparent, self.brush_size, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            else:
                painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
                pen=QPen(self.brush_color, self.brush_size, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            
            #make standard smooth pen
            painter.setPen(pen)
            painter.drawLine(self.last_point, event.pos())
            painter.end()
            self.last_point=event.pos()
            self.update()
 
    def mouseReleaseEvent(self, event):
        if event.button()==Qt.LeftButton:
            self.drawing=False

    #compositing layers
    def paintEvent(self, event):
        canvas_painter=QPainter(self)
        for layer, opacity in zip(self.layers, self.layer_opacities):
            canvas_painter.setOpacity(opacity)
            canvas_painter.drawImage(self.rect(), layer, layer.rect())
        canvas_painter.setOpacity(1.0)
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


if __name__=="__main__":
    app=QApplication(sys.argv)
    window=FunPadWindow()
    window.show()
    sys.exit(app.exec_())