"""
AuroraTexture 1.0
Outline (contour externe / interne, glow, stroke)
"""

from PIL import Image, ImageFilter, ImageOps


def outline_full(img, color=(255, 255, 255), thickness=2):
    """
    Crée un contour externe autour de l'image.
    """
    if img is None:
        return None

    base = img.convert("RGBA")
    mask = base.split()[3]  # canal alpha

    # Dilate le masque pour créer le contour
    outline = mask.filter(ImageFilter.MaxFilter(thickness * 2 + 1))

    # Crée une image colorée pour le contour
    outline_img = Image.new("RGBA", base.size, color + (0,))
    outline_pixels = outline_img.load()
    mask_pixels = outline.load()

    for y in range(base.size[1]):
        for x in range(base.size[0]):
            if mask_pixels[x, y] > 0:
                outline_pixels[x, y] = color + (255,)

    return Image.alpha_composite(outline_img, base)


def outline_inner(img, color=(255, 255, 255), thickness=2):
    """
    Crée un contour interne (bordure à l'intérieur).
    """
    if img is None:
        return None

    base = img.convert("RGBA")
    mask = base.split()[3]

    # Erode le masque pour créer un contour interne
    inner = mask.filter(ImageFilter.MinFilter(thickness * 2 + 1))

    outline_img = Image.new("RGBA", base.size, color + (0,))
    outline_pixels = outline_img.load()
    mask_pixels = inner.load()

    for y in range(base.size[1]):
        for x in range(base.size[0]):
            if mask_pixels[x, y] > 0:
                outline_pixels[x, y] = color + (255,)

    return Image.alpha_composite(base, outline_img)


def outline_glow(img, color=(0, 255, 255), radius=10, intensity=0.5):
    """
    Ajoute un glow externe autour de l'image.
    """
    if img is None:
        return None

    base = img.convert("RGBA")
    mask = base.split()[3]

    glow = mask.filter(ImageFilter.GaussianBlur(radius))
    glow_img = Image.new("RGBA", base.size, color + (0,))
    glow_pixels = glow_img.load()
    mask_pixels = glow.load()

    for y in range(base.size[1]):
        for x in range(base.size[0]):
            alpha = int(mask_pixels[x, y] * intensity)
            glow_pixels[x, y] = color + (alpha,)

    return Image.alpha_composite(glow_img, base)


def outline_stroke(img, color=(255, 0, 0), thickness=3):
    """
    Stroke complet (contour uniforme autour de l'image).
    """
    if img is None:
        return None

    base = img.convert("RGBA")
    mask = base.split()[3]

    stroke = mask.filter(ImageFilter.MaxFilter(thickness * 2 + 1))
    stroke_img = Image.new("RGBA", base.size, color + (0,))
    stroke_pixels = stroke_img.load()
    mask_pixels = stroke.load()

    for y in range(base.size[1]):
        for x in range(base.size[0]):
            if mask_pixels[x, y] > 0:
                stroke_pixels[x, y] = color + (255,)

    return Image.alpha_composite(stroke_img, base)