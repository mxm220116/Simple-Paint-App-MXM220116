# FunPad!

## Demo
Demo Video: https://youtu.be/BVWo5YXIVVI

## GitHub Repository
GitHub Repo: https://github.com/mxm220116/Simple-Paint-App-MXM220116

**FunPad!** is my take on a Frutiger Aero-themed drawing app, with my UI, SFX/music, tools and user experience heavily influenced by early 2000s software 
like MS Paint and the Nintendo DSi Photo Editor, both of which brought lots of joy throughout my childhood. 

As it stands, it's functional and fits the theme I was going for, but I will make sure to polish it even more in future releases, hopefully with an even more engaging UI and possibly some more tools!

## Features

* **Drawing and Shape Tools:** Pencil (HB, 2B, 1px Pixel, Sketchy), Brush (Round, Flat Chisel, Marker, Watercolor), Airbrush, Eraser, Fill Bucket, Eyedropper, Line, Curve, Rectangle, Rounded Rectangle, Ellipse, Triangle, Star, and Polygon.
* **Selection and Transform:** Freehand Lasso selection with cut, drag, delete, rotate, flip, and scale controls.
* **Multi-Layer Canvas:** Add, delete, reorder, rename, toggle visibility, and adjust opacity for individual layers on top of a solid background layer.
* **Stickers and WordArt Text:** Built-in stickers, as well as option to add them via a freehand brush, alongside custom text styling (Wavy, Arc/Rainbow, Drop Shadow, and Bubble Outline), as inspired by the Nintendo DSi Photo Editor and MS Paint.
* **Themes and Atmosphere:** Switch between Aqua Aero, Eco Lime, Sunset Vista, and Lavender Glass themes with custom UI sound effects, a shuffled `.wav` music jukebox, and a floating bubble and fish overlay.
* **Session Autosave and Export:** Prompts users to confirm if they want to close the window without saving their changes, imports images as new layers, and exports artwork to PNG, Transparent PNG, or JPEG.

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` or `Ctrl+Shift+Z` | Redo |
| `Ctrl+C` | Copy active layer or lasso selection |
| `Ctrl+V` | Paste image from clipboard |
| `Ctrl+S` | Export artwork |
| `X` | Swap primary and secondary colors |
| `Ctrl + Scroll` | Zoom canvas in or out |
| `Enter` | Finish polygon shape |
| `Esc` | Commit floating lasso selection |
| `Delete` | Delete floating lasso selection |

## Setup and Run

1. Install PyQt5: `pip install PyQt5`
2. Ensure the music and SFX files are properly inside `sound/music/` and `sound/sfx/` respectively. Alternatively, you can choose to include your own music, so long as you own all rights to it or do not plan to make any copyright material publicly available.
3. Switch to the `src` directory: `cd src`
4. Run the app: `python project.py`

## Repository Structure

- **`src/project.py`:** Contains the full app with separated canvas rendering, layer compositing, undo/redo tools and lasso transformations (`CanvasWidget`) from the main window UI, themes and audio display (`FunPadWindow`), alongside helper dialogs (`TextToolDialog`, `CanvasSizeDialog`) and the transparent animated border overlay (`AeroAquariumOverlay`).
- **`requirements.txt`:** Includes the third-party dependency (`PyQt5`) needed to run the app.
- **`sound/music/` and `sound/sfx/`:** Stores the `.wav` background tracks and UI sound effects loaded at startup relative to the repository root.


## References and Attributions

### Tutorials and Guides
- **PythonGUIs (Bitmap Graphics):** `QPainter`, `QPen`, `QBrush`, and `QPixmap`/`QImage` drawing - https://www.pythonguis.com/tutorials/pyqt-bitmap-graphics/
- **PythonGUIs (PyQt6 Bitmap Graphics):** Freehand canvas mouse-event drawing workflow - https://www.pythonguis.com/tutorials/pyqt6-bitmap-graphics/
- **GeeksforGeeks (PyQt5 Paint App):** Basic paint window, pen sizes, and color selection - https://www.geeksforgeeks.org/python/pyqt5-create-paint-application/
- **YouTube Tutorial:** PyQt5 drawing application setup and canvas basics - https://www.youtube.com/watch?v=Mu1qi5kswxc
- **ZetCode (PyQt5 Painting):** Custom shapes, gradients, and `QPainterPath` curves - https://zetcode.com/gui/pyqt5/painting/
- **PythonGUIs (PyQt Dialogs):** Custom `QDialog` creation and `.exec_()` handling - https://www.pythonguis.com/tutorials/pyqt-dialogs/
- **PythonGUIs (PyQt Layouts):** Nesting `QVBoxLayout`, `QHBoxLayout`, and `QGridLayout` - https://www.pythonguis.com/tutorials/pyqt-layouts/

### Painting, Shapes and Gradients
- **`QPainter::CompositionMode`:** Transparent eraser with `CompositionMode_Clear` - https://doc.qt.io/qt-5/qpainter.html#CompositionMode-enum
- **`QPainter::setOpacity`:** Layer and tool opacity - https://doc.qt.io/qt-5/qpainter.html#setOpacity
- **`QPainter::drawPolygon`:** Drawing stars, triangles, polygons, using custom cursors - https://doc.qt.io/qt-5/qpainter.html#drawPolygon
- **`QPainter::setClipPath`:** Cutting out and clearing lasso selections - https://doc.qt.io/qt-5/qpainter.html#setClipPath
- **`QPainterPath::quadTo`:** Curved lines for the curve tool and leaf sticker - https://doc.qt.io/qt-5/qpainterpath.html#quadTo
- **`QPainterPath::cubicTo`:** Rounded curves for the heart sticker - https://doc.qt.io/qt-5/qpainterpath.html#cubicTo
- **`QPainterPath::addRoundedRect`:** Rounded rectangle sticker shape - https://doc.qt.io/qt-5/qpainterpath.html#addRoundedRect
- **`QPainterPath::united`:** Merging circles into a single cloud sticker - https://doc.qt.io/qt-5/qpainterpath.html#united
- **`QPainterPath::simplified`:** Merging overlapping vector path shapes - https://doc.qt.io/qt-5/qpainterpath.html#simplified
- **`QLinearGradient`:** Aero UI buttons, backgrounds and sticker shading - https://doc.qt.io/qt-5/qlineargradient.html
- **`QRadialGradient`:** Glossy bubble shading in stickers and aquarium overlay - https://doc.qt.io/qt-5/qradialgradient.html
- **`QTransform`:** Rotating and scaling layers and lasso selections - https://doc.qt.io/qt-5/qtransform.html

### Images, Text and Clipboard
- **`QImage::save` and `QImage::mirrored`:** Exporting layers to PNG/JPG and flipping artwork - https://doc.qt.io/qt-5/qimage.html#save
- **`QPainter::drawText`:** Drawing styled and wavy WordArt text - https://doc.qt.io/qt-5/qpainter.html#drawText
- **`QPainter::drawText(QRect, ...)`:** Centering text and symbols inside boxes - https://doc.qt.io/qt-5/qpainter.html#drawText-10
- **`QFont`:** Setting font family, point size, bold, and italic - https://doc.qt.io/qt-5/qfont.html
- **`QFontMetrics`:** Measuring character widths for wavy and scrolling text - https://doc.qt.io/qt-5/qfontmetrics.html
- **`QIcon` and `QCursor`:** Custom Aero tool icons and retro cursor - https://doc.qt.io/qt-5/qicon.html and https://doc.qt.io/qt-5/qcursor.html
- **`QClipboard`:** Copying and pasting canvas layers or selections - https://doc.qt.io/qt-5/qclipboard.html

### Audio and Animation
- **`QSoundEffect` and `setVolume`:** Loading and playing tool UI sound effects - https://doc.qt.io/qt-5/qsoundeffect.html#setVolume
- **`QMediaPlayer`:** Background music playback, pause and volume - https://doc.qt.io/qt-5/qmediaplayer.html
- **`QMediaPlaylist`:** Shuffling, skipping and looping background tracks - https://doc.qt.io/archives/qt-5.15/qmediaplaylist.html
- **`QTimer`:** Driving aquarium animation and scrolling music label - https://doc.qt.io/qt-5/qtimer.html

### Widgets, Dialogs, Events and Styling
- **`QFileDialog::getOpenFileName` and `getSaveFileName`:** Importing images and exporting artwork - https://doc.qt.io/qt-5/qfiledialog.html#getSaveFileName
- **`QColorDialog::getColor`:** Primary/secondary and text color pickers - https://doc.qt.io/qt-5/qcolordialog.html#getColor
- **`QInputDialog::getText`:** Double-click layer renaming prompt - https://doc.qt.io/qt-5/qinputdialog.html#getText
- **`QMessageBox`:** Clear canvas and save-on-exit confirmation prompts - https://doc.qt.io/qt-5/qmessagebox.html
- **`QDialogButtonBox::StandardButton`:** Ok and Cancel dialog buttons - https://doc.qt.io/qt-5/qdialogbuttonbox.html#StandardButton-enum
- **`QSpinBox::valueChanged`:** Aspect-ratio-locked width and height inputs - https://doc.qt.io/qt-5/qspinbox.html#valueChanged
- **`QFontComboBox` and `QComboBox`:** Font selector, theme switcher, and tool option dropdowns - https://doc.qt.io/qt-5/qfontcombobox.html and https://doc.qt.io/qt-5/qcombobox.html
- **`QListWidget`:** Layer stack display and row selection - https://doc.qt.io/qt-5/qlistwidget.html
- **`QScrollArea`:** Scrollable view for zoomed-in canvases - https://doc.qt.io/qt-5/qscrollarea.html
- **`QAbstractSlider::valueChanged`:** Brush size, opacity, and volume sliders - https://doc.qt.io/qt-5/qabstractslider.html#valueChanged
- **`QLayout::takeAt`:** Clearing and rebuilding tool option controls - https://doc.qt.io/qt-5/qlayout.html#takeAt
- **`QShortcut`:** Keyboard shortcuts (`Ctrl+Z`, `Ctrl+Y`, `Ctrl+S`, `X`, etc.) - https://doc.qt.io/qt-5/qshortcut.html
- **`QSize`:** Tracking and scaling base canvas dimensions - https://doc.qt.io/qt-5/qsize.html
- **`QWidget::resizeEvent` and `wheelEvent`:** Resizing aquarium overlay and `Ctrl + Scroll` zooming - https://doc.qt.io/qt-5/qwidget.html#resizeEvent
- **`Qt::WidgetAttribute`:** Click-through transparent overlay (`WA_TransparentForMouseEvents`) - https://doc.qt.io/qt-5/qt.html#WidgetAttribute-enum
- **`QObject::setObjectName` and Qt Style Sheets:** Styling themes and `#central` gradient background - https://doc.qt.io/qt-5/stylesheet-syntax.html

