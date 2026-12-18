#!/usr/bin/env python3
"""Setzt die Website-Aufnahmen von TIDE und KINILAW auf das Navy der Agentur-Seite (#1f213b),
Hochformat 4:5 für Instagram und LinkedIn. Aufruf: python3 _seite/navy.py"""
import json
from pathlib import Path
from PIL import Image, ImageDraw

W = Path(__file__).resolve().parent.parent
NAVY = (31, 33, 59)
B, H = 1620, 2025

def runde(bild, r):
    m = Image.new('L', (bild.width * 3, bild.height * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), r * 3, fill=255)
    return m.resize(bild.size, Image.LANCZOS)

for pid in ['tide', 'kinilaw']:
    o = W / pid
    ziel = o / 'navy'
    ziel.mkdir(exist_ok=True)
    liste = json.loads((o / 'liste.json').read_text())
    n = 0
    for d in liste['aufnahmen']:
        q = Image.open(o / 'aufnahmen' / d).convert('RGB')
        if q.height / q.width < 0.16:
            continue
        handy = d.startswith('handy')
        rand_x, rand_y = (180, 150) if handy else (100, 150)
        f = min((B - 2 * rand_x) / q.width, (H - 2 * rand_y) / q.height)
        g = q.resize((round(q.width * f), round(q.height * f)), Image.LANCZOS)
        flaeche = Image.new('RGB', (B, H), NAVY)
        x, y = (B - g.width) // 2, (H - g.height) // 2
        flaeche.paste(g, (x, y), runde(g, 44 if handy else 22))
        flaeche.save(ziel / f'navy-{d}', quality=90, optimize=True, progressive=True)
        n += 1
    print(pid, n)
