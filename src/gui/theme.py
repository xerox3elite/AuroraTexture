"""
AuroraTexture 1.0
Thème galaxie / néon (couleurs globales)
"""

# Couleurs principales
COLOR_BG = "#0d0d1a"            # fond sombre galaxie
COLOR_PANEL = "#1a1a2e"         # panneaux
COLOR_ACCENT = "#7f5af0"        # violet néon
COLOR_ACCENT_HOVER = "#9d79f9"  # violet clair
COLOR_ACCENT_ACTIVE = "#5a3dcf" # violet foncé

COLOR_TEXT = "#e0e0ff"          # texte clair

# Style global
GLOBAL_STYLE = f"""
QMainWindow {{
    background-color: {COLOR_BG};
    color: {COLOR_TEXT};
}}
QLabel {{
    color: {COLOR_TEXT};
    font-size: 14px;
}}
QStatusBar {{
    background-color: {COLOR_PANEL};
    color: {COLOR_TEXT};
}}
"""