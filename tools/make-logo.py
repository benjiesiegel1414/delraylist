"""Builds the DelrayList pineapple-sunrise mark: src/assets/logo-symbol.svg, src/static/favicon.svg,
PNG icons and the social share image. Usage: python3 tools/make-logo.py   (needs Playwright + Pillow)"""
import os, math, io
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
SAND, CORAL, INDIGO, DEEP = "#F4F2ED", "#F76F52", "#0C196B", "#0A1352"

def leaf(angle, length, width, base=(32, 25.6)):
    """Pointed leaf blade radiating from the crown base, like a sun ray."""
    a = math.radians(angle); bx, by = base
    def pt(d, s):  # d along the blade, s sideways
        return (bx + d * math.sin(a) + s * math.cos(a), by - d * math.cos(a) + s * math.sin(a))
    tip = pt(length, 0); c1 = pt(length * .42, width); c2 = pt(length * .42, -width); b0 = pt(1.5, 0)
    f = lambda p: f"{p[0]:.2f} {p[1]:.2f}"
    return f"M{f(b0)}Q{f(c1)} {f(tip)}Q{f(c2)} {f(b0)}Z"

LEAVES = [(0, 20.5, 3.6), (-27, 19, 3.4), (27, 19, 3.4), (-54, 16.5, 3.2), (54, 16.5, 3.2), (-81, 13.5, 2.9), (81, 13.5, 2.9)]
CROWN = "".join(leaf(*l) for l in LEAVES)
BODY = "M32 22.6C40.4 22.6 45.4 29 45.4 36.6C45.4 44.6 40 50 32 50C24 50 18.6 44.6 18.6 36.6C18.6 29 23.6 22.6 32 22.6Z"
# diamond lattice knocked out of the body
HATCH = "".join(f"M{32 + c - 20} {36.8 - 20}L{32 + c + 20} {36.8 + 20}M{32 - c + 20} {36.8 - 20}L{32 - c - 20} {36.8 + 20}" for c in (-6.6, 6.6))
def wave(x0, x1, y0, amp, sign=-1, lam=16):
    """Smooth swell, symmetric about the center line x=32."""
    n = int((x1 - x0) * 2)
    return "M" + "L".join(f"{x0 + i / 2:.1f} {y0 + sign * amp * math.cos(2 * math.pi * (x0 + i / 2 - 32) / lam):.2f}" for i in range(n + 1))
WAVE1 = wave(8, 56, 51.2, 2.1)
WAVE2 = wave(16, 48, 58, 2.1, sign=1)
SHORE = WAVE1 + "L56 64L8 64Z"   # everything below the first wave is cut away from the body

def mark(crown="currentColor", body="currentColor", wave="currentColor", wave2=None, mid="lm"):
    return (f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="0" y="0" width="64" height="64"><rect width="64" height="64" fill="#fff"/>'
            f'<path d="{HATCH}" stroke="#000" stroke-width="2.3" fill="none"/>'
            f'<path d="{SHORE}" fill="#000" stroke="#000" stroke-width="6" stroke-linejoin="round"/></mask>'
            f'<path d="{CROWN}" fill="{crown}"/>'
            f'<path d="{BODY}" fill="{body}" mask="url(#{mid})"/>'
            f'<path d="{WAVE1}" fill="none" stroke="{wave}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{WAVE2}" fill="none" stroke="{wave2 or wave}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')

SYMBOL = f'<symbol id="logo" viewBox="0 0 64 64">{mark(crown="var(--logo-crown,currentColor)")}</symbol>\n'
FAVICON = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="{INDIGO}"/>'
           f'<g transform="translate(32 32.5) scale(.9) translate(-32 -32)">{mark(crown=CORAL, body=SAND, wave=SAND, wave2=CORAL, mid="fm")}</g></svg>\n')

def render(html, w, h, path, transparent=True, jpeg=False):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": w, "height": h})
        pg.set_content(f'<body style="margin:0;background:transparent">{html}</body>'); pg.wait_for_timeout(400 if "font" in html else 50)
        if jpeg: pg.screenshot(path=path, type="jpeg", quality=88)
        else: pg.screenshot(path=path, omit_background=transparent)
        br.close()

if __name__ == "__main__":
    st = os.path.join(ROOT, "static")
    open(os.path.join(ROOT, "assets", "logo-symbol.svg"), "w").write(SYMBOL)
    open(os.path.join(st, "favicon.svg"), "w").write(FAVICON)
    for name, n in {"favicon-32.png": 32, "apple-touch-icon.png": 180, "asset-icon-512.png": 512}.items():
        render(FAVICON.replace("<svg ", f'<svg width="{n}" height="{n}" ', 1), n, n, os.path.join(st, name))
    # Social share image: palette gradient (the existing hero image), the mark, and the wordmark.
    import base64
    hero = base64.b64encode(open(os.path.join(st, "asset-hero.jpg"), "rb").read()).decode()
    og = (f'<link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500&family=Public+Sans:wght@400;600&display=swap" rel="stylesheet">'
          f'<div style="width:1200px;height:630px;position:relative;overflow:hidden;background:{DEEP} url(data:image/jpeg;base64,{hero}) center/cover;font-family:\'Public Sans\',Arial,sans-serif;color:#fff">'
          f'<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,13,57,.5),rgba(6,13,57,.82))"></div>'
          f'<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">'
          f'<svg width="190" height="190" viewBox="0 0 64 64">{mark(crown=CORAL, body=SAND, wave=SAND, wave2=CORAL, mid="om")}</svg>'
          f'<div style="font-family:Newsreader,Georgia,serif;font-weight:500;font-size:104px;letter-spacing:-.02em;line-height:1;margin-top:10px">Delray List</div>'
          f'<div style="font-size:34px;color:{SAND};margin-top:22px">The local guide to Delray Beach, Florida</div>'
          f'<div style="font-size:20px;font-weight:600;letter-spacing:.14em;color:#FBB5A6;margin-top:30px">RESTAURANTS &nbsp;&middot;&nbsp; THINGS TO DO &nbsp;&middot;&nbsp; LOCAL DIRECTORY</div></div></div>')
    render(og, 1200, 630, os.path.join(st, "asset-og.jpg"), jpeg=True)
    print("logo written")
