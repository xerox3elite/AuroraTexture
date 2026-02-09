"""
AuroraTextures 0.1 alpha
Gestion des paramètres et préférences utilisateur
"""

import json
import os

SETTINGS_FILE = "settings.json"

DEFAULT_SETTINGS = {
    "theme": "dark",          # "dark" ou "light"
    "last_version": "1.8.9",  # dernière version Minecraft utilisée
    "window_size": [900, 600] # taille par défaut de la fenêtre
}

class SettingsManager:
    def __init__(self):
        self.settings = DEFAULT_SETTINGS.copy()
        self.load()

    def load(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.settings.update(data)
            except Exception as e:
                print("Erreur chargement settings:", e)

    def save(self):
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=4)
        except Exception as e:
            print("Erreur sauvegarde settings:", e)

    def get(self, key, default=None):
        return self.settings.get(key, default)

    def set(self, key, value):
        self.settings[key] = value
        self.save()

    def toggle_theme(self):
        self.settings["theme"] = "light" if self.settings["theme"] == "dark" else "dark"
        self.save()
        return self.settings["theme"]

    def set_version(self, version):
        self.settings["last_version"] = version
        self.save()

    def get_version(self):
        return self.settings.get("last_version", "1.8.9")