### Sound Effects, Tools and Soundtrack
- **UI Sound Effects:** Royalty-free sound effects sourced from [Pixabay](https://pixabay.com/sound-effects/) under the Pixabay Content License.
- **Audio Conversion Tool:** [iCoTec MP3 to WAV Converter](https://icotec.com/pages/mp3-to-wav-converter) (used to convert background music tracks to `.wav` for `QMediaPlaylist`).
- **Background Music (Bandcamp):**
  - *Aquapulse Vol. 1* - White Space Audio: https://whitespaceaudio.bandcamp.com/album/aquapulse-vol-1
  - *Perfect World* - White Space Audio: https://whitespaceaudio.bandcamp.com/album/perfect-world
  - *Virtual Aquarium Tour (Romance Package)* - White Space Audio: https://whitespaceaudio.bandcamp.com/album/virtual-aquarium-tour-romance-package
  - *Oculus* - White Space Audio: https://whitespaceaudio.bandcamp.com/album/oculus
  - *Digipool* - White Space Audio: https://whitespaceaudio.bandcamp.com/album/digipool
  - *w w w . d e e p d i v e . c o m* - White Space Audio: https://whitespaceaudio.bandcamp.com/album/w-w-w-d-e-e-p-d-i-v-e-c-o-m
  - *Promised Land* - ax14: https://ax14.bandcamp.com/album/promised-land
  - *Haunted Structure* - Underwater Computing: https://underwater-computing.bandcamp.com/album/haunted-structure
  - *--26* - vod123: https://vod123.bandcamp.com/album/--26

### Frameworks and Documentation
- **PyQt5 Reference Guide (Riverbank Computing):** https://www.riverbankcomputing.com/static/Docs/PyQt5/
- **Qt 5 Widgets (`QtWidgets` - `QMainWindow`, `QDialog`, `QScrollArea`, `QSlider`, `QShortcut`):** https://doc.qt.io/qt-5/qtwidgets-module.html
- **Qt 5 2D Graphics and Painting (`QtGui` - `QPainter`, `QImage`, `QPixmap`, `QPainterPath`, `QTransform`, gradients):** https://doc.qt.io/qt-5/qtgui-module.html
- **Qt 5 Multimedia (`QtMultimedia` - `QSoundEffect`, `QMediaPlayer`, `QMediaPlaylist`):** https://doc.qt.io/qt-5/qtmultimedia-module.html
- **Python 3 Standard Library (`collections.deque`, `json`, `math`, `glob`, `random`):** https://docs.python.org/3/library/

