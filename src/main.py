"""
AuroraTexture 1.0 – Galaxie Edition
Point d'entrée de l'application
"""

import sys
from PySide6.QtWidgets import QApplication
from gui.app import AuroraApp


def main():
    app = QApplication(sys.argv)
    win = AuroraApp()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()