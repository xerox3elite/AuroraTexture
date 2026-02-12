"""
AuroraTexture 1.0 – Galaxie Edition
Point d'entrée de l'application (version mise à jour)
"""

import sys
import traceback
from PySide6.QtWidgets import QApplication, QMessageBox

def main():
    # Crée l'application Qt
    app = QApplication(sys.argv)

    # Importer le logger après la création de l'environnement applicatif
    # (core.logger gère désormais les emplacements sûrs pour les logs)
    try:
        from core import logger as app_logger
    except Exception:
        app_logger = None

    # Importer l'application principale (après le logger pour que l'init puisse logger)
    from gui.app import AuroraApp

    # Instancier et afficher la fenêtre principale
    win = AuroraApp()
    win.show()

    # Lancer la boucle d'événements
    exit_code = app.exec()
    # Si un logger est disponible, logguer la fermeture normale
    if app_logger is not None:
        try:
            app_logger.logger.info("AuroraTexture stopped with exit code %s", exit_code)
        except Exception:
            pass
    sys.exit(exit_code)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        # Tenter de logger l'exception si possible
        try:
            from core import logger as app_logger
            app_logger.logger.exception("Unhandled exception in main: %s", exc)
        except Exception:
            # Si le logger n'est pas disponible, afficher la traceback sur la sortie standard
            traceback.print_exc()

        # Afficher une boîte de dialogue d'erreur utilisateur-friendly
        try:
            # Si Qt est déjà initialisé, réutiliser QApplication, sinon en créer une temporaire
            if not QApplication.instance():
                _app = QApplication(sys.argv)
            else:
                _app = QApplication.instance()

            tb = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Critical)
            msg.setWindowTitle("Erreur critique")
            msg.setText("Une erreur inattendue est survenue et l'application doit se fermer.")
            # Montrer une version courte du message et proposer d'afficher les détails
            msg.setInformativeText(str(exc))
            msg.setDetailedText(tb)
            msg.exec()
        except Exception:
            # Si l'affichage échoue (mode headless), on se contente d'imprimer
            print("Unhandled exception:", exc)
            print("Traceback:")
            traceback.print_exc()

        # Code de sortie non nul pour indiquer l'erreur
        sys.exit(1)