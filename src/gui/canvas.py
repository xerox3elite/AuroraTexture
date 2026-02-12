"""
AuroraTexture 1.0 – Galaxie Edition
Canvas pixel editor (pinceau, gomme, pipette, grille)
"""

from PySide6.QtCore import Qt, QRect, QPoint, Signal
from PySide6.QtGui import QPainter, QPen, QBrush, QColor, QMouseEvent, QPixmap, QImage
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QColorDialog, QScrollArea


from PIL import Image, ImageQt


class PixelCanvas(QWidget):
    """
    Canvas pour édition pixel par pixel.
    - Affiche une image PIL en grille.
    - Permet de peindre, gommer, pipetter.
    - Émet un signal quand l'image est modifiée.
    """

    pixelChanged = Signal(object)  # émet l'image PIL mise à jour

    def __init__(self, pil_image, parent=None):
        super().__init__(parent)

        self._img = pil_image.convert("RGBA") if pil_image is not None else None
        self._qimage = None
        self._update_qimage()

        # Paramètres d'affichage
        self.cell_size = 16  # taille d'un pixel à l'écran
        self.grid_visible = True

        # Outils
        self.mode = "brush"  # brush / eraser / picker
        self.brush_color = QColor(255, 255, 255, 255)
        self.background_color = QColor(10, 10, 20)

        # Souris
        self._mouse_down = False
        self._last_pos = None

        self.setMouseTracking(True)
        self._update_size_hint()
        
        self.setAttribute(Qt.WA_StaticContents)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        
    def set_zoom(self, factor: float):
        """
        Ajuste le zoom interne (taille des cellules).
        factor = 1.0 → taille normale
        """
        self.cell_size = max(2, int(16 * factor))  # base 16px, multiplié par zoom
        self._update_size_hint()
        self.update()

    # -------------------------------------------------------------------------
    #  IMAGE / QIMAGE
    # -------------------------------------------------------------------------
    def _update_qimage(self):
        if self._img is None:
            self._qimage = None
            return
        self._qimage = ImageQt.ImageQt(self._img)

    def _update_size_hint(self):
        if self._img is None:
            self.setMinimumSize(400, 400)
            return
        w, h = self._img.size
        self.setMinimumSize(w * self.cell_size, h * self.cell_size)
        self.resize(w * self.cell_size, h * self.cell_size)

    def set_image(self, pil_image):
        if pil_image is None:
            return
        self._img = pil_image.convert("RGBA")
        self._update_qimage()
        self._update_size_hint()
        self.update()

    def get_image(self):
        return self._img

    # -------------------------------------------------------------------------
    #  MODES / OPTIONS
    # -------------------------------------------------------------------------
    def set_mode(self, mode: str):
        if mode in ("brush", "eraser", "picker"):
            self.mode = mode

    def set_brush_color(self, color: QColor):
        self.brush_color = color

    def set_grid_visible(self, visible: bool):
        self.grid_visible = visible
        self.update()

    def set_cell_size(self, size: int):
        self.cell_size = max(2, min(64, size))
        self._update_size_hint()
        self.update()

    # -------------------------------------------------------------------------
    #  COORDONNÉES
    # -------------------------------------------------------------------------
    def _pos_to_pixel(self, pos: QPoint):
        if self._img is None:
            return None
        x = pos.x() // self.cell_size
        y = pos.y() // self.cell_size
        w, h = self._img.size
        if 0 <= x < w and 0 <= y < h:
            return x, y
        return None

    # -------------------------------------------------------------------------
    #  PAINT
    # -------------------------------------------------------------------------
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), self.background_color)

        if self._qimage is None:
            painter.setPen(QPen(QColor(120, 120, 160)))
            painter.drawText(self.rect(), Qt.AlignCenter, "Aucune image")
            return

        w, h = self._img.size
        for y in range(h):
            for x in range(w):
                src_color = QColor(self._qimage.pixel(x, y))
                if src_color.alpha() == 0:
                    continue
                rect = QRect(x * self.cell_size, y * self.cell_size,
                             self.cell_size, self.cell_size)
                painter.fillRect(rect, src_color)

        if self.grid_visible:
            self._draw_grid(painter)

    def _draw_grid(self, painter: QPainter):
        w, h = self._img.size
        pen = QPen(QColor(255, 255, 255, 180))  # blanc semi-transparent
        pen.setWidth(1)
        painter.setPen(pen)

        for x in range(w + 1):
            px = x * self.cell_size
            painter.drawLine(px, 0, px, h * self.cell_size)
        for y in range(h + 1):
            py = y * self.cell_size
            painter.drawLine(0, py, w * self.cell_size, py)

    # -------------------------------------------------------------------------
    #  SOURIS
    # -------------------------------------------------------------------------
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._mouse_down = True
            self._last_pos = event.position().toPoint()
            self._apply_tool_at(event.position().toPoint())

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._mouse_down:
            pos = event.position().toPoint()
            if self._last_pos is None or pos != self._last_pos:
                self._apply_tool_at(pos)
                self._last_pos = pos

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._mouse_down = False
            self._last_pos = None

    # -------------------------------------------------------------------------
    #  OUTILS
    # -------------------------------------------------------------------------
    def _apply_tool_at(self, pos: QPoint):
        if self._img is None:
            return

        pixel = self._pos_to_pixel(pos)
        if pixel is None:
            return

        x, y = pixel
        if self.mode == "brush":
            self._paint_pixel(x, y, self.brush_color)
        elif self.mode == "eraser":
            self._erase_pixel(x, y)
        elif self.mode == "picker":
            self._pick_color(x, y)

        self._update_qimage()
        self.update()
        self.pixelChanged.emit(self._img)

    def _paint_pixel(self, x: int, y: int, color: QColor):
        pixels = self._img.load()
        pixels[x, y] = (color.red(), color.green(), color.blue(), color.alpha())

    def _erase_pixel(self, x: int, y: int):
        pixels = self._img.load()
        pixels[x, y] = (0, 0, 0, 0)

    def _pick_color(self, x: int, y: int):
        pixels = self._img.load()
        r, g, b, a = pixels[x, y]
        self.brush_color = QColor(r, g, b, a)

    # -------------------------------------------------------------------------
    #  ZOOM / ADAPTATION
    # -------------------------------------------------------------------------
    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta > 0:
            self.set_cell_size(self.cell_size + 1)
        elif delta < 0:
            self.set_cell_size(self.cell_size - 1)
        event.accept()

