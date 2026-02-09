"""
AuroraTextures 0.2 beta
Point d'entrée principal
"""

import sys
from gui.app import AuroraMainWindow
from PySide6.QtWidgets import QApplication

def main():
    app = QApplication(sys.argv)
    window = AuroraMainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()