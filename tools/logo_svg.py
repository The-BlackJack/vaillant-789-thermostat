"""Hunde-Logo der Platine (pcb-tht/logo-hund.png) als SVG fuer OpenSCAD.

Schwarz = Praegung. Das Bild wird gerastert (Pixel = px mm), waagerechte Laeufe
gleicher Lage in Folgezeilen werden zu Rechtecken zusammengefasst.
Aufruf:  python tools/logo_svg.py [groesse_mm] [px_mm]
"""
import os
import sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "pcb-tht", "logo-hund.png")
DST = os.path.join(ROOT, "logo-hund.svg")

size = float(sys.argv[1]) if len(sys.argv) > 1 else 22.0
px = float(sys.argv[2]) if len(sys.argv) > 2 else 0.05

im = Image.open(SRC).convert("L")
n = int(round(size / px))
w, h = im.size
sc = n / max(w, h)
im = im.resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.LANCZOS)
W, H = im.size
pix = im.load()

rects, open_runs = [], {}
for y in range(H + 1):
    runs = set()
    if y < H:
        x = 0
        while x < W:
            if pix[x, y] < 128:
                s = x
                while x < W and pix[x, y] < 128:
                    x += 1
                runs.add((s, x))
            else:
                x += 1
    for r in list(open_runs):
        if r not in runs:
            rects.append((r[0], open_runs.pop(r), r[1], y))
    for r in runs:
        open_runs.setdefault(r, y)

# ein Pfad, Rechtecke ueberlappen nicht
d = "".join(f"M{x0} {y0}h{x1 - x0}v{y1 - y0}h{x0 - x1}z" for x0, y0, x1, y1 in rects)
with open(DST, "w", encoding="utf-8") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * px:.3f}mm" height="{H * px:.3f}mm" '
            f'viewBox="0 0 {W} {H}"><path d="{d}"/></svg>\n')
print(f"{DST}: {W * px:.2f} x {H * px:.2f} mm, {len(rects)} Rechtecke")
