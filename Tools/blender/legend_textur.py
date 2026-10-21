# Textur für den neuen legendären Bogen (Konzeptbild 21.10.): dunkles Holz mit Maserung, eingeschnitzte Runen (bronzefarben) auf beiden
# Wurfarmen. UV des Holzes: u = Lage entlang des Bogens (0 = Spitze unten, 0,5 = Griff, 1 = Spitze oben), v = Winkel um den Querschnitt.
# Aufruf: python Tools/blender/legend_textur.py <aus.png> [groesse=2048]   (läuft ohne Blender, braucht Pillow)
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

aus = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 2048
random.seed(7)
img = Image.new("RGB", (N, N), (52, 36, 24))
px = img.load()
# Maserung: Streifen entlang u (x-Richtung des Bogens) mit leichtem Wellen
for y in range(N):
    for x in range(0, N, 1):
        w = math.sin(y * 0.11 + math.sin(x * 0.013) * 2.5) * 0.5 + math.sin(y * 0.37 + x * 0.004) * 0.3
        k = 1.0 + 0.28 * w + random.uniform(-0.05, 0.05)
        r, g, b = 74 * k, 50 * k, 32 * k
        px[x, y] = (int(max(0, min(255, r))), int(max(0, min(255, g))), int(max(0, min(255, b))))
img = img.filter(ImageFilter.GaussianBlur(0.6))
d = ImageDraw.Draw(img)
# Griffzone (u 0,44–0,56) etwas dunkler, darunter liegt das Leder
d.rectangle([int(0.44 * N), 0, int(0.56 * N), N], fill=(30, 22, 16))
# Runen: einfache Strichzeichen (Elder-Futhark-artig, frei), entlang u auf der Rückenseite (v 0,55–0,95) beider Wurfarme
RUNEN = [  # Liste von Strichen je Zeichen, Koordinaten 0..1 im Zeichenfeld
    [((0.5, 0), (0.5, 1)), ((0.5, 0.2), (0.9, 0.5)), ((0.5, 0.5), (0.9, 0.8))],      # F-artig
    [((0.2, 1), (0.5, 0)), ((0.5, 0), (0.8, 1))],                                      # Λ
    [((0.5, 0), (0.5, 1)), ((0.2, 0.3), (0.8, 0.7)), ((0.8, 0.3), (0.2, 0.7))],         # Kreuz mit Stamm
    [((0.2, 0), (0.8, 1)), ((0.8, 0), (0.2, 1))],                                      # X
    [((0.5, 0), (0.5, 1)), ((0.5, 0), (0.85, 0.35)), ((0.85, 0.35), (0.5, 0.7))],      # Þ-artig
    [((0.3, 0), (0.3, 1)), ((0.7, 0), (0.7, 1)), ((0.3, 0.5), (0.7, 0.5))],            # H
    [((0.5, 0), (0.5, 1)), ((0.2, 0.25), (0.5, 0)), ((0.8, 0.25), (0.5, 0))],          # Pfeil
    [((0.5, 0), (0.5, 1)), ((0.5, 0.4), (0.9, 0.0)), ((0.5, 0.4), (0.9, 0.8))],        # Y-artig
]
BRONZE = (168, 122, 58)
DUNKEL = (24, 16, 10)
def rune(u0, u1, v0, v1, z):
    bw, bh = int((u1 - u0) * N), int((v1 - v0) * N)
    for (ax, ay), (bx, by) in RUNEN[z]:
        p = (int(u0 * N + ax * bw), int(v0 * N + ay * bh)); q = (int(u0 * N + bx * bw), int(v0 * N + by * bh))
        d.line([p, q], fill=DUNKEL, width=max(3, N // 170))   # Schnittkante
        d.line([(p[0] - 2, p[1] - 2), (q[0] - 2, q[1] - 2)], fill=BRONZE, width=max(2, N // 260))
for seite in (0, 1):
    for i in range(7):
        u = (0.07 + i * 0.045) if seite == 0 else (0.60 + i * 0.045)
        rune(u, u + 0.03, 0.62, 0.88, (i + seite * 3) % len(RUNEN))
# Spitzenzonen (u < 0,04 und > 0,96) hell wie Knochen, falls die Spitzen dieselbe UV nutzen
d.rectangle([0, 0, int(0.035 * N), N], fill=(214, 200, 176)); d.rectangle([int(0.965 * N), 0, N, N], fill=(214, 200, 176))
img.save(aus)
print("TEXTUR geschrieben", aus, img.size)
