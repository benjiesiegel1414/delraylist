"""Turns the licensed source photos in tools/photo-src into the soft, blurred backdrops in src/photos.
Each is cropped to 16:9, resized to 1600x900, blurred and saved as JPEG under 250 KB. Credits: src/data/photo-credits.json
Usage: python3 tools/make-photos.py"""
import os
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "photo-src"); OUT = os.path.join(HERE, "..", "src", "photos")
# output name: (source file, crop box as fractions of the source: left, top, right, bottom)
JOBS = {
    "area-downtown-delray": ("downtown-aerial.jpg", (0.0, 0.10, 1.0, 0.94)),
    "area-federal-highway": ("downtown-aerial.jpg", (0.42, 0.30, 1.0, 0.79)),
    "area-beachside": ("beach.jpg", (0.0, 0.16, 1.0, 0.91)),
    "area-atlantic-avenue": ("bridge.jpg", (0.0, 0.0, 0.74, 0.78)),
    "area-west-delray": ("wako.jpg", (0.2, 0.33, 1.0, 0.93)),
    "tile-west-delray": ("morikami-roji.jpg", (0.0, 0.10, 1.0, 0.85)),
    "area-congress-ave": ("trirail.jpg", (0.0, 0.03, 1.0, 0.97)),
    "cat-things-to-do": ("oss.jpg", (0.0, 0.13, 1.0, 0.88)),
}
BLUR = 5
def fit(im, box):
    w, h = im.size; l, t, r, b = box; im = im.crop((int(l * w), int(t * h), int(r * w), int(b * h)))
    w, h = im.size; want = 16 / 9
    if w / h > want: nw = int(h * want); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else: nh = int(w / want); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    return im.resize((1600, 900), Image.LANCZOS)
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, (src, box) in JOBS.items():
        im = fit(Image.open(os.path.join(SRC, src)).convert("RGB"), box).filter(ImageFilter.GaussianBlur(BLUR))
        im = ImageEnhance.Color(im).enhance(1.05)
        p = os.path.join(OUT, name + ".jpg"); q = 78
        while True:
            im.save(p, quality=q, optimize=True, progressive=True)
            if os.path.getsize(p) < 250_000 or q <= 50: break
            q -= 6
        print(name, os.path.getsize(p) // 1024, "KB q", q)
