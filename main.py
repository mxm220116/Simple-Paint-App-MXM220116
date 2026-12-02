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
    QFontComboBox, QSpinBox, QCheckBox, QDialogButtonBox, QFileDialog
)
from PyQt5.QtGui import QImage, QPen, QPainter, QColor, QPolygonF, QPolygon, QPainterPath, QKeySequence, QFont
from PyQt5.QtCore import Qt, QPoint, QPointF, QRect, QUrl
from PyQt5.QtMultimedia import QSoundEffect, QMediaPlayer, QMediaPlaylist, QMediaContent

# PHASE 3: fixing ui and adding any additional tools
# using the following references (will update as i work):
    # https://www.pythonguis.com/tutorials/pyqt6-bitmap-graphics/
    # https://www.geeksforgeeks.org/python/pyqt5-create-paint-application/
    # https://www.youtube.com/watch?v=Mu1qi5kswxc
    # https://doc.qt.io/qt-5/qpainter.html#CompositionMode-enum
    # https://doc.qt.io/qt-5/qpainter.html#setOpacity
    # https://doc.qt.io/qt-5/qsoundeffect.html
    # https://www.pythonguis.com/tutorials/pyqt-dialogs/
    # https://doc.qt.io/archives/qt-5.15/qmediaplaylist.html
    # https://doc.qt.io/qt-5/qmediaplayer.html
    # https://doc.qt.io/qt-5/qpainter.html#drawPolygon
    # https://doc.qt.io/qt-5/qpainterpath.html#quadTo
    # https://www.pythonguis.com/tutorials/pyqt-dialogs
    # https://doc.qt.io/qt-5/qmessagebox.html
    # https://doc.qt.io/qt-5/qshortcut.html
    # https://doc.qt.io/qt-5/qimage.html#save
    # https://doc.qt.io/qt-5/qpainter.html#drawText
    # https://doc.qt.io/qt-5/qfont.html
    # https://doc.qt.io/qt-5/qfiledialog.html#getSaveFileName
    # https://doc.qt.io/qt-5/qpainter.html#setClipPath








class TextToolDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Text")
        layout=QVBoxLayout(self)

        layout.addWidget(QLabel("Enter Text:"))
        self.text_input=QLineEdit()
        self.text_input.setPlaceholderText("Type something...")
        layout.addWidget(self.text_input)

        row=QHBoxLayout()
        self.font_box=QFontComboBox()
        self.size_spin=QSpinBox()
        self.size_spin.setRange(8, 144)
        self.size_spin.setValue(24)
        row.addWidget(self.font_box)
        row.addWidget(QLabel("Size:"))
        row.addWidget(self.size_spin)
        layout.addLayout(row)

        style_row=QHBoxLayout()
        self.bold_chk=QCheckBox("Bold")
        self.italic_chk=QCheckBox("Italic")
        style_row.addWidget(self.bold_chk)
        style_row.addWidget(self.italic_chk)
        layout.addLayout(style_row)

        buttons=QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_text_data(self):
        font=self.font_box.currentFont()
        font.setPointSize(self.size_spin.value())
        font.setBold(self.bold_chk.isChecked())
        font.setItalic(self.italic_chk.isChecked())
        return self.text_input.text(), font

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
        self.layer_names=["Background", "Layer 1"]
        self.layer_visible=[True, True]
        self.undo_stack=[]
        self.redo_stack=[]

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
        for layer, opacity, visible in zip(self.layers, self.layer_opacities, self.layer_visible):
            if not visible:
                continue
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
          pen=QPen(self.brush_color, max(1, self.brush_size//2), Qt.SolidLine, Qt.SquareCap, Qt.MiterJoin)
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
        elif self.current_tool=="star":
            cx, cy=rect.center().x(), rect.center().y()
            rx, ry=rect.width()/2.0, rect.height()/2.0
            points=[]
            for i in range(10):
                angle=math.radians(-90+i*36)
                scale=1.0 if i%2==0 else 0.4
                points.append(QPointF(cx+rx*scale*math.cos(angle), cy+ry*scale*math.sin(angle)))
            painter.drawPolygon(QPolygonF(points))
        elif self.current_tool=="round_rect":
          painter.drawRoundedRect(rect, 15, 15)
        elif self.current_tool=="triangle":
          top=QPoint(rect.center().x(), rect.top())
          bl=QPoint(rect.left(), rect.bottom())
          br=QPoint(rect.right(), rect.bottom())
          painter.drawPolygon(QPolygon([top, bl, br]))

    #mouse event tracking 
    def mousePressEvent(self, event):
        if self.current_tool!="lasso" and self.lasso_floating is not None:
            self.commit_lasso()
        if event.button()!=Qt.LeftButton:
            return
        pos=event.pos()
        if self.current_tool=="dropper":
            self.pick_color_at(pos)
            return
        if self.current_tool=="bucket":
            self.flood_fill(pos)
            return
        if self.current_tool=="text":
            dlg=TextToolDialog(self)
            if dlg.exec_()==QDialog.Accepted:
                text, font=dlg.get_text_data()
                if text.strip():
                    self.save_undo_state()
                    painter=QPainter(self.layers[self.active_layer_index])
                    painter.setPen(QPen(self.brush_color))
                    painter.setFont(font)
                    painter.drawText(pos, text)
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
                self.save_undo_state()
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
        pos=event.pos()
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
            elif (event.buttons()&Qt.LeftButton) and self.drawing:
                self.lasso_points.append(pos)
                self.update()
                return

        if not ((event.buttons() & Qt.LeftButton) and self.drawing):
            return
        self.current_point=event.pos()
        if self.current_tool in ("pencil", "brush", "spray", "eraser"):
            self.draw_freehand_step(event.pos())
        else:
            self.update()
 
    def mouseReleaseEvent(self, event):
        if event.button()!=Qt.LeftButton:
            return
        if self.current_tool=="lasso":
            if self.lasso_dragging:
                self.lasso_dragging=False
                self.update()
                return
            if self.drawing and len(self.lasso_points) >= 3:
                path=QPainterPath(QPointF(self.lasso_points[0]))
                for pt in self.lasso_points[1:]:
                    path.lineTo(QPointF(pt))
                path.closeSubpath()
                self.lasso_path=path

                active_img=self.layers[self.active_layer_index]
                cutout=QImage(self.size(), QImage.Format_ARGB32)
                cutout.fill(Qt.transparent)
                p_cut=QPainter(cutout)
                p_cut.setClipPath(path)
                p_cut.drawImage(0, 0, active_img)
                p_cut.end()

                p_clear=QPainter(active_img)
                p_clear.setClipPath(path)
                p_clear.setCompositionMode(QPainter.CompositionMode_Clear)
                p_clear.fillRect(self.rect(), Qt.transparent)
                p_clear.end()

                self.lasso_floating=cutout
                self.lasso_offset=QPoint(0, 0)
            self.drawing=False
            self.update()
            return

        if self.drawing:
            if self.current_tool in ("line", "rect", "ellipse", "star", "round_rect", "triangle"):
                painter=QPainter(self.layers[self.active_layer_index])
                self.draw_shape(painter, self.start_point, event.pos())
                painter.end()
            elif self.current_tool=="curve":
                if self.curve_stage==1:
                    self.curve_end=event.pos()
                    self.curve_control=QPoint(
                        (self.curve_start.x()+self.curve_end.x())//2,
                        (self.curve_start.y()+self.curve_end.y())//2
                    )
                    self.curve_stage=2
                elif self.curve_stage==2:
                    painter=QPainter(self.layers[self.active_layer_index])
                    painter.setPen(QPen(self.brush_color, self.brush_size, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
                    path=QPainterPath(self.curve_start)
                    path.quadTo(event.pos(), self.curve_end)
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
        for layer, opacity, visible in zip(self.layers, self.layer_opacities, self.layer_visible):
            if not visible:
                continue
            canvas_painter.setOpacity(opacity)
            canvas_painter.drawImage(self.rect(), layer, layer.rect())
        canvas_painter.setOpacity(1.0)
        if self.drawing and self.current_tool in ("line", "rect", "ellipse", "star", "round_rect", "triangle"):
            self.draw_shape(canvas_painter, self.start_point, self. current_point)
        elif self.current_tool=="curve" and self.curve_stage > 0:
            canvas_painter.setPen(QPen(self.brush_color, self.brush_size, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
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
        elif self.current_tool=="lasso" and len(self.lasso_points) > 1:
            canvas_painter.setPen(QPen(Qt.darkBlue, 1, Qt.DashLine))
            canvas_painter.drawPolyline(QPolygon(self.lasso_points))
        elif self.current_tool=="polygon" and self.poly_points:
            canvas_painter.setPen(QPen(self.brush_color, self.brush_size, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            canvas_painter.drawPolyline(QPolygon(self.poly_points + [self.current_point]))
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
        self.update()

    def finish_polygon(self):
        if len(self.poly_points) >= 3:
            self.save_undo_state()
            painter=QPainter(self.layers[self.active_layer_index])
            painter.setPen(QPen(self.brush_color, self.brush_size, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawPolygon(QPolygon(self.poly_points))
            painter.end()
        self.poly_points=[]
        self.update()

    def export_image(self, file_path):
        composite=QImage(self.size(), QImage.Format_ARGB32)
        composite.fill(Qt.white)
        painter=QPainter(composite)
        for layer, opacity, visible in zip(self.layers, self.layer_opacities, self.layer_visible):
            if not visible:
                continue
            painter.setOpacity(opacity)
            painter.drawImage(0, 0, layer)
        painter.end()
        return composite.save(file_path)


#program window
class FunPadWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FunPad Phase 3")
        self.base_dir=os.path.dirname(os.path.abspath(__file__))

        self.sfx_bank={}
        self.load_sfx_bank()

        self.playlist=QMediaPlaylist()
        self.music_player=QMediaPlayer()
        self.is_single_loop=False

        central_widget=QWidget()
        main_layout=QVBoxLayout()

        music_bar=QHBoxLayout()
        self.now_playing_label=QLabel("♫ Loading soundtrack...")
        self.now_playing_label.setStyleSheet("font-weight: bold; color: #004e7c;")
        music_bar.addWidget(self.now_playing_label, stretch=1)

        self.prev_btn=QPushButton("⏮")
        self.prev_btn.setToolTip("Previous Track")
        self.prev_btn.clicked.connect(self.prev_track)
        music_bar.addWidget(self.prev_btn)

        self.play_pause_btn=QPushButton("⏸")
        self.play_pause_btn.setToolTip("Pause / Play")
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
        music_bar.addWidget(QLabel("Vol:"))
        music_bar.addWidget(self.bgm_slider)
        main_layout.addLayout(music_bar)

        workspace_layout=QHBoxLayout()
        tool_panel=QVBoxLayout()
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
            ("text", "T", "Text Tool", "text.wav"),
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
            btn=QPushButton(glyph)
            btn.setToolTip(tooltip)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, k=key, s=sfx_name: self.select_tool(k, s))
            self.tool_buttons[key]=btn
            tool_grid.addWidget(btn, idx//2, idx%2)
        tool_panel.addLayout(tool_grid)
        
        self.color_btn=QPushButton("Brush Color")
        self.color_btn.clicked.connect(self.choose_color)
        tool_panel.addWidget(self.color_btn)

        #not used anymore? maybe some? still need to debug
        #self.setCentralWidget(self.canvas)

        self.size_label=QLabel("Brush Size: 4px")
        self.size_slider=QSlider(Qt.Horizontal)
        self.size_slider.setRange(1, 50)
        self.size_slider.setValue(4)
        self.size_slider.valueChanged.connect(self.change_brush_size)
        tool_panel.addWidget(self.size_label)
        tool_panel.addWidget(self.size_slider)

        self.opacity_label=QLabel("Layer Opacity: 100%")
        self.opacity_slider=QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(0, 100)
        self.opacity_slider.setValue(100)
        self.opacity_slider.valueChanged.connect(self.change_layer_opacity)
        tool_panel.addWidget(self.opacity_label)
        tool_panel.addWidget(self.opacity_slider)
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

        QShortcut(QKeySequence("Ctrl+Z"), self, self.handle_undo)
        QShortcut(QKeySequence("Ctrl+Y"), self, self.handle_redo)

        right_panel.addWidget(QLabel("Layers (Top to Bottom):"))
        self.layer_list=QListWidget()
        self.layer_list.setFixedWidth(160)
        self.layer_list.currentRowChanged.connect(self.on_layer_selected)
        right_panel.addWidget(self.layer_list)

        layer_btns=QHBoxLayout()
        add_layer_btn=QPushButton("+ Layer")
        add_layer_btn.clicked.connect(self.add_new_layer)
        del_layer_btn=QPushButton("- Del")
        del_layer_btn.clicked.connect(self.delete_active_layer)
        vis_layer_btn=QPushButton("👁 Hide/Show")
        vis_layer_btn.clicked.connect(self.toggle_layer_visibility)
        layer_btns.addWidget(add_layer_btn)
        layer_btns.addWidget(del_layer_btn)
        layer_btns.addWidget(vis_layer_btn)
        right_panel.addLayout(layer_btns)

        clear_btn=QPushButton("🗑 Clear Canvas")
        clear_btn.clicked.connect(self.confirm_clear_canvas)
        right_panel.addWidget(clear_btn)
        export_btn=QPushButton("💾 Export Image")
        export_btn.clicked.connect(self.export_artwork)
        right_panel.addWidget(export_btn)

        self.canvas=CanvasWidget(800, 600, on_color_picked=self.update_color_button_style)
        self.update_color_button_style(self.canvas.brush_color)

        QShortcut(QKeySequence("Return"), self, self.canvas.finish_polygon)
        QShortcut(QKeySequence("Escape"), self, self.canvas.commit_lasso)

        workspace_layout.addLayout(tool_panel)
        workspace_layout.addWidget(self.canvas)
        workspace_layout.addLayout(right_panel)
        main_layout.addLayout(workspace_layout)

        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        self.select_tool("brush", "paint.wav")
        self.init_background_music()
        self.canvas.load_session(os.path.join(self.base_dir, "autosave"))
        self.refresh_layer_list()
    

    def load_sfx_bank(self):
        sfx_folder=os.path.join(self.base_dir, "sound", "sfx")
        for wav_path in glob.glob(os.path.join(sfx_folder, "*.wav")):
            effect=QSoundEffect()
            effect.setSource(QUrl.fromLocalFile(wav_path))
            effect.setVolume(0.55)
            self.sfx_bank[os.path.basename(wav_path)]=effect

    def play_sfx(self, filename):
        effect=self.sfx_bank.get(filename)
        if effect and effect.source().isValid():
            effect.play()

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
            active=(key==tool_key)
            btn.setChecked(active)
            btn.setStyleSheet(
                "background-color: #bde0fe; border: 1px solid #0077b6; font-weight: bold; padding: 5px;"
                if active else "padding: 5px;"
            )

    def update_color_button_style(self, color):
        text_color="white" if color.lightness()<128 else "black"
        self.color_btn.setStyleSheet(
            f"background-color: {color.name()}; color: {text_color}; padding: 6px; font-weight: bold;"
        )

    def choose_color(self):
        self.play_sfx("open menu.wav")
        color=QColorDialog.getColor(self.canvas.brush_color, self, "Select Brush Color")
        if color.isValid():
            self.play_sfx("confirm success.wav")
            self.canvas.brush_color=color
            self.update_color_button_style(color)
            if self.canvas.current_tool in ("eraser", "dropper"):
                self.select_tool("brush", "paint.wav")
        else:
            self.play_sfx("close menu.wav")

    def change_brush_size(self, value):
        self.canvas.brush_size=value
        self.size_label.setText(f"Brush Size: {value}px")

    def change_layer_opacity(self, value):
        self.opacity_label.setText(f"Layer Opacity: {value}%")
        self.canvas.set_active_layer_opacity(value/100.0)

    def refresh_layer_list(self):
        self.layer_list.blockSignals(True)
        self.layer_list.clear()
        # Show top layer at top of list
        for i in range(len(self.canvas.layers)-1, -1, -1):
            eye="👁" if self.canvas.layer_visible[i] else "🚫"
            self.layer_list.addItem(f"{eye} {self.canvas.layer_names[i]}")
        ui_row=len(self.canvas.layers)-1-self.canvas.active_layer_index
        self.layer_list.setCurrentRow(ui_row)
        self.opacity_slider.setValue(int(self.canvas.layer_opacities[self.canvas.active_layer_index] * 100))
        self.layer_list.blockSignals(False)

    def on_layer_selected(self, ui_row):
        if ui_row<0:
            return
        self.canvas.active_layer_index=len(self.canvas.layers)-1-ui_row
        self.opacity_slider.setValue(int(self.canvas.layer_opacities[self.canvas.active_layer_index] * 100))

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

    def handle_undo(self):
        if self.canvas.undo():
            self.play_sfx("undo.wav")
            self.refresh_layer_list()

    def handle_redo(self):
        if self.canvas.redo():
            self.play_sfx("redo.wav")
            self.refresh_layer_list()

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

    def export_artwork(self):
      self.canvas.commit_lasso()
      self.play_sfx("open menu.wav")
      file_path, _=QFileDialog.getSaveFileName(
          self, "Export Artwork", os.path.join(self.base_dir, "funpad_art.png"),
          "PNG Image (*.png);;JPEG Image (*.jpg *.jpeg)"
      )
      if file_path:
          if self.canvas.export_image(file_path):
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


if __name__=="__main__":
    app=QApplication(sys.argv)
    window=FunPadWindow()
    window.show()
    sys.exit(app.exec_())