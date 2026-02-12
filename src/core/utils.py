"""
AuroraTexture 1.0
Utilitaires divers
"""

import os
from datetime import datetime


def ensure_folder(path):
    """Crée un dossier s'il n'existe pas"""
    os.makedirs(path, exist_ok=True)
    return path


def timestamp():
    """Retourne un timestamp lisible"""
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


def safe_filename(name):
    """Nettoie un nom de fichier pour éviter les caractères interdits"""
    return "".join(c for c in name if c.isalnum() or c in ("_", "-", "."))