"""
AuroraTexture 1.0 – Galaxie Edition
Effets principaux (glow, contraste, nuance, couleur unie, dégradés simples, filtres)
"""

from PIL import Image, ImageEnhance, ImageFilter


# -------------------------------------------------------------------------
#  UTILITAIRES INTERNES
# -------------------------------------------------------------------------
def _ensure_rgba(img):
    if img is None:
        return None
    if img.mode != "RGBA":
        return img.convert("RGBA")
    return img


def _clamp(v, vmin=0.0, vmax=10.0):
    return max(vmin, min(vmax, v))


# -------------------------------------------------------------------------
#  GLOW / LUMINOSITÉ
# -------------------------------------------------------------------------
def apply_glow(img, intensity=1.0):
    """
    Glow simple basé sur la luminosité.
    intensity ~ 0.0–2.0 (1.0 = neutre)
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    try:
        intensity = _clamp(float(intensity), 0.0, 3.0)
        enhancer = ImageEnhance.Brightness(img)
        return enhancer.enhance(1.0 + (intensity - 1.0) * 0.5)
    except Exception as e:
        print("Erreur apply_glow:", e)
        return img


def apply_brightness(img, factor=1.0):
    """
    Ajuste la luminosité globale.
    factor ~ 0.0–2.0 (1.0 = neutre)
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    try:
        factor = _clamp(float(factor), 0.0, 3.0)
        enhancer = ImageEnhance.Brightness(img)
        return enhancer.enhance(factor)
    except Exception as e:
        print("Erreur apply_brightness:", e)
        return img


# -------------------------------------------------------------------------
#  CONTRASTE
# -------------------------------------------------------------------------
def apply_contrast(img, intensity=1.0):
    """
    Ajuste le contraste.
    intensity ~ 0.0–2.0 (1.0 = neutre)
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    try:
        intensity = _clamp(float(intensity), 0.0, 3.0)
        enhancer = ImageEnhance.Contrast(img)
        return enhancer.enhance(intensity)
    except Exception as e:
        print("Erreur apply_contrast:", e)
        return img


# -------------------------------------------------------------------------
#  NUANCE / SATURATION
# -------------------------------------------------------------------------
def apply_nuance(img, intensity=1.0):
    """
    Ajuste la saturation (nuance).
    intensity ~ 0.0–2.0 (1.0 = neutre)
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    try:
        intensity = _clamp(float(intensity), 0.0, 3.0)
        enhancer = ImageEnhance.Color(img)
        return enhancer.enhance(intensity)
    except Exception as e:
        print("Erreur apply_nuance:", e)
        return img


# -------------------------------------------------------------------------
#  NETTETÉ
# -------------------------------------------------------------------------
def apply_sharpen(img, factor=1.0):
    """
    Accentue les contours (sharpness).
    factor ~ 0.0–2.0 (1.0 = neutre)
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    try:
        factor = _clamp(float(factor), 0.0, 3.0)
        enhancer = ImageEnhance.Sharpness(img)
        return enhancer.enhance(factor)
    except Exception as e:
        print("Erreur apply_sharpen:", e)
        return img


# -------------------------------------------------------------------------
#  FLOU / SOFT
# -------------------------------------------------------------------------
def apply_soft_blur(img, radius=1.0):
    """
    Flou léger (GaussianBlur).
    radius ~ 0.0–5.0
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    try:
        radius = _clamp(float(radius), 0.0, 10.0)
        if radius <= 0.0:
            return img
        return img.filter(ImageFilter.GaussianBlur(radius))
    except Exception as e:
        print("Erreur apply_soft_blur:", e)
        return img


# -------------------------------------------------------------------------
#  COULEUR UNIE (OVERLAY)
# -------------------------------------------------------------------------
def apply_flat_color(img, rgb, intensity=0.5):
    """
    Applique une couleur unie en overlay.
    rgb = (r, g, b)
    intensity ~ 0.0–1.0
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    try:
        r, g, b = rgb
        intensity = max(0.0, min(1.0, float(intensity)))
        overlay = Image.new("RGBA", img.size, (r, g, b, int(255 * intensity)))
        return Image.alpha_composite(img, overlay)
    except Exception as e:
        print("Erreur apply_flat_color:", e)
        return img


# -------------------------------------------------------------------------
#  DÉGRADÉ SIMPLE (VERTICAL)
# -------------------------------------------------------------------------
def apply_simple_vertical_gradient(img, top_color, bottom_color, intensity=0.5):
    """
    Dégradé vertical simple (haut → bas).
    top_color / bottom_color = (r, g, b)
    intensity ~ 0.0–1.0
    """
    from core.gradients import gradient_vertical

    img = _ensure_rgba(img)
    if img is None:
        return None

    try:
        return gradient_vertical(img, top_color, bottom_color, intensity=intensity)
    except Exception as e:
        print("Erreur apply_simple_vertical_gradient:", e)
        return img


# -------------------------------------------------------------------------
#  DÉGRADÉ MULTICOLORE (BASIQUE)
# -------------------------------------------------------------------------
def apply_multicolor_gradient(img, colors, intensity=0.5):
    """
    Dégradé vertical multicolore basique.
    colors = [ (r,g,b), (r,g,b), ... ]
    intensity ~ 0.0–1.0
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    try:
        w, h = img.size
        gradient = Image.new("RGBA", (w, h))
        pixels = gradient.load()

        if len(colors) < 2:
            return img

        steps = len(colors) - 1

        for y in range(h):
            ratio = y / max(1, h - 1)
            segment = int(ratio * steps)
            segment = min(segment, steps - 1)
            local_ratio = (ratio * steps) - segment

            c1 = colors[segment]
            c2 = colors[segment + 1]

            r = int(c1[0] * (1 - local_ratio) + c2[0] * local_ratio)
            g = int(c1[1] * (1 - local_ratio) + c2[1] * local_ratio)
            b = int(c1[2] * (1 - local_ratio) + c2[2] * local_ratio)

            for x in range(w):
                pixels[x, y] = (r, g, b, int(255 * intensity))

        return Image.alpha_composite(img, gradient)
    except Exception as e:
        print("Erreur apply_multicolor_gradient:", e)
        return img


