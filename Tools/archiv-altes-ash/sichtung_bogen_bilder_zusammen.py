"""Fügt die Abschnitts-Bilder von Tools/sichtung_bogen_bilder.py je Reihe untereinander zu einem JPEG zusammen (19.10.).
Aufruf: python -I Tools/sichtung_bogen_bilder_zusammen.py  ->  docs/analysis/bilder/2026-10-19-sichtung-boegen/<reihe>.jpg + uebersicht.jpg"""
import glob
import os
import re

from PIL import Image

QUELLE = "G:/AshLager/AshLager/Saved/Screenshots/WindowsEditor"
ZIEL = "G:/Game/docs/analysis/bilder/2026-10-19-sichtung-boegen"
os.makedirs(ZIEL, exist_ok=True)
reihen = {}
for f in sorted(glob.glob(f"{QUELLE}/bogen_*_*.png")):
    name, n = re.match(r"bogen_(.+)_(\d+)\.png$", os.path.basename(f)).groups()
    reihen.setdefault(name, []).append((int(n), f))
for name, teile in reihen.items():
    bilder = [Image.open(f).convert("RGB") for _, f in sorted(teile)]
    b, h = bilder[0].size
    ganz = Image.new("RGB", (b, h * len(bilder)), "black")
    for i, im in enumerate(bilder):
        ganz.paste(im, (0, i * h))
    ganz.save(f"{ZIEL}/{name}.jpg", quality=82)
    print(name, len(bilder), "Abschnitte")
u = f"{QUELLE}/bogen_uebersicht.png"
if os.path.exists(u):
    Image.open(u).convert("RGB").save(f"{ZIEL}/uebersicht.jpg", quality=82)
    print("uebersicht")
