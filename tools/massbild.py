"""Erzeugt gehaeuse-massbild.png aus den Parametern in vaillant-789-gehaeuse.scad.

Aufruf:  python tools/massbild.py
"""
import os
import re
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "vaillant-789-gehaeuse.scad"), encoding="utf-8").read()


def p(name):
    m = re.search(r"^" + name + r"\s*=\s*([^;]+);", src, re.M)
    v = m.group(1).strip()
    if v.startswith("["):
        return [float(x) for x in re.findall(r"-?[\d.]+", v)]
    return float(v)


W, H, D = p("W"), p("H"), p("D")
wall, tol, rc = p("wall"), p("tol"), p("r_corner")
disp_c, win, win_off = p("disp_c"), p("win"), p("win_off")
enc_c = p("enc_c")
logo_c, logo_size = p("logo_c"), p("logo_size")
ch_x, ch_y = p("ch_x"), p("ch_y")
s_ur, s_ll, slot_len, screw_d = p("screw_ur"), p("screw_ll"), p("slot_len"), p("screw_d")
cable_c, cable_w, cable_h = p("cable_c"), p("cable_w"), p("cable_h")
pcb_o = p("pcb_origin")
hook_x, hook_w = p("hook_x"), p("hook_w")
lock_x, lock_block = p("lock_x"), p("lock_block")
pcb_holes = [[1.98, 2.14], [68.02, 2.14], [1.98, 47.86], [68.02, 47.86]]

S = 5.0                      # Pixel je mm
M = 70                       # Rand
GAP = 120
IW = int(2 * W * S + 2 * M + GAP)
IH = int(H * S + 2 * M + 60)
img = Image.new("RGB", (IW, IH), "white")
d = ImageDraw.Draw(img)


def font(sz):
    for f in ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


F, FS, FT = font(17), font(14), font(22)


def T(ox, x, y):
    return (ox + x * S, M + 40 + (H - y) * S)


def rect(ox, x0, y0, x1, y1, **kw):
    a, b = T(ox, x0, y1), T(ox, x1, y0)
    d.rectangle([a, b], **kw)


def rrect(ox, x0, y0, x1, y1, r, **kw):
    a, b = T(ox, x0, y1), T(ox, x1, y0)
    d.rounded_rectangle([a, b], radius=r * S, **kw)


def text(ox, x, y, t, f=F, fill="black"):
    d.text(T(ox, x, y), t, font=f, fill=fill, anchor="mm")


# ---------------- Vorderansicht ----------------
ox = M
d.text((ox + W * S / 2, M), f"Vorderansicht Front ({W:.0f} × {H:.0f} × {D:.0f} mm)", font=FT, fill="black", anchor="mm")
rrect(ox, 0, 0, W, H, rc, fill="#f3f3f3", outline="black", width=3)
wx, wy = disp_c[0] + win_off[0], disp_c[1] + win_off[1]
rect(ox, wx - win[0] / 2, wy - win[1] / 2, wx + win[0] / 2, wy + win[1] / 2, fill="white", outline="black", width=2)
text(ox, wx, wy + 3, f"Sichtfenster {win[0]:.0f} × {win[1]:.0f}")
text(ox, wx, wy - 4, f"Mitte ({wx:.0f} | {wy:.0f})", FS)
r = 10
a, b = T(ox, enc_c[0] - r, enc_c[1] + r), T(ox, enc_c[0] + r, enc_c[1] - r)
d.ellipse([a, b], fill="#dddddd", outline="black", width=2)
text(ox, enc_c[0], enc_c[1] + 2, "Knopf", FS)
text(ox, enc_c[0], enc_c[1] - 3, f"({enc_c[0]:.0f} | {enc_c[1]:.0f})", FS)
# Hunde-Logo (Praegung) im Originalmassstab
lg = Image.open(os.path.join(ROOT, "pcb-tht", "logo-hund.png")).convert("L")
lw, lh = int(logo_size[0] * S), int(logo_size[1] * S)
lg = lg.resize((lw, lh), Image.LANCZOS)
ink = Image.new("RGB", (lw, lh), "#555555")
mask = lg.point(lambda v: 255 if v < 128 else 0)
img.paste(ink, (int(T(ox, logo_c[0] - logo_size[0] / 2, 0)[0]), int(T(ox, 0, logo_c[1] + logo_size[1] / 2)[1])), mask)
text(ox, logo_c[0], logo_c[1] - logo_size[1] / 2 - 3, "Prägung 0,6 tief", FS, "#555555")
for x in range(int(ch_x[0] + 5), int(ch_x[1] - 4), 4):
    rect(ox, x - 1, wall + 4, x + 1, ch_y - 5, fill="black")