# -------------------------------------------------------------------------
#  HUE SHIFT (BASIQUE)
# -------------------------------------------------------------------------
def apply_hue_shift(img, shift_degrees=0.0):
    """
    Décale la teinte (hue) de l'image.
    shift_degrees ~ -180 à +180
    Implémentation simple en HSV.
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    try:
        shift = float(shift_degrees)
        shift = max(-360.0, min(360.0, shift))

        # Conversion en HSV via RGB → HSV manuel
        import colorsys

        w, h = img.size
        pixels = img.load()

        for y in range(h):
            for x in range(w):
                r, g, b, a = pixels[x, y]
                if a == 0:
                    continue
                rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
                h0, s0, v0 = colorsys.rgb_to_hsv(rf, gf, bf)
                h1 = (h0 + shift / 360.0) % 1.0
                r1, g1, b1 = colorsys.hsv_to_rgb(h1, s0, v0)
                pixels[x, y] = (int(r1 * 255), int(g1 * 255), int(b1 * 255), a)

        return img
    except Exception as e:
        print("Erreur apply_hue_shift:", e)
        return img


# -------------------------------------------------------------------------
#  EFFET "GLOW GALAXY" (COMBO)
# -------------------------------------------------------------------------
def apply_galaxy_glow(img, intensity=0.7):
    """
    Effet combo : léger glow + saturation + contraste.
    Donne un rendu plus "galaxy / néon".
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    try:
        intensity = max(0.0, min(1.0, float(intensity)))

        # Légère augmentation de la luminosité
        img = apply_brightness(img, 1.0 + 0.2 * intensity)

        # Saturation boost
        img = apply_nuance(img, 1.0 + 0.5 * intensity)

        # Contraste boost
        img = apply_contrast(img, 1.0 + 0.3 * intensity)

        # Flou léger + overlay pour un glow subtil
        blurred = apply_soft_blur(img, radius=1.5 * intensity + 0.5)
        if blurred is not None:
            overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            overlay = Image.blend(img, blurred, alpha=0.3 * intensity)
            img = overlay

        return img
    except Exception as e:
        print("Erreur apply_galaxy_glow:", e)
        return img


# -------------------------------------------------------------------------
#  PIPELINE SIMPLE (UTILISABLE SI BESOIN)
# -------------------------------------------------------------------------
def apply_basic_pipeline(img, glow=1.0, contrast=1.0, nuance=1.0):
    """
    Pipeline simple utilisé par l'UI :
    - glow (luminosité)
    - contraste
    - nuance (saturation)
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    try:
        if glow != 1.0:
            img = apply_glow(img, glow)
        if contrast != 1.0:
            img = apply_contrast(img, contrast)
        if nuance != 1.0:
            img = apply_nuance(img, nuance)
        return img
    except Exception as e:
        print("Erreur apply_basic_pipeline:", e)
        return img
        
# -------------------------------------------------------------------------
#  COLORIZE (RECOLORISATION)
# -------------------------------------------------------------------------
def apply_colorize(img, rgb, intensity=1.0):
    """
    Recolorise l'image avec une teinte donnée, en gardant la luminosité.
    """
    from colorsys import rgb_to_hsv, hsv_to_rgb
    img = _ensure_rgba(img)
    if img is None:
        return None

    r0, g0, b0 = rgb
    h_target, s_target, v_target = rgb_to_hsv(r0/255, g0/255, b0/255)

    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a == 0:
                continue
            h, s, v = rgb_to_hsv(r/255, g/255, b/255)
            r1, g1, b1 = hsv_to_rgb(h_target, s, v)
            pixels[x, y] = (
                int(r*(1-intensity) + r1*255*intensity),
                int(g*(1-intensity) + g1*255*intensity),
                int(b*(1-intensity) + b1*255*intensity),
                a
            )
    return img
