"""
AuroraTexture 1.0 – Galaxie Edition
Widgets custom : GlowButton, NeonSlider
"""

from PySide6.QtCore import Qt, Property, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QColor, QPainter, QPen, QPaintEvent
from PySide6.QtWidgets import QPushButton, QSlider, QSizePolicy


class GlowButton(QPushButton):
    """
    Bouton custom avec effet glow / néon.
    - Couleur d'accent animée au survol.
    - Halo léger autour du bouton.
    """

    def __init__(self, text: str = "", parent=None):
        # IMPORTANT : définir d'abord les attributs utilisés par la Property
        self._glow_factor = 0.0
        self._base_color = QColor(127, 90, 240)
        self._hover_color = QColor(157, 121, 249)
        self._current_color = QColor(self._base_color)

        super().__init__(text, parent)

        self._anim = QPropertyAnimation(self, b"glowFactor", self)
        self._anim.setDuration(200)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)

        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumHeight(32)
        self.setStyleSheet("""
            QPushButton {
                background-color: #151528;
                color: #e0e0ff;
                border-radius: 6px;
                border: 1px solid #2a2a4a;
                padding: 6px 10px;
                font-size: 13px;
                text-align: left;
            }
            QPushButton:pressed {
                background-color: #101020;
            }
        """)

    # --- propriété animée pour le glow ---
    def getGlowFactor(self) -> float:
        return self._glow_factor

    def setGlowFactor(self, value: float):
        self._glow_factor = max(0.0, min(1.0, float(value)))
        # interpolation de couleur
        r = self._base_color.red() + (self._hover_color.red() - self._base_color.red()) * self._glow_factor
        g = self._base_color.green() + (self._hover_color.green() - self._base_color.green()) * self._glow_factor
        b = self._base_color.blue() + (self._hover_color.blue() - self._base_color.blue()) * self._glow_factor
        self._current_color = QColor(int(r), int(g), int(b))
        self.update()

    glowFactor = Property(float, getGlowFactor, setGlowFactor)

    def enterEvent(self, event):
        self._anim.stop()
        self._anim.setStartValue(self._glow_factor)
        self._anim.setEndValue(1.0)
        self._anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._anim.stop()
        self._anim.setStartValue(self._glow_factor)
        self._anim.setEndValue(0.0)
        self._anim.start()
        super().leaveEvent(event)

    def paintEvent(self, event: QPaintEvent):
        # dessin normal
        super().paintEvent(event)

        # halo
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)

        if self._glow_factor > 0.0:
            alpha = int(60 * self._glow_factor)
            glow_color = QColor(self._current_color)
            glow_color.setAlpha(alpha)
            rect = self.rect().adjusted(1, 1, -1, -1)
            p.setPen(Qt.NoPen)
            p.setBrush(glow_color)
            p.drawRoundedRect(rect, 8, 8)

        p.end()


class NeonSlider(QSlider):
    """
    Slider horizontal avec style néon.
    """

    def __init__(self, parent=None):
        super().__init__(Qt.Horizontal, parent)
        self.setMinimumHeight(22)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setStyleSheet("""
            QSlider::groove:horizontal {
                border: 1px solid #2a2a4a;
                height: 6px;
                background: #101020;
                margin: 0px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #7f5af0;
                border: 1px solid #b0a0ff;
                width: 14px;
                height: 14px;
                margin: -5px 0;
                border-radius: 7px;
            }
            QSlider::handle:horizontal:hover {
                background: #9d79f9;
            }
            QSlider::sub-page:horizontal {
                background: #7f5af0;
                border-radius: 3px;
            }
            QSlider::add-page:horizontal {
                background: #050510;
                border-radius: 3px;
            }
        """)