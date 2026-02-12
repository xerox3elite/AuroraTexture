"""
AuroraTexture 1.0 – Galaxie Edition
Fenêtre principale / logique UI
"""

import os

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPixmap, QAction, QColor
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QFileDialog,
    QVBoxLayout,
    QHBoxLayout,
    QSlider,
    QStatusBar,
    QColorDialog,
    QMessageBox,
    QFrame,
    QSizePolicy,
    QScrollArea,
)

from PIL import Image, ImageQt

from gui.theme import GLOBAL_STYLE, COLOR_PANEL, COLOR_ACCENT, COLOR_TEXT
from gui.widgets import GlowButton, NeonSlider
from gui.canvas import PixelCanvas, PixelEditorWindow

from core import editor
from core import gradients
from core import outline
from core import exporter
from core.logger import log_error


class AuroraApp(QMainWindow):
    """
    Fenêtre principale AuroraTexture 1.0
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("AuroraTexture 1.0 – Galaxie Edition")
        self.setMinimumSize(1100, 700)

        # Image courante (PIL)
        self.current_img = None
        self.current_path = None

        # Mode pixel editor
        self.pixel_mode = False

        # Canvas pixel editor
        self.pixel_canvas = None

        # Widgets principaux
        self.preview_label = None
        self.zoom_slider = None
        self.glow_slider = None
        self.contrast_slider = None
        self.nuance_slider = None

        # Layouts
        self.sidebar = None
        self.main_container = None

        # Grille
        self.grid_visible = False

        # Initialisation
        self._init_ui()
        self._init_menu()
        self._connect_signals()

    # -------------------------------------------------------------------------
    #  INITIALISATION UI
    # -------------------------------------------------------------------------
    def _init_ui(self):
        self.setStyleSheet(GLOBAL_STYLE)

        central = QWidget()
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Sidebar gauche
        self.sidebar = self._build_sidebar()
        root_layout.addWidget(self.sidebar, 0)

        # Zone centrale
        self.main_container = self._build_main_area()
        root_layout.addWidget(self.main_container, 1)

        self.setCentralWidget(central)

        # Status bar
        status = QStatusBar()
        status.setStyleSheet(f"background-color: {COLOR_PANEL}; color: {COLOR_TEXT};")
        self.setStatusBar(status)
        self.statusBar().showMessage("Prêt")

    def _build_sidebar(self):
        frame = QFrame()
        frame.setStyleSheet(f"background-color: {COLOR_PANEL};")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        # Boutons principaux
        self.btn_open = GlowButton("Ouvrir une image")
        self.btn_save = GlowButton("Sauvegarder")
        self.btn_flat_color = GlowButton("Couleur unie")
        self.btn_simple_gradient = GlowButton("Dégradé simple")
        self.btn_pixel_mode = GlowButton("Mode Pixel Editor")
        self.btn_brush = GlowButton("Pinceau")
        self.btn_eraser = GlowButton("Gomme")
        self.btn_picker = GlowButton("Pipette")
        self.btn_brush_color = GlowButton("Couleur du pinceau")
        self.btn_outline = GlowButton("Outline")
        self.btn_adv_gradients = GlowButton("Dégradés avancés")
        self.btn_toggle_grid = GlowButton("Afficher / Cacher grille")
        self.btn_export_pack = GlowButton("Exporter Pack")

        for b in [
            self.btn_open,
            self.btn_save,
            self.btn_flat_color,
            self.btn_simple_gradient,
            self.btn_pixel_mode,
            self.btn_brush,
            self.btn_eraser,
            self.btn_picker,
            self.btn_brush_color,
            self.btn_outline,
            self.btn_adv_gradients,
            self.btn_toggle_grid,
            self.btn_export_pack,
        ]:
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            layout.addWidget(b)

        layout.addStretch(1)
        return frame

    def _build_main_area(self):
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        # Zone preview / canvas dans un scroll
        self.preview_label = QLabel("Aucune image chargée")
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet("background-color: #050510; border: 1px solid #222;")
        self.preview_label.setMinimumSize(400, 400)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(self.preview_label)

        layout.addWidget(scroll, 1)

        # Sliders
        sliders_frame = QFrame()
        sliders_layout = QVBoxLayout(sliders_frame)
        sliders_layout.setContentsMargins(0, 0, 0, 0)
        sliders_layout.setSpacing(6)

        # Zoom
        zoom_row = QHBoxLayout()
        lbl_zoom = QLabel("Zoom")
        lbl_zoom.setStyleSheet(f"color: {COLOR_TEXT};")
        self.zoom_slider = NeonSlider()
        self.zoom_slider.setMinimum(10)
        self.zoom_slider.setMaximum(400)
        self.zoom_slider.setValue(100)
        zoom_row.addWidget(lbl_zoom)
        zoom_row.addWidget(self.zoom_slider)
        sliders_layout.addLayout(zoom_row)

        # Glow
        glow_row = QHBoxLayout()
        lbl_glow = QLabel("Glow")
        lbl_glow.setStyleSheet(f"color: {COLOR_TEXT};")
        self.glow_slider = NeonSlider()
        self.glow_slider.setMinimum(0)
        self.glow_slider.setMaximum(200)
        self.glow_slider.setValue(100)
        glow_row.addWidget(lbl_glow)
        glow_row.addWidget(self.glow_slider)
        sliders_layout.addLayout(glow_row)

        # Contraste
        contrast_row = QHBoxLayout()
        lbl_contrast = QLabel("Contraste")
        lbl_contrast.setStyleSheet(f"color: {COLOR_TEXT};")
        self.contrast_slider = NeonSlider()
        self.contrast_slider.setMinimum(50)
        self.contrast_slider.setMaximum(200)
        self.contrast_slider.setValue(100)
        contrast_row.addWidget(lbl_contrast)
        contrast_row.addWidget(self.contrast_slider)
        sliders_layout.addLayout(contrast_row)

        # Nuance
        nuance_row = QHBoxLayout()
        lbl_nuance = QLabel("Nuance")
        lbl_nuance.setStyleSheet(f"color: {COLOR_TEXT};")
        self.nuance_slider = NeonSlider()
        self.nuance_slider.setMinimum(50)
        self.nuance_slider.setMaximum(200)
        self.nuance_slider.setValue(100)
        nuance_row.addWidget(lbl_nuance)
        nuance_row.addWidget(self.nuance_slider)
        sliders_layout.addLayout(nuance_row)

        layout.addWidget(sliders_frame, 0)

        return container

    def _init_menu(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu("Fichier")

        act_open = QAction("Ouvrir...", self)
        act_open.triggered.connect(self.open_image)
        file_menu.addAction(act_open)

        act_save = QAction("Sauvegarder", self)
        act_save.triggered.connect(self.save_image)
        file_menu.addAction(act_save)

        act_quit = QAction("Quitter", self)
        act_quit.triggered.connect(self.close)
        file_menu.addAction(act_quit)

    def _connect_signals(self):
        self.btn_open.clicked.connect(self.open_image)
        self.btn_save.clicked.connect(self.save_image)
        self.btn_flat_color.clicked.connect(self.apply_flat_color)
        self.btn_simple_gradient.clicked.connect(self.apply_simple_gradient)
        self.btn_pixel_mode.clicked.connect(self.toggle_pixel_mode)
        self.btn_brush.clicked.connect(self.set_brush_mode)
        self.btn_eraser.clicked.connect(self.set_eraser_mode)
        self.btn_picker.clicked.connect(self.set_picker_mode)
        self.btn_brush_color.clicked.connect(self.choose_brush_color)
        self.btn_outline.clicked.connect(self.apply_outline_dialog)
        self.btn_adv_gradients.clicked.connect(self.apply_advanced_gradient_dialog)
        self.btn_toggle_grid.clicked.connect(self.toggle_grid)
        self.btn_export_pack.clicked.connect(self.export_pack)

        self.zoom_slider.valueChanged.connect(self.update_preview)
        self.glow_slider.valueChanged.connect(self.update_preview)
        self.contrast_slider.valueChanged.connect(self.update_preview)
        self.nuance_slider.valueChanged.connect(self.update_preview)

    # -------------------------------------------------------------------------
    #  GESTION IMAGE
    # -------------------------------------------------------------------------
    def open_image(self):
        try:
            path, _ = QFileDialog.getOpenFileName(
                self,
                "Choisir une texture",
                "",
                "Images (*.png *.jpg *.jpeg *.bmp *.tga)"
            )
            if not path:
                return

            from PIL import Image
            img = Image.open(path).convert("RGBA")

            self.current_img = img
            self.update_preview()
        except Exception as e:
            log_error(e)
            self._error_box("Erreur lors de l'ouverture de l'image.")

    def save_image(self):
        if self.current_img is None:
            self._info_box("Aucune image à sauvegarder.")
            return
        try:
            path, _ = QFileDialog.getSaveFileName(
                self,
                "Sauvegarder l'image",
                self.current_path if self.current_path else "",
                "PNG (*.png);;JPEG (*.jpg *.jpeg)"
            )
            if not path:
                return

            self.current_img.save(path)
            self.statusBar().showMessage(f"Image sauvegardée: {path}")
        except Exception as e:
            log_error(e)
            self._error_box("Erreur lors de la sauvegarde de l'image.")

    # -------------------------------------------------------------------------
    #  PREVIEW
    # -------------------------------------------------------------------------
    def update_preview(self):
        """
        Met à jour l'affichage de l'image dans le label preview.
        Applique zoom + sliders (glow, contraste, nuance).
        """
        if self.current_img is None:
            self.preview_label.setText("Aucune image chargée")
            return

        try:
            img = self.current_img.copy()

            # Appliquer effets de base
            glow_factor = self.glow_slider.value() / 100.0
            contrast_factor = self.contrast_slider.value() / 100.0
            nuance_factor = self.nuance_slider.value() / 100.0

            if glow_factor != 1.0:
                img = editor.apply_glow(img, intensity=glow_factor)
            if contrast_factor != 1.0:
                img = editor.apply_contrast(img, intensity=contrast_factor)
            if nuance_factor != 1.0:
                img = editor.apply_nuance(img, intensity=nuance_factor)

            # Zoom
            zoom_factor = self.zoom_slider.value() / 100.0
            w, h = img.size
            new_w = max(1, int(w * zoom_factor))
            new_h = max(1, int(h * zoom_factor))
            img = img.resize((new_w, new_h), Image.NEAREST)
            
            if self.pixel_mode and self.pixel_canvas is not None:
                zoom_factor = self.zoom_slider.value() / 100.0
                self.pixel_canvas.set_zoom(zoom_factor)
                return
            
            

            # Limite taille affichée
            max_w, max_h = 1280, 1024
            if img.width > max_w or img.height > max_h:
                img.thumbnail((max_w, max_h), Image.NEAREST)

            qimg = ImageQt.ImageQt(img)
            pix = QPixmap.fromImage(qimg)
            self.preview_label.setPixmap(pix)
            self.preview_label.setAlignment(Qt.AlignCenter)
        except Exception as e:
            log_error(e)
            self._error_box("Erreur lors de la mise à jour de l'aperçu.")
            
            

    # -------------------------------------------------------------------------
    #  COULEUR UNIE / DÉGRADÉS
    # -------------------------------------------------------------------------
    def apply_flat_color(self):
        if self.current_img is None:
            self._info_box("Charge une image avant d'appliquer une couleur.")
            return
        try:
            color = QColorDialog.getColor(QColor(127, 90, 240), self, "Choisir une couleur")
            if not color.isValid():
                return
            rgb = (color.red(), color.green(), color.blue())
            self.current_img = editor.apply_colorize(self.current_img, rgb, intensity=0.8)
            self.update_preview()
        except Exception as e:
            log_error(e)
            self._error_box("Erreur lors de l'application de la couleur unie.")

    def apply_simple_gradient(self):
        if self.current_img is None:
            self._info_box("Charge une image avant d'appliquer un dégradé.")
            return
        try:
            c1 = QColorDialog.getColor(QColor(127, 90, 240), self, "Couleur du haut")
            if not c1.isValid():
                return
            c2 = QColorDialog.getColor(QColor(80, 180, 255), self, "Couleur du bas")
            if not c2.isValid():
                return
            top = (c1.red(), c1.green(), c1.blue())
            bottom = (c2.red(), c2.green(), c2.blue())
            self.current_img = gradients.gradient_vertical(self.current_img, top, bottom, intensity=0.7)
            self.update_preview()
        except Exception as e:
            log_error(e)
            self._error_box("Erreur lors de l'application du dégradé simple.")

    def apply_advanced_gradient_dialog(self):
        if self.current_img is None:
            self._info_box("Charge une image avant d'appliquer un dégradé avancé.")
            return

        from PySide6.QtWidgets import QInputDialog, QColorDialog

        n, ok = QInputDialog.getInt(
            self,
            "Nombre de couleurs",
            "Combien de couleurs veux-tu utiliser ?",
            3, 2, 6, 1
        )
        if not ok:
            return

        stops = []
        for i in range(n):
            c = QColorDialog.getColor(QColor(127, 90, 240), self, f"Couleur {i+1}")
            if not c.isValid():
                return
            pos, ok = QInputDialog.getDouble(
                self,
                f"Position couleur {i+1}",
                "Position (0.0–1.0)",
                i/(n-1), 0.0, 1.0, 2
            )
            if not ok:
                return
            stops.append((pos, (c.red(), c.green(), c.blue())))

        self.current_img = gradients.gradient_multi_stop(self.current_img, stops, intensity=0.7)
        self.update_preview()

    # -------------------------------------------------------------------------
    #  OUTLINE
    # -------------------------------------------------------------------------
    def apply_outline_dialog(self):
        if self.current_img is None:
            self._info_box("Charge une image avant d'ajouter un outline.")
            return
        try:
            color = QColorDialog.getColor(QColor(255, 255, 255), self, "Couleur de l'outline")
            if not color.isValid():
                return
            from PySide6.QtWidgets import QInputDialog
            thickness, ok = QInputDialog.getInt(
                self,
                "Épaisseur de l'outline",
                "Pixels:",
                2, 1, 16, 1
            )
            if not ok:
                return
            rgb = (color.red(), color.green(), color.blue())
            self.current_img = outline.outline_full(self.current_img, color=rgb, thickness=thickness)
            self.update_preview()
        except Exception as e:
            log_error(e)
            self._error_box("Erreur lors de l'application de l'outline.")

    # -------------------------------------------------------------------------
    #  PIXEL EDITOR
    # -------------------------------------------------------------------------
    def toggle_pixel_mode(self):
        if self.current_img is None:
            self._info_box("Charge une image avant de passer en mode Pixel Editor.")
            return

        if not self.pixel_mode:
            self._create_pixel_canvas()
            self.pixel_mode = True
            self.btn_pixel_mode.setText("Quitter Pixel Editor")
            self.statusBar().showMessage("Mode Pixel Editor activé")
        else:
            self._destroy_pixel_canvas()
            self.pixel_mode = False
            self.btn_pixel_mode.setText("Mode Pixel Editor")
            self.statusBar().showMessage("Mode Pixel Editor désactivé")
            self.update_preview()

    def _create_pixel_canvas(self):
        if self.pixel_canvas is not None:
            return
        try:
            self.pixel_editor_window = PixelEditorWindow(self.current_img)
            self.pixel_canvas = self.pixel_editor_window.canvas

            layout = self.main_container.layout()
            layout.replaceWidget(self.preview_label, self.pixel_editor_window)
            self.preview_label.hide()
            self.pixel_editor_window.show()
        except Exception as e:
            log_error(e)
            self._error_box(f"Erreur lors de la création du Pixel Editor: {e}")

    def _destroy_pixel_canvas(self):
        if self.pixel_editor_window is None:
            return
        try:
            layout = self.main_container.layout()
            layout.replaceWidget(self.pixel_editor_window, self.preview_label)
            self.pixel_editor_window.hide()
            self.preview_label.show()
            self.pixel_editor_window.deleteLater()
            self.pixel_editor_window = None
            self.pixel_canvas = None
        except Exception as e:
            log_error(e)
            self._error_box(f"Erreur lors de la destruction du Pixel Editor: {e}")

    def _on_pixel_changed(self, img):
        """
        Callback appelé par le PixelCanvas quand l'image est modifiée.
        """
        try:
            self.current_img = img
            self.update_preview()
        except Exception as e:
            log_error(e)

    def set_brush_mode(self):
        if not self.pixel_mode or self.pixel_canvas is None:
            self._info_box("Active d'abord le mode Pixel Editor.")
            return
        if self.pixel_canvas.brush_color is None:
            self.choose_brush_color()
        self.pixel_canvas.set_mode("brush")
        self.statusBar().showMessage("Mode pinceau")

    def set_eraser_mode(self):
        if not self.pixel_mode or self.pixel_canvas is None:
            self._info_box("Active d'abord le mode Pixel Editor.")
            return
        self.pixel_canvas.set_mode("eraser")
        self.statusBar().showMessage("Mode gomme")

    def set_picker_mode(self):
        if not self.pixel_mode or self.pixel_canvas is None:
            self._info_box("Active d'abord le mode Pixel Editor.")
            return
        self.pixel_canvas.set_mode("picker")
        self.statusBar().showMessage("Mode pipette")

    def choose_brush_color(self):
        if not self.pixel_mode or self.pixel_canvas is None:
            self._info_box("Active d'abord le mode Pixel Editor.")
            return
        color = QColorDialog.getColor(QColor(255, 255, 255), self, "Couleur du pinceau")
        if not color.isValid():
            return
        self.pixel_canvas.set_brush_color(color)
        self.statusBar().showMessage(
            f"Pinceau: {color.red()}, {color.green()}, {color.blue()}"
        )

    def toggle_grid(self):
        self.grid_visible = not self.grid_visible
        if self.pixel_canvas is not None:
            self.pixel_canvas.set_grid_visible(self.grid_visible)
        self.statusBar().showMessage("Grille: " + ("visible" if self.grid_visible else "cachée"))

    # -------------------------------------------------------------------------
    #  EXPORT
    # -------------------------------------------------------------------------
    def export_pack(self):
        if self.current_img is None:
            self._info_box("Charge une image avant d'exporter un pack.")
            return
        try:
            from PySide6.QtWidgets import QInputDialog

            sizes = ["16", "32", "64", "128", "256", "512", "1024"]
            choice, ok = QInputDialog.getItem(
                self,
                "Résolution principale",
                "Choisir la résolution de base :",
                sizes,
                2,
                False
            )
            if not ok:
                return
            base_size = int(choice)

            folder = QFileDialog.getExistingDirectory(self, "Choisir un dossier d'export")
            if not folder:
                return

            zip_path = exporter.export_full_pack(self.current_img, folder, name=f"AuroraTexture_{base_size}px")
            self.statusBar().showMessage(f"Pack exporté: {zip_path}")
            self._info_box(f"Pack exporté:\n{zip_path}")
        except Exception as e:
            log_error(e)
            self._error_box("Erreur lors de l'export du pack.")

    # -------------------------------------------------------------------------
    #  UTILITAIRES UI
    # -------------------------------------------------------------------------
    def _info_box(self, msg):
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Information)
        box.setWindowTitle("AuroraTexture - Info")
        box.setText(msg)
        box.setStyleSheet("""
            QMessageBox {
                background-color: #151528;
                color: #e0e0ff;
                font-size: 14px;
            }
            QPushButton {
                background-color: #7f5af0;
                color: white;
                border-radius: 6px;
                padding: 6px 12px;
            }
            QPushButton:hover {
                background-color: #9d79f9;
            }
        """)
        box.exec()

    def _error_box(self, msg):
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Critical)
        box.setWindowTitle("AuroraTexture - Erreur")
        box.setText(msg)
        box.setStyleSheet("""
            QMessageBox {
                background-color: #2a0a0a;
                color: #ffcccc;
                font-size: 14px;
            }
            QPushButton {
                background-color: #ff4444;
                color: white;
                border-radius: 6px;
                padding: 6px 12px;
            }
            QPushButton:hover {
                background-color: #ff6666;
            }
        """)
        box.exec()


# -------------------------------------------------------------------------
#  LANCEMENT DIRECT (optionnel)
# -------------------------------------------------------------------------
if __name__ == "__main__":
    import sys

    app = QApplication(sys.argv)
    win = AuroraApp()
    win.show()
    sys.exit(app.exec())