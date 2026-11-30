"""Stackup-Farben der Platinen setzen: weisse Loetstoppmaske, schwarzer Druck.

Nur fuer die 3D-Ansicht/Renders (kicad-cli pcb render --use-board-stackup-colors);
die Gerber-Daten aendern sich nicht. Die Farbe waehlt man bei JLCPCB bei der Bestellung.
Aufruf:  python tools/pcb_farben.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASKE, DRUCK = "White", "Black"

STACKUP = f'''(stackup
			(layer "F.SilkS" (type "Top Silk Screen") (color "{DRUCK}"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "{MASKE}") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "{MASKE}") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen") (color "{DRUCK}"))
			(copper_finish "None")
			(dielectric_constraints no)
		)
		'''

for sub in ("pcb", "pcb-tht"):
    path = os.path.join(ROOT, sub, "vaillant-789.kicad_pcb")
    s = open(path, encoding="utf-8").read()
    # vorhandenen Stackup entfernen (Klammern zaehlen)
    i = s.find("(stackup")
    if i >= 0:
        d, j = 0, i
        while True:
            if s[j] == "(":
                d += 1
            elif s[j] == ")":
                d -= 1
                if d == 0:
                    break
            j += 1
        s = s[:i] + s[j + 1:].lstrip()
    m = re.search(r"\(setup\s*", s)
    s = s[:m.end()] + STACKUP + s[m.end():]
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print(sub, "->", MASKE, "/", DRUCK)
