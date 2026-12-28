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

def crest(size, color=CORAL, letter="D"):
    """The serif crest shield with a letter, drawn large then downsampled for clean edges."""
    S = 8; n = 64 * S
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def shield(top, side, low, c1, c2, tip, wdt):
        pts = [(32, top), (64 - side, top + (11 - 5)), (64 - side, 30)]
        # cubic curves down to the tip and back up
        def bez(p0, p1, p2, p3, k=40): return [tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*e for a, b, c, e in zip(p0, p1, p2, p3)) for t in np.linspace(0, 1, k)]
        r1 = bez((64 - side, 30), (64 - side, c1), (c2, low), (32, tip))
        r2 = bez((32, tip), (64 - c2, low), (side, c1), (side, 30))
        pts = [(32, top), (64 - side, top + 6 * (55 - (64 - side) + 23) / 23 if False else None)]
        outline = [(32, top), (64 - side, shield.y2)] + r1 + r2 + [(side, shield.y2), (32, top)]
        d.line([(px * S, py * S) for px, py in outline], fill=color + (255,), width=max(1, round(wdt * S)), joint="curve")
    shield.y2 = 11; shield(5, 9, 54, 45, 44.5, 59, 2.2)
    shield.y2 = 14.5; shield(9.5, 13, 50, 42.5, 42.5, 54.5, 0.8)
    f = ImageFont.truetype(SERIF, round(0.0142 * 2048 * S))
    bb = d.textbbox((0, 0), letter, font=f, anchor="ls")
    d.text((32 * S - (bb[0] + bb[2]) / 2, 42.2 * S), letter, font=f, fill=color + (255,), anchor="ls")
    return im.resize((size, size), Image.LANCZOS)

def icon(size):
    S = 4; n = size * S
    bg = flow(n, n, [(1.0, 0.0, 0.7, 0.7, (27, 44, 154), 0.9)], base=DEEP, seed=3, grain=0).convert("RGBA")
    mask = Image.new("L", (n, n), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, n - 1, n - 1], radius=round(n * 14 / 64), fill=255)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0)); out.paste(bg, (0, 0), mask)
    c = crest(round(n * 54 / 64)); out.alpha_composite(c, (round(n * 5 / 64), round(n * 5 / 64)))
    return out.resize((size, size), Image.LANCZOS)

def og():
    w, h = 1200, 630
    im = flow(w, h, HERO_BLOBS, seed=2, grain=7).convert("RGBA")
    shade = Image.new("RGBA", (w, h), (6, 13, 57, 0)); sd = ImageDraw.Draw(shade)
    for i in range(h): sd.line([(0, i), (w, i)], fill=(6, 13, 57, int(70 + 90 * i / h)))
    im = Image.alpha_composite(im, shade)
    im.alpha_composite(crest(150, color=SAND), (w // 2 - 75, 92))
    d = ImageDraw.Draw(im)
    d.text((w / 2, 330), "Delray List", font=ImageFont.truetype(SERIF, 98), fill=(255, 255, 255), anchor="mm")
    d.text((w / 2, 425), "The local guide to Delray Beach, Florida", font=ImageFont.truetype(SANS, 34), fill=SAND, anchor="mm")
    d.text((w / 2, 500), "RESTAURANTS   \u00b7   THINGS TO DO   \u00b7   LOCAL DIRECTORY", font=ImageFont.truetype(SANS, 20), fill=(251, 181, 166), anchor="mm")
    return im.convert("RGB")

if __name__ == "__main__":
    st = os.path.join(ROOT, "static")
    flow(2000, 1100, HERO_BLOBS, seed=2).save(os.path.join(st, "asset-hero.jpg"), quality=82, optimize=True)
    # Icons: rasterize src/static/favicon.svg with headless Chromium when Playwright is available (exact match), else draw with Pillow.
    sizes = {"favicon-32.png": 32, "apple-touch-icon.png": 180, "asset-icon-512.png": 512}
    try:
        from playwright.sync_api import sync_playwright
        svg = open(os.path.join(st, "favicon.svg"), encoding="utf8").read()
        with sync_playwright() as pw:
            br = pw.chromium.launch(); pg = br.new_page()
            for name, n in sizes.items():
                pg.set_viewport_size({"width": n, "height": n})
                pg.set_content(f'<body style="margin:0;background:transparent">{svg.replace("<svg ", f"<svg width={n} height={n} ", 1)}</body>')
                pg.screenshot(path=os.path.join(st, name), omit_background=True)
            br.close()
    except Exception as e:
        print("Playwright not available, drawing icons with Pillow:", e)
        for name, n in sizes.items(): icon(n).save(os.path.join(st, name))
    og().save(os.path.join(st, "asset-og.jpg"), quality=88, optimize=True)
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