text(ox, (ch_x[0] + ch_x[1]) / 2, ch_y + 3, "Lüftung Sensorkammer", FS)
y0 = T(ox, 0, 0)[1] + 25
d.line([T(ox, 0, 0)[0], y0, T(ox, W, 0)[0], y0], fill="black", width=2)
d.text(((T(ox, 0, 0)[0] + T(ox, W, 0)[0]) / 2, y0 + 16), f"{W:.0f}", font=F, fill="black", anchor="mm")
x0 = T(ox, 0, 0)[0] - 25
d.line([x0, T(ox, 0, 0)[1], x0, T(ox, 0, H)[1]], fill="black", width=2)
d.text((x0 - 18, (T(ox, 0, 0)[1] + T(ox, 0, H)[1]) / 2), f"{H:.0f}", font=F, fill="black", anchor="mm")

# ---------------- Rueckplatte ----------------
ox = M + W * S + GAP
d.text((ox + W * S / 2, M), "Rückplatte, Blick auf die Wand (Maße ab unterer linker Ecke)", font=FT, fill="black", anchor="mm")
rrect(ox, 0, 0, W, H, rc, outline="#bbbbbb", width=1)
rrect(ox, wall + tol, wall + tol, W - wall - tol, H - wall - tol, max(rc - wall - tol, 1),
      fill="#f3f3f3", outline="black", width=3)


def slot(c, horizontal):
    half = slot_len / 2
    if horizontal:
        rrect(ox, c[0] - half - screw_d / 2, c[1] - screw_d / 2, c[0] + half + screw_d / 2, c[1] + screw_d / 2,
              screw_d / 2, fill="white", outline="black", width=2)
    else:
        rrect(ox, c[0] - screw_d / 2, c[1] - half - screw_d / 2, c[0] + screw_d / 2, c[1] + half + screw_d / 2,
              screw_d / 2, fill="white", outline="black", width=2)


slot(s_ur, True)
slot(s_ll, False)
text(ox, s_ur[0], s_ur[1] + 8, f"Langloch ±{slot_len / 2:.0f}  ({s_ur[0]:.0f} | {s_ur[1]:.1f})".replace(".", ","), FS)
text(ox, s_ll[0] + 22, s_ll[1], f"Langloch ±{slot_len / 2:.0f}", FS)
text(ox, s_ll[0] + 22, s_ll[1] - 4, f"({s_ll[0]:.0f} | {s_ll[1]:.1f})".replace(".", ","), FS)
# Abstand der Wandschrauben
ya = T(ox, 0, s_ll[1] - 11)[1]
xa, xb = T(ox, s_ll[0], 0)[0], T(ox, s_ur[0], 0)[0]
d.line([xa, ya, xb, ya], fill="#c00000", width=2)
for xx in (xa, xb):
    d.line([xx, ya - 8, xx, ya + 8], fill="#c00000", width=2)
d.text(((xa + xb) / 2, ya - 12), f"Wandschrauben {s_ur[0] - s_ll[0]:.0f} mm", font=FS, fill="#c00000", anchor="mm")
rect(ox, cable_c[0] - cable_w / 2, cable_c[1] - cable_h / 2, cable_c[0] + cable_w / 2, cable_c[1] + cable_h / 2,
     fill="white", outline="black", width=2)
text(ox, cable_c[0], cable_c[1] + 2, "Kabel", FS)
text(ox, cable_c[0], cable_c[1] - 3, f"{cable_w:.0f} × {cable_h:.0f}", FS)
rect(ox, pcb_o[0], pcb_o[1], pcb_o[0] + 70, pcb_o[1] + 50, outline="#2a9d3a", width=2)
text(ox, pcb_o[0] + 35, pcb_o[1] + 38, "Platine 70 × 50", F, "#2a9d3a")
for h in pcb_holes:
    c = (pcb_o[0] + h[0], pcb_o[1] + h[1])
    a, b = T(ox, c[0] - 3.2, c[1] + 3.2), T(ox, c[0] + 3.2, c[1] - 3.2)
    d.ellipse([a, b], fill="#bbbbbb", outline="black", width=1)
for x in hook_x:
    rect(ox, x - hook_w / 2, H - wall - 6, x + hook_w / 2, H - wall - 3.3, fill="#888888", outline="black")
text(ox, (hook_x[0] + hook_x[1]) / 2, H - wall - 5, "Haken zum Einhängen", FS)
for x in lock_x:
    rect(ox, x - lock_block[0] / 2, wall + tol, x + lock_block[0] / 2, wall + tol + lock_block[1],
         fill="#bbbbbb", outline="black")
text(ox, (lock_x[0] + lock_x[1]) / 2, wall + 5, "Schraubblöcke M3 (von unten)", FS)

img.save(os.path.join(ROOT, "gehaeuse-massbild.png"))
print("gehaeuse-massbild.png", img.size)
