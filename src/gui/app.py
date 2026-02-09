"""
AuroraTextures 0.2 beta
Interface principale PySide6 (UI moderne)
"""

import sys
from pathlib import Path
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QAction, QPixmap
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QFileDialog, QColorDialog, QMessageBox, QLabel,
    QSlider, QToolBar, QStatusBar
)
from core import editor
from PIL import Image, ImageQt


class AuroraMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AuroraTextures 0.2 beta - Qt Edition")
        self.resize(1200, 800)

        self.current_img = None
        self.current_path = None

        self._init_ui()
        self.apply_theme(dark=True)  # par défaut mode sombre

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)

        # Sidebar
        sidebar = QVBoxLayout()
        main_layout.addLayout(sidebar, 0)

        btn_open = QPushButton("Ouvrir une image")
        btn_open.clicked.connect(self.open_image)
        sidebar.addWidget(btn_open)

        btn_color = QPushButton("Appliquer couleur")
        btn_color.clicked.connect(self.apply_color)
        sidebar.addWidget(btn_color)

        btn_grad = QPushButton("Appliquer dégradé")
        btn_grad.clicked.connect(self.apply_gradient)
        sidebar.addWidget(btn_grad)

        btn_r128 = QPushButton("Resize 128x128")
        btn_r128.clicked.connect(lambda: self.apply_resize(128))
        sidebar.addWidget(btn_r128)

        btn_r256 = QPushButton("Resize 256x256")
        btn_r256.clicked.connect(lambda: self.apply_resize(256))
        sidebar.addWidget(btn_r256)

        btn_save = QPushButton("Sauvegarder")
        btn_save.clicked.connect(self.save_image)
        sidebar.addWidget(btn_save)

        sidebar.addStretch(1)

        # Preview
        preview_layout = QVBoxLayout()
        main_layout.addLayout(preview_layout, 1)

        self.preview_label = QLabel("Aucune image")
        self.preview_label.setAlignment(Qt.AlignCenter)
        preview_layout.addWidget(self.preview_label, 1)

        zoom_layout = QHBoxLayout()
        preview_layout.addLayout(zoom_layout)
        zoom_label = QLabel("Zoom")
        zoom_layout.addWidget(zoom_label)

        self.zoom_slider = QSlider(Qt.Horizontal)
        self.zoom_slider.setMinimum(10)
        self.zoom_slider.setMaximum(300)
        self.zoom_slider.setValue(100)
        self.zoom_slider.valueChanged.connect(self.update_preview)
        zoom_layout.addWidget(self.zoom_slider)

        # Toolbar
        toolbar = QToolBar("Main Toolbar")
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)

        act_open = QAction("Ouvrir", self)
        act_open.triggered.connect(self.open_image)
        toolbar.addAction(act_open)

        act_save = QAction("Sauvegarder", self)
        act_save.triggered.connect(self.save_image)
        toolbar.addAction(act_save)

        toolbar.addSeparator()

        act_dark = QAction("Mode sombre", self, checkable=True)
        act_dark.setChecked(True)
        act_dark.triggered.connect(self.toggle_theme)
        toolbar.addAction(act_dark)

        # Status bar
        status = QStatusBar()
        self.setStatusBar(status)
        self.statusBar().showMessage("Prêt")

    def apply_theme(self, dark=True):
        if dark:
            self.setStyleSheet("""
                QMainWindow { background-color: #121212; }
                QLabel { color: #FFFFFF; }
                QPushButton {
                    background-color: #3A3A3A;   /* gris foncé */
                    color: #FFFFFF;
                    border-radius: 6px;
                    padding: 8px 12px;
                }
                QPushButton:hover {
                    background-color: #5C6BC0;   /* bleu contrasté au survol */
                    color: #FFFFFF;
                }
                QPushButton:pressed {
                    background-color: #3949AB;   /* bleu plus foncé quand pressé */
                    color: #FFFFFF;
                }
                QToolBar { background-color: #1E1E1E; spacing: 6px; }
                QStatusBar { background-color: #1E1E1E; color: #FFFFFF; }
            """)
        else:
            self.setStyleSheet("""
                QMainWindow { background-color: #F5F5F5; }
                QLabel { color: #000000; }
                QPushButton {
                    background-color: #E0E0E0;   /* gris clair */
                    color: #000000;
                    border-radius: 6px;
                    padding: 8px 12px;
                }
                QPushButton:hover {
                    background-color: #90CAF9;   /* bleu clair au survol */
                    color: #000000;
                }
                QPushButton:pressed {
                    background-color: #42A5F5;   /* bleu plus foncé quand pressé */
                    color: #000000;
                }
                QToolBar { background-color: #E0E0E0; spacing: 6px; }
                QStatusBar { background-color: #E0E0E0; color: #000000; }
            """)

    def toggle_theme(self, checked):
        self.apply_theme(dark=checked)

    def open_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Ouvrir une image", "", "Images PNG (*.png)")
        if not path:
            return
        self.current_path = Path(path)
        self.current_img = Image.open(path).convert("RGBA")
        self.update_preview()
        self.statusBar().showMessage(f"Image chargée: {path}")

    def apply_color(self):
        if self.current_img is None:
            QMessageBox.warning(self, "Attention", "Ouvre une image d'abord")
            return
        color = QColorDialog.getColor()
        if not color.isValid():
            return
        rgb = (color.red(), color.green(), color.blue())
        self.current_img = editor.apply_flat_color(self.current_img, rgb, intensity=0.8)
        self.update_preview()
        self.statusBar().showMessage("Couleur appliquée")

    def apply_gradient(self):
        if self.current_img is None:
            QMessageBox.warning(self, "Attention", "Ouvre une image d'abord")
            return
        c1 = QColorDialog.getColor()
        if not c1.isValid():
            return
        c2 = QColorDialog.getColor()
        if not c2.isValid():
            return
        colors = [(c1.red(), c1.green(), c1.blue()), (c2.red(), c2.green(), c2.blue())]
        self.current_img = editor.apply_multicolor_gradient(self.current_img, colors, intensity=0.8, orientation="vertical")
        self.update_preview()
        self.statusBar().showMessage("Dégradé appliqué")

    def apply_resize(self, size):
        if self.current_img is None:
            return
        self.current_img = editor.resize_image(self.current_img, size)
        self.update_preview()
        self.statusBar().showMessage(f"Resize {size}x{size}")

    def save_image(self):
        if self.current_img is None:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Sauvegarder l'image", "", "PNG (*.png)")
        if not path:
            return
        self.current_img.save(path)
        self.statusBar().showMessage(f"Image sauvegardée: {path}")

    def update_preview(self):
        if self.current_img is None:
            self.preview_label.setText("Aucune image")
            self.preview_label.setPixmap(QPixmap())
            return
        zoom_factor = self.zoom_slider.value() / 100.0
        w, h = self.current_img.size
        w = int(w * zoom_factor)
        h = int(h * zoom_factor)
        img_resized = self.current_img.resize((w, h))
        qimage = ImageQt.ImageQt(img_resized)
        pix = QPixmap.fromImage(qimage)
        self.preview_label.setPixmap(pix)
        self.preview_label.setText("")


def main():
    app = QApplication(sys.argv)
    window = AuroraMainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()