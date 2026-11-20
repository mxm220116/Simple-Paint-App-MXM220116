import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget
from PyQt5.QtGui import QImage
from PyQt5.QtCore import Qt, QPoint

# PHASE 1: implementing multiple layers (bottom-to-top list of QImages)
# using the following references (will update as i work):
    # https://www.pythonguis.com/tutorials/pyqt6-bitmap-graphics/
    # https://www.geeksforgeeks.org/python/pyqt5-create-paint-application/

class CanvasWidget(QWidget):
    def __init__(self, width=800, height=600):
        super().__init__()
        self.setFixedSize(width, height)

        self.layers=[]
        self.active_layer_index=0

        #create base/canvas background (solid white)
        base_layer=QImage(self.size(), QImage.Format_ARGB32)
        base_layer.fill(Qt.white)
        self.layers.append(base_layer)

        #create transparent drawing layer 1 on top of the base
        drawing_layer=QImage(self.size(), QImage.Format_ARGB32)
        drawing_layer.fill(Qt.transparent)
        self.layers.append(drawing_layer)
        self.active_layer_index=1

        #state variables
        self.drawing=False
        self.last_point=QPoint()
        self.brush_color=Qt.black
        self.brush_size=4

    def add_layer(self):
        #adds new transparent layer to the top of the stack
        new_layer=QImage(self.size(), QImage.Format_ARGB32)
        new_layer.fill(Qt.transparent)
        self.layers.append(new_layer)
        self.active_layer_index=len(self.layers)-1
        self.update()

#program window
class FunPadWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FunPad-Phase 1 Prototype")
        self.canvas=CanvasWidget(800, 600)
        self.setCentralWidget(self.canvas)


if __name__=="__main__":
    app=QApplication(sys.argv)
    window=FunPadWindow()
    window.show()
    sys.exit(app.exec_())