"""
AuroraTexture 1.0
Export pack complet Minecraft (multi-résolution + ZIP + manifest)
"""

import os
import zipfile
from PIL import Image
from core.utils import ensure_folder, timestamp, safe_filename


def export_full_pack(img, folder, name="AuroraTexture"):
    """
    Exporte un pack complet avec plusieurs résolutions et un ZIP.
    """
    if img is None:
        return None

    sizes = [16, 32, 64, 128, 256]
    pack_folder = ensure_folder(os.path.join(folder, safe_filename(name)))
    os.makedirs(pack_folder, exist_ok=True)

    # Sauvegarde chaque résolution
    for s in sizes:
        resized = img.resize((s, s), Image.NEAREST)
        path = os.path.join(pack_folder, f"texture_{s}x{s}.png")
        resized.save(path)

    # Crée un manifest
    manifest_path = os.path.join(pack_folder, "manifest.txt")
    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write(f"AuroraTexture Pack\n")
        f.write(f"Nom: {name}\n")
        f.write(f"Date: {timestamp()}\n")
        f.write(f"Résolutions: {sizes}\n")

    # Crée un ZIP
    zip_path = os.path.join(folder, f"{safe_filename(name)}.zip")
    with zipfile.ZipFile(zip_path, "w") as zipf:
        for file in os.listdir(pack_folder):
            full_path = os.path.join(pack_folder, file)
            zipf.write(full_path, os.path.basename(full_path))

    return zip_path


def export_single(img, folder, size=64, name="texture"):
    """
    Exporte une seule texture redimensionnée.
    """
    if img is None:
        return None

    pack_folder = ensure_folder(folder)
    resized = img.resize((size, size), Image.NEAREST)
    path = os.path.join(pack_folder, f"{safe_filename(name)}_{size}x{size}.png")
    resized.save(path)
    return path


def export_preview(img, folder, name="preview"):
    """
    Exporte une image preview (PNG).
    """
    if img is None:
        return None

    pack_folder = ensure_folder(folder)
    path = os.path.join(pack_folder, f"{safe_filename(name)}.png")
    img.save(path)
    return path