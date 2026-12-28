"""Regenerates DelrayList brand images in src/static and src/events from the site palette.
Usage: python3 tools/make-images.py   (needs Pillow, numpy and the DejaVu Serif font)"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
SAND, CORAL, ORCHID, COBALT, INDIGO, DEEP = (244,242,237), (247,111,82), (177,65,215), (51,67,230), (12,25,107), (10,19,82)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def flow(w, h, blobs, base=INDIGO, seed=1, grain=9.0):
    """Soft, flowing gradient: warped color fields over a base color, plus film grain."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = x / w, y / h
    # gentle domain warp so the color fields flow instead of sitting as circles
    uu = u + 0.10 * np.sin(v * 5.2 + seed) + 0.05 * np.sin(u * 7.1 + 1.3 * seed)
    vv = v + 0.10 * np.sin(u * 4.3 + 2 * seed) + 0.05 * np.cos(v * 6.4 + seed)
    img = np.empty((h, w, 3), np.float32); img[:] = base
    for (cx, cy, rx, ry, col, a) in blobs:
        d = ((uu - cx) / rx) ** 2 + ((vv - cy) / ry) ** 2
        m = (a * np.exp(-d * 1.6))[..., None]
        img = img * (1 - m) + np.array(col, np.float32) * m
    img += rng.normal(0, grain, (h, w, 1)).astype(np.float32)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")

HERO_BLOBS = [(0.08, 0.95, 0.55, 0.60, COBALT, 0.95), (0.95, 0.05, 0.50, 0.60, CORAL, 0.95), (0.60, 0.75, 0.38, 0.45, ORCHID, 0.85), (0.36, 0.18, 0.30, 0.34, COBALT, 0.55), (1.02, 0.80, 0.26, 0.40, SAND, 0.55)]

if __name__ == "__main__":
    st = os.path.join(ROOT, "static")
    flow(2000, 1100, HERO_BLOBS, seed=2).save(os.path.join(st, "asset-hero.jpg"), quality=82, optimize=True)
    # The logo, favicon, app icons and share image are built by tools/make-logo.py (pineapple sunrise mark).
    # Themed fallback images for events that arrive without their own photo: palette gradients, one look per theme.
    ev = os.path.join(ROOT, "events"); os.makedirs(ev, exist_ok=True)
    looks = {"festival": [(0.1, 0.9, 0.6, 0.6, CORAL, 0.95), (0.9, 0.1, 0.5, 0.6, ORCHID, 0.9), (0.6, 0.7, 0.3, 0.4, COBALT, 0.7)],
             "market": [(0.9, 0.9, 0.6, 0.6, CORAL, 0.9), (0.1, 0.1, 0.5, 0.5, SAND, 0.5), (0.4, 0.6, 0.4, 0.4, COBALT, 0.8)],
             "jazz": [(0.5, 1.0, 0.7, 0.5, ORCHID, 0.95), (0.0, 0.0, 0.5, 0.5, COBALT, 0.8)],
             "lights": [(0.2, 0.2, 0.4, 0.4, CORAL, 0.8), (0.8, 0.3, 0.3, 0.4, ORCHID, 0.9), (0.5, 0.9, 0.5, 0.4, COBALT, 0.9)],
             "tree": [(0.5, 0.1, 0.5, 0.5, COBALT, 0.95), (0.9, 0.9, 0.5, 0.5, CORAL, 0.7)],
             "menorah": [(0.5, 0.5, 0.5, 0.5, COBALT, 0.95), (1.0, 0.0, 0.4, 0.4, SAND, 0.45)],
             "ice": [(0.2, 0.8, 0.6, 0.6, COBALT, 0.95), (0.9, 0.2, 0.4, 0.5, SAND, 0.5), (0.6, 0.6, 0.3, 0.3, ORCHID, 0.6)]}
    for i, (name, blobs) in enumerate(looks.items()):
        flow(1200, 675, blobs, seed=10 + i, grain=8).save(os.path.join(ev, name + ".jpg"), quality=82, optimize=True)
    # Category tile for "Beaches and parks": a sand, coral and cobalt horizon instead of a stock photo.
    flow(800, 600, [(0.5, 1.15, 1.2, 0.42, SAND, 0.95), (0.5, 0.62, 1.2, 0.2, CORAL, 0.9), (0.5, 0.0, 1.2, 0.5, COBALT, 0.85)], seed=4, grain=8).save(os.path.join(ROOT, "types", "beach-gradient.jpg"), quality=82, optimize=True)
    print("images written")
