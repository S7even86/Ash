# U4b: Fenster-Ecke aus der HUD-Vorgabe §3b (SVG oben links, Farbe #E9C77E) als PNG 128 x 128 zeichnen (PIL, 8-fach überabgetastet).
# Aufruf: python Tools/u4b_ecke.py  ->  Tools/u4b_assets/T_AshFensterEcke.png
import math
from PIL import Image, ImageDraw

N, SS = 128, 8
S = N * SS / 48.0          # SVG-Einheiten (viewBox 48) -> Pixel
GOLD = (0xE9, 0xC7, 0x7E)
img = Image.new("RGBA", (N * SS, N * SS), (0, 0, 0, 0))


def stroke(pts, w, a=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    p = [(x * S, y * S) for x, y in pts]
    d.line(p, fill=GOLD + (255,), width=max(1, round(w * S)), joint="curve")
    r = w * S / 2
    for x, y in (p[0], p[-1]):   # runde Enden
        d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD + (255,))
    if a < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)


def bogen(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def bezier(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * e for a, b, c, e in zip(p0, p1, p2, p3)))
    return out


stroke([(2.5, 46), (2.5, 11)] + bogen(11, 11, 8.5, 180, 270) + [(46, 2.5)], 2.2)
stroke([(8, 46), (8, 17)] + bogen(17, 17, 9, 180, 270) + [(46, 8)], 0.9, 0.55)
stroke(bezier((2.5, 27), (8.5, 27), (12, 30.5), (12, 36.5)), 1.3)
stroke(bezier((27, 2.5), (27, 8.5), (30.5, 12), (36.5, 12)), 1.3)
ImageDraw.Draw(img).polygon([(7 * S, 3 * S), (11 * S, 7 * S), (7 * S, 11 * S), (3 * S, 7 * S)], fill=GOLD + (255,))
img.resize((N, N), Image.LANCZOS).save("Tools/u4b_assets/T_AshFensterEcke.png")
print("ok")
