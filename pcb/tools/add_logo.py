"""Hunde-Logo auf den Bestueckungsdruck der fertigen SMD-Platine setzen.

Sucht die groesste freie Stelle (keine Pads, Vias, Bauteil-Drucke oder Texte)
und setzt dort pcb/logo-hund.png als Rasterbild auf F.SilkS. Das Routing bleibt
unveraendert. Ein vorhandenes Logo (Gruppe "logo-hund") wird ersetzt.
Aufruf:  "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" tools\\add_logo.py
"""
import os
import pcbnew
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(HERE)
PCB = os.path.join(PRJ, "vaillant-789.kicad_pcb")
PNG = os.path.join(PRJ, "logo-hund.png")
PX = 0.08                       # Rastermass mm (wie THT-Platine)
GROUP = "logo-hund"


def MM(v):
    return pcbnew.FromMM(v)


def V(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def box_mm(bb, m=0.0):
    return (pcbnew.ToMM(bb.GetLeft()) - m, pcbnew.ToMM(bb.GetTop()) - m,
            pcbnew.ToMM(bb.GetRight()) + m, pcbnew.ToMM(bb.GetBottom()) + m)


b = pcbnew.LoadBoard(PCB)

# altes Logo entfernen
for g in list(b.Groups()):
    if g.GetName() == GROUP:
        for it in list(g.GetItems()):
            b.Remove(it)
        b.Remove(g)

edge = box_mm(b.GetBoardEdgesBoundingBox())
obst = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        obst.append(box_mm(p.GetBoundingBox(), 0.4))
    for d in fp.GraphicalItems():
        if d.GetLayer() == pcbnew.F_SilkS:
            obst.append(box_mm(d.GetBoundingBox(), 0.3))
    for f in fp.GetFields():
        if f.IsVisible() and f.GetLayer() == pcbnew.F_SilkS:
            obst.append(box_mm(f.GetBoundingBox(), 0.3))
tracks = list(b.GetTracks())
ends = set()
for t in tracks:
    if t.GetClass() != "PCB_VIA":
        ends.add((t.GetStart().x, t.GetStart().y))
        ends.add((t.GetEnd().x, t.GetEnd().y))
# reine Masse-Stitching-Vias (ohne Leiterbahn) duerfen weichen, alle anderen sind Hindernis
stitch = []
for t in tracks:
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition()
        if t.GetNetname() == "/GND" and (p.x, p.y) not in ends:
            stitch.append(t)
        else:
            obst.append(box_mm(t.GetBoundingBox(), 0.3))
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.F_SilkS:
        obst.append(box_mm(d.GetBoundingBox(), 0.3))


def frei(x0, y0, s):
    x1, y1 = x0 + s, y0 + s
    if x0 < edge[0] + 1.0 or y0 < edge[1] + 1.0 or x1 > edge[2] - 1.0 or y1 > edge[3] - 1.0:
        return False
    return not any(x0 < o[2] and x1 > o[0] and y0 < o[3] and y1 > o[1] for o in obst)


best = None
s = 14.0
while s >= 5.0 and best is None:
    y = edge[1]
    while y < edge[3] and best is None:
        x = edge[0]
        while x < edge[2]:
            if frei(x, y, s):
                best = (x, y, s)
                break
            x += 0.25
        y += 0.25
    s -= 0.25
if best is None:
    raise SystemExit("kein freier Platz fuer das Logo")
x0, y0, s = best
size = s - 0.2
cx, cy = x0 + s / 2, y0 + s / 2

im = Image.open(PNG).convert("L")
n = int(round(size / PX))
w, h = im.size
sc = n / max(w, h)
im = im.resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.LANCZOS)
W, H = im.size
pix = im.load()
ox, oy = cx - W * PX / 2, cy - H * PX / 2
open_runs, rects = {}, []
for y in range(H + 1):
    runs = set()
    if y < H:
        x = 0
        while x < W:
            if pix[x, y] < 128:
                st = x
                while x < W and pix[x, y] < 128:
                    x += 1
                runs.add((st, x))
            else:
                x += 1
    for r in list(open_runs):
        if r not in runs:
            rects.append((r[0], open_runs.pop(r), r[1], y))
    for r in runs:
        open_runs.setdefault(r, y)

grp = pcbnew.PCB_GROUP(b)
grp.SetName(GROUP)
b.Add(grp)
for (xa, ya, xb, yb) in rects:
    sh = pcbnew.PCB_SHAPE(b)
    sh.SetShape(pcbnew.SHAPE_T_RECT)
    sh.SetStart(V(ox + xa * PX, oy + ya * PX))
    sh.SetEnd(V(ox + xb * PX, oy + yb * PX))
    sh.SetFilled(True)
    sh.SetWidth(0)
    sh.SetLayer(pcbnew.F_SilkS)
    b.Add(sh)
    grp.AddItem(sh)

# Stitching-Vias unter dem Logo entfernen, Masseflaechen neu fuellen
weg = 0
for v in stitch:
    bx = box_mm(v.GetBoundingBox(), 0.3)
    if bx[0] < x0 + s and bx[2] > x0 and bx[1] < y0 + s and bx[3] > y0:
        b.Remove(v)
        weg += 1
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
print("entfernte Stitching-Vias:", weg)

b.Save(PCB)
print(f"Logo {size:.1f} mm bei ({cx - edge[0]:.1f} | {cy - edge[1]:.1f}) mm ab Platinenecke, {len(rects)} Rechtecke")