class PixelEditorWindow(QWidget):
    def __init__(self, pil_image, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        # Canvas
        self.canvas = PixelCanvas(pil_image)

        # Toolbar
        layout.addWidget(self._build_toolbar())

        # Scroll area pour éviter le débordement
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.canvas)
        layout.addWidget(scroll, 1)

    def _build_toolbar(self):
        bar = QWidget()
        row = QHBoxLayout(bar)

        btn_brush = QPushButton("Pinceau")
        btn_eraser = QPushButton("Gomme")
        btn_picker = QPushButton("Pipette")
        btn_color = QPushButton("Couleur")
        btn_grid = QPushButton("Grille")
        btn_grid.setCheckable(True)

        btn_brush.clicked.connect(lambda: self.canvas.set_mode("brush"))
        btn_eraser.clicked.connect(lambda: self.canvas.set_mode("eraser"))
        btn_picker.clicked.connect(lambda: self.canvas.set_mode("picker"))
        btn_color.clicked.connect(self._choose_color)
        btn_grid.toggled.connect(lambda v: self.canvas.set_grid_visible(v))

        for b in [btn_brush, btn_eraser, btn_picker, btn_color, btn_grid]:
            row.addWidget(b)

        return bar

    def _choose_color(self):
        c = QColorDialog.getColor()
        if c.isValid():
            self.canvas.set_brush_color(c)