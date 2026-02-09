"""
AuroraTextures 0.1 alpha
Gestion des assets Minecraft par version (local + téléchargement)
"""

import os
import zipfile
import shutil
import requests

class AssetsManager:
    def __init__(self, minecraft_dir=None):
        # Par défaut, on pointe vers le dossier .minecraft de l'utilisateur
        if minecraft_dir is None:
            self.minecraft_dir = os.path.expanduser("~/.minecraft")
        else:
            self.minecraft_dir = minecraft_dir

        self.assets_dir = os.path.join("assets_cache")
        os.makedirs(self.assets_dir, exist_ok=True)

    def list_versions(self):
        """Lister les versions disponibles dans le dossier .minecraft/versions"""
        versions_path = os.path.join(self.minecraft_dir, "versions")
        if not os.path.exists(versions_path):
            return []
        return [v for v in os.listdir(versions_path)
                if os.path.isdir(os.path.join(versions_path, v))]

    def extract_assets(self, version):
        """
        Extraire les assets d'une version donnée.
        On ouvre le fichier .jar correspondant et on copie les textures.
        """
        version_dir = os.path.join(self.minecraft_dir, "versions", version)
        jar_path = os.path.join(version_dir, f"{version}.jar")

        if not os.path.exists(jar_path):
            raise FileNotFoundError(f"Impossible de trouver {jar_path}")

        target_dir = os.path.join(self.assets_dir, version)
        if os.path.exists(target_dir):
            shutil.rmtree(target_dir)
        os.makedirs(target_dir, exist_ok=True)

        with zipfile.ZipFile(jar_path, "r") as jar:
            for file in jar.namelist():
                if file.startswith("assets/minecraft/textures/") and file.endswith(".png"):
                    jar.extract(file, target_dir)

        return target_dir

    def get_assets_path(self, version):
        """Retourner le chemin des assets extraits pour une version"""
        target_dir = os.path.join(self.assets_dir, version, "assets", "minecraft", "textures")
        if not os.path.exists(target_dir):
            raise FileNotFoundError("Assets non extraits pour cette version")
        return target_dir

    def download_assets(self, version, url):
        """
        Télécharger un pack d'assets depuis une URL (zip).
        Exemple d'URL: https://exemple.com/minecraft-assets-1.16.5.zip
        """
        target_dir = os.path.join(self.assets_dir, version)
        if os.path.exists(target_dir):
            shutil.rmtree(target_dir)
        os.makedirs(target_dir, exist_ok=True)

        zip_path = os.path.join(target_dir, f"{version}.zip")

        print(f"Téléchargement des assets {version} depuis {url}...")
        r = requests.get(url, stream=True)
        if r.status_code != 200:
            raise Exception(f"Erreur téléchargement: {r.status_code}")
        with open(zip_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)

        # Extraction
        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(target_dir)

        os.remove(zip_path)
        return target_dir