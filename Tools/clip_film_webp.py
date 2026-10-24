"""Animierte WebP-Bilder aus den Einzelbildern von Tools/lager_clip_film.py (S7even 24.10.: bewegte Clips statt Filmstreifen).
Je Unterordner <Quelle>/<Kürzel>/NNN.png ein <Ziel>/<Kürzel>.webp: mittig zugeschnitten, verkleinert, FPS Bilder pro Sekunde, endlos.
Aufruf: python Tools/clip_film_webp.py <Quellordner> <Zielordner> [fps=12] [breite=360] [qualitaet=55]"""
import glob
import os
import sys
from PIL import Image

QUELLE, ZIEL = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/")
OPT = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
FPS, BREITE, Q = float(OPT.get("fps", 12)), int(OPT.get("breite", 360)), int(OPT.get("qualitaet", 55))
os.makedirs(ZIEL, exist_ok=True)
gesamt = 0
for ordner in sorted(glob.glob(QUELLE + "/*/")):
    kurz = os.path.basename(ordner.rstrip("/\\"))
    bilder = []
    for f in sorted(glob.glob(ordner + "*.png")):
        im = Image.open(f).convert("RGB")
        w, h = im.size
        im = im.crop((int(w * 0.12), int(h * 0.04), int(w * 0.88), h))   # Figur steht mittig, Rand ist leerer Boden/Himmel
        im = im.resize((BREITE, int(BREITE * im.size[1] / im.size[0])))
        bilder.append(im)
    if not bilder:
        continue
    datei = f"{ZIEL}/{kurz}.webp"
    bilder[0].save(datei, save_all=True, append_images=bilder[1:], duration=int(1000 / FPS), loop=0, quality=Q, method=4)
    gesamt += os.path.getsize(datei)
    print(kurz, len(bilder), os.path.getsize(datei) // 1024, "KB")
print("gesamt", gesamt // 1024, "KB")
