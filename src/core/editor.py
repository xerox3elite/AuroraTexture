"""
AuroraTextures 0.1 alpha
Moteur d'édition des textures : recolorisation, dégradés, resize, overlay
+ extensions pour particules et GUI
"""

from PIL import Image, ImageEnhance

# --- Resize ---
def resize_image(img, size):
    """Redimensionner une image en conservant les pixels nets"""
    return img.resize((size, size), Image.NEAREST)

# --- Couleur simple ---
def apply_flat_color(img, color, intensity=1.0):
    """
    Appliquer une couleur uniforme sur la texture
    color: (R,G,B)
    intensity: 0.0 -> aucun effet, 1.0 -> couleur pleine
    """
    img = img.copy()
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a == 0:
                continue
            nr = int(r * (1 - intensity) + color[0] * intensity)
            ng = int(g * (1 - intensity) + color[1] * intensity)
            nb = int(b * (1 - intensity) + color[2] * intensity)
            pixels[x, y] = (nr, ng, nb, a)
    img = ImageEnhance.Contrast(img).enhance(1.1)
    return img

# --- Dégradé multi-couleurs ---
def apply_multicolor_gradient(img, colors, intensity=1.0, orientation="vertical", overlay=True):
    """
    Appliquer un dégradé multi-couleurs
    colors: liste [(R,G,B), ...]
    intensity: 0.0 -> léger, 1.0 -> fort
    orientation: "vertical" ou "horizontal"
    overlay: True -> conserve détails originaux
    """
    img = img.copy()
    pixels = img.load()
    n = len(colors) - 1
    if n <= 0:
        return img

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a == 0:
                continue

            # Position dans le dégradé
            if orientation == "vertical":
                t = y / max(1, img.height - 1)
            else:
                t = x / max(1, img.width - 1)

            idx = int(t * n)
            if idx >= n:
                idx = n - 1
                local_t = 1.0
            else:
                local_t = (t * n) - idx

            c1 = colors[idx]
            c2 = colors[idx + 1]

            gr = int(c1[0] * (1 - local_t) + c2[0] * local_t)
            gg = int(c1[1] * (1 - local_t) + c2[1] * local_t)
            gb = int(c1[2] * (1 - local_t) + c2[2] * local_t)

            if overlay:
                nr = int(r * (1 - intensity) + gr * intensity)
                ng = int(g * (1 - intensity) + gg * intensity)
                nb = int(b * (1 - intensity) + gb * intensity)
            else:
                nr, ng, nb = gr, gg, gb

            pixels[x, y] = (nr, ng, nb, a)

    img = ImageEnhance.Contrast(img).enhance(1.1)
    img = ImageEnhance.Brightness(img).enhance(1.02)
    return img

# --- Overlay simple ---
def apply_overlay(img, overlay_color, alpha=0.5):
    """
    Appliquer une couleur par transparence (overlay)
    overlay_color: (R,G,B)
    alpha: 0.0 -> aucun effet, 1.0 -> couleur pleine
    """
    img = img.copy()
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a == 0:
                continue
            nr = int(r * (1 - alpha) + overlay_color[0] * alpha)
            ng = int(g * (1 - alpha) + overlay_color[1] * alpha)
            nb = int(b * (1 - alpha) + overlay_color[2] * alpha)
            pixels[x, y] = (nr, ng, nb, a)
    return img

# --- Particules ---
def recolor_particle(img, color):
    """
    Recoloriser une particule (souvent petite texture)
    """
    return apply_flat_color(img, color, intensity=0.9)

# --- GUI ---
def recolor_gui_element(img, colors):
    """
    Appliquer un dégradé sur un élément d'interface (barres, boutons)
    """
    return apply_multicolor_gradient(img, colors, intensity=0.7, orientation="horizontal", overlay=True)

# --- Icônes ---
def recolor_icon(img, overlay_color):
    """
    Appliquer un overlay léger sur une icône
    """
    return apply_overlay(img, overlay_color, alpha=0.3)