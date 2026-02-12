"""
AuroraTexture 1.0 – Galaxie Edition
Dégradés avancés (radial, diagonal, horizontal, vertical, multi-stop, galaxy)
"""

from PIL import Image


def _blend(c1, c2, t: float):
    t = max(0.0, min(1.0, t))
    r = int(c1[0] * (1 - t) + c2[0] * t)
    g = int(c1[1] * (1 - t) + c2[1] * t)
    b = int(c1[2] * (1 - t) + c2[2] * t)
    return r, g, b


def _ensure_rgba(img):
    if img is None:
        return None
    if img.mode != "RGBA":
        return img.convert("RGBA")
    return img


def _apply_overlay_with_alpha(img, overlay):
    """
    Fusionne overlay sur img en respectant l'alpha de l'image d'origine.
    """
    base = _ensure_rgba(img)
    if base is None:
        return None

    w, h = base.size
    base_pixels = base.load()
    over_pixels = overlay.load()

    for y in range(h):
        for x in range(w):
            br, bg, bb, ba = base_pixels[x, y]
            or_, og, ob, oa = over_pixels[x, y]
            if ba == 0:
                # pixel transparent → on ne met pas de dégradé visible
                over_pixels[x, y] = (or_, og, ob, 0)

    return Image.alpha_composite(base, overlay)


def gradient_vertical(img, color_top, color_bottom, intensity=0.5):
    img = _ensure_rgba(img)
    if img is None:
        return None

    w, h = img.size
    overlay = Image.new("RGBA", (w, h))
    pixels = overlay.load()

    intensity = max(0.0, min(1.0, float(intensity)))

    for y in range(h):
        t = y / max(1, h - 1)
        r, g, b = _blend(color_top, color_bottom, t)
        a = int(255 * intensity)
        for x in range(w):
            pixels[x, y] = (r, g, b, a)

    return _apply_overlay_with_alpha(img, overlay)


def gradient_horizontal(img, color_left, color_right, intensity=0.5):
    img = _ensure_rgba(img)
    if img is None:
        return None

    w, h = img.size
    overlay = Image.new("RGBA", (w, h))
    pixels = overlay.load()

    intensity = max(0.0, min(1.0, float(intensity)))

    for x in range(w):
        t = x / max(1, w - 1)
        r, g, b = _blend(color_left, color_right, t)
        a = int(255 * intensity)
        for y in range(h):
            pixels[x, y] = (r, g, b, a)

    return _apply_overlay_with_alpha(img, overlay)


def gradient_diagonal(img, color1, color2, intensity=0.5):
    img = _ensure_rgba(img)
    if img is None:
        return None

    w, h = img.size
    overlay = Image.new("RGBA", (w, h))
    pixels = overlay.load()

    intensity = max(0.0, min(1.0, float(intensity)))

    for y in range(h):
        for x in range(w):
            t = (x + y) / max(1, w + h - 2)
            r, g, b = _blend(color1, color2, t)
            a = int(255 * intensity)
            pixels[x, y] = (r, g, b, a)

    return _apply_overlay_with_alpha(img, overlay)


def gradient_radial(img, color_center, color_edge, intensity=0.5):
    img = _ensure_rgba(img)
    if img is None:
        return None

    w, h = img.size
    overlay = Image.new("RGBA", (w, h))
    pixels = overlay.load()

    intensity = max(0.0, min(1.0, float(intensity)))

    cx, cy = w / 2.0, h / 2.0
    max_dist = (cx**2 + cy**2) ** 0.5

    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            d = (dx * dx + dy * dy) ** 0.5
            t = min(1.0, d / max_dist)
            r, g, b = _blend(color_center, color_edge, t)
            a = int(255 * intensity)
            pixels[x, y] = (r, g, b, a)

    return _apply_overlay_with_alpha(img, overlay)


def gradient_multi_stop(img, stops, intensity=0.5):
    """
    stops = [(pos, (r,g,b)), ...] avec pos entre 0 et 1
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    if not stops or len(stops) < 2:
        return img

    stops = sorted(stops, key=lambda s: s[0])
    w, h = img.size
    overlay = Image.new("RGBA", (w, h))
    pixels = overlay.load()

    intensity = max(0.0, min(1.0, float(intensity)))

    for y in range(h):
        t = y / max(1, h - 1)

        # trouver les deux stops encadrants
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                local = (t - p0) / max(1e-6, (p1 - p0))
                r, g, b = _blend(c0, c1, local)
                a = int(255 * intensity)
                for x in range(w):
                    pixels[x, y] = (r, g, b, a)
                break

    return _apply_overlay_with_alpha(img, overlay)


def gradient_galaxy(img, intensity=0.5):
    """
    Dégradé stylisé galaxy violet/bleu, basé sur x,y.
    """
    img = _ensure_rgba(img)
    if img is None:
        return None

    w, h = img.size
    overlay = Image.new("RGBA", (w, h))
    pixels = overlay.load()

    intensity = max(0.0, min(1.0, float(intensity)))

    for y in range(h):
        for x in range(w):
            t = ((x * 3 + y * 5) % 255) / 255.0
            r = int(110 + 120 * t)
            g = int(60 + 80 * (1 - t))
            b = int(180 + 70 * t)
            a = int(255 * intensity)
            pixels[x, y] = (r, g, b, a)

    return _apply_overlay_with_alpha(img, overlay)