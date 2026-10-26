# Charakter-Erstellung Teil 2 (Plan Aufgabe 2): Masken-Bilder rechnen (PIL, ohne Editor).
# Eingabe: Ash/Saved/AshFigurMasken/epic/*.png (Tools/figur_masken.py export): Epics Gesichtsregionen (Kacheln .1001 Gesicht, .1002 Körper,
# je vier Regionen in R/G/B/A), Rauschen, Grundfarbe K1 als Sicht-Referenz. Ausgabe: Ash/Saved/AshFigurMasken/bauen/T_Ash*.png (Graustufen, 2048²),
# dazu eine Übersicht uebersicht.png (Masken rot über der Grundfarbe). Import: figur_masken.py import.
# Regionen (26.10. gesichtet): A.R ganzes Gesicht, B.R Stirn, H.B Wangen, F.R Wangenknochen, G.A Kinn/Kiefer, H.G Hals unten, D.R Mund,
# E.B Augenhöhlen (zwei Flecken), C.B Brauen.
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

E = "G:/Game/Ash/Saved/AshFigurMasken/epic"
OUT = "G:/Game/Ash/Saved/AshFigurMasken/bauen"
N = 2048
os.makedirs(OUT, exist_ok=True)
random.seed(7)


def kanal(name, ch, kachel="1001"):
    im = Image.open(f"{E}/{name}.{kachel}.png").convert("RGBA")
    return im.split()["RGBA".index(ch)].resize((N, N), Image.LANCZOS)


def skal(im, f):
    return im.point(lambda v: min(255, int(v * f)))


def summe(*teile):
    out = Image.new("L", (N, N), 0)
    for t in teile:
        out = ImageChops.add(out, t)
    return out


def schwerpunkt(mask, seite=None):
    # Schwerpunkt der hellen Pixel; seite "L"/"R" = linke/rechte Bildhälfte (im UV: links = rechte Gesichtsseite des Betrachters)
    px = mask.resize((256, 256)).load()
    xs, ys, n = 0, 0, 0
    for y in range(256):
        for x in range(256):
            if seite == "L" and x >= 128: continue
            if seite == "R" and x < 128: continue
            v = px[x, y]
            if v > 100:
                xs += x; ys += y; n += 1
    return (xs / n * 8, ys / n * 8) if n else (N / 2, N / 2)


def linie(draw, p, dx, dy, laenge, breite, zitter=6):
    x, y = p
    for i in range(int(laenge / 8)):
        x2, y2 = x + dx * 8 + random.uniform(-zitter, zitter), y + dy * 8 + random.uniform(-zitter, zitter)
        draw.line((x, y, x2, y2), fill=255, width=breite)
        x, y = x2, y2


def weich(im, r=3):
    return im.filter(ImageFilter.GaussianBlur(r))


gesicht = kanal("region_A", "R"); stirn = kanal("region_B", "R"); wangen = kanal("region_H", "B"); knochen = kanal("region_F", "R")
kiefer = kanal("region_G", "A"); hals = kanal("region_H", "G"); mund = kanal("region_D", "R"); augen = kanal("region_E", "B"); brauen = kanal("region_C", "B")
rausch = kanal("noises", "R")
rausch_k = kanal("noises", "R", "1002")

ergebnis = {}
# Schmutz Gesicht: Rauschen × Regionen (Stirn, Wangen, Kiefer, Hals stärker, Rest schwach), weich
# Halsband: unterer Kachelteil (unter dem Kinn, ab v 0.62 weich auf 0.8 bei v 0.75) = Hals des Gesichts-Meshes; ohne das endet der
# Körper-Schmutz an der Naht (S7even 27.10. „der hals wird nicht bemalt“). 0.8 × Rauschen 1.6 ≈ Körper (Rauschen 1.3).
halsband = Image.linear_gradient("L").resize((N, N)).point(lambda v: int(204 * min(1.0, max(0.0, (v / 255 - 0.62) / 0.13))))
zonen = summe(skal(stirn, 0.9), skal(wangen, 1.0), skal(kiefer, 0.7), skal(hals, 0.8), skal(gesicht, 0.35), halsband)
dreck = ImageChops.multiply(zonen, rausch.point(lambda v: min(255, int(v * 1.6))))
ergebnis["T_AshDirt_Face"] = weich(dreck, 2)
# Schmutz Körper: Rauschen der Körperkachel, leicht angehoben
ergebnis["T_AshDirt_Body"] = weich(rausch_k.point(lambda v: min(255, int(v * 1.3))), 2)

# Feste UV-Lagen (Anteile der Kachel, gemessen an der Grundfarbe K1; MetaHuman-Gesichts-UV ist bei allen Köpfen gleich):
# Augen (0.42, 0.37)/(0.58, 0.37), Nase (0.50, 0.47), Mund (0.50, 0.58), Kinn (0.50, 0.66), Stirn (0.50, 0.24), Wangen (0.35, 0.50)/(0.65, 0.50),
# Hals (0.50, 0.80). Links/rechts hier = links/rechts im Bild. (Schwerpunkte der Regionsbilder taugen nicht: weiße Eckmarken, 26.10.)
def uv(x, y):
    return (x * N, y * N)

# Narben: dünne gezitterte Linien an der linken Braue, der rechten Wange, der Oberlippe
for name, start, dx, dy, laenge, breite in (("T_AshScar_Braue", uv(0.37, 0.31), 1.0, 0.35, 230, 14),
                                             ("T_AshScar_Wange", uv(0.60, 0.44), 0.7, 0.75, 320, 15),
                                             ("T_AshScar_Lippe", uv(0.515, 0.50), 0.05, 1.0, 140, 12)):
    im = Image.new("L", (N, N), 0); d = ImageDraw.Draw(im)
    linie(d, start, dx, dy, laenge, breite)
    ergebnis[name] = weich(im, 1.5)

# Tätowierungen: Stirnband aus Strichen, drei Striche unter dem linken Auge, Rune am Hals
im = Image.new("L", (N, N), 0); d = ImageDraw.Draw(im)
sx, sy = uv(0.50, 0.28)
for i in range(-5, 6):
    x = sx + i * 64
    d.line((x, sy - 30, x, sy + 30), fill=255, width=12)
    if i % 2 == 0: d.line((x - 22, sy - 30, x + 22, sy - 30), fill=255, width=10)
    else: d.line((x - 22, sy + 30, x + 22, sy + 30), fill=255, width=10)
ergebnis["T_AshTattoo_Stirn"] = weich(im, 1)
im = Image.new("L", (N, N), 0); d = ImageDraw.Draw(im)
wx, wy = uv(0.40, 0.46)
for i in range(3):
    x = wx - 40 + i * 40
    d.line((x, wy, x - 12, wy + 120), fill=255, width=12)
ergebnis["T_AshTattoo_Wange"] = weich(im, 1)
im = Image.new("L", (N, N), 0); d = ImageDraw.Draw(im)
hx, hy = uv(0.50, 0.85)
d.line((hx, hy - 150, hx, hy + 120), fill=255, width=14)
d.line((hx, hy - 150, hx + 90, hy - 50), fill=255, width=14)
d.line((hx, hy - 30, hx - 90, hy + 70), fill=255, width=14)
d.line((hx, hy - 30, hx + 90, hy + 70), fill=255, width=14)
ergebnis["T_AshTattoo_Hals"] = weich(im, 1)

# Sommersprossen: Epics Bilder, Kanal mit dem meisten Inhalt, als eigene Graustufen-Masken (kein Plugin-Verweis zur Laufzeit)
from PIL import ImageStat
for quelle, name in (("freckles_1", "T_AshFreckles_Leicht"), ("freckles_3", "T_AshFreckles_Stark")):
    im = Image.open(f"{E}/{quelle}.png").convert("RGBA")
    # Epics Bild: weißer Grund, Punkte dunkel im G-Kanal -> invertieren (26.10.: R 248, G 168, B/A 255)
    g = im.split()[1]
    ergebnis[name] = g.point(lambda v: 255 - v).resize((N, N), Image.LANCZOS)
# Altersflecken (27.10., S7even „beim alter ändert sich nur die haarfarbe“): unregelmäßige weiche Flecken, im Gesicht an Stirn, Schläfen,
# Wangenknochen und Hals, am Körper locker verstreut. Eigener Zufall, damit Narben/Tätowierungen gleich bleiben.
zz = random.Random(11)
def flecken(anzahl, gewicht=None):
    im = Image.new("L", (N, N), 0); d = ImageDraw.Draw(im)
    gw = gewicht.resize((256, 256)).load() if gewicht else None
    gesetzt = 0
    while gesetzt < anzahl:
        x, y = zz.uniform(0, N), zz.uniform(0, N)
        if gw and zz.random() * 255 > gw[int(x / 8), int(y / 8)]: continue
        r = zz.uniform(6, 22)
        d.ellipse((x - r * zz.uniform(0.7, 1.3), y - r, x + r * zz.uniform(0.7, 1.3), y + r), fill=zz.randint(140, 255))
        gesetzt += 1
    return weich(im, 4)
orte = Image.new("L", (N, N), 0); d = ImageDraw.Draw(orte)
for (x, y, rx, ry, w) in ((0.50, 0.20, 0.17, 0.07, 255), (0.25, 0.30, 0.07, 0.09, 255), (0.75, 0.30, 0.07, 0.09, 255),
                          (0.30, 0.47, 0.07, 0.05, 200), (0.70, 0.47, 0.07, 0.05, 200), (0.50, 0.86, 0.30, 0.08, 70)):
    d.ellipse(((x - rx) * N, (y - ry) * N, (x + rx) * N, (y + ry) * N), fill=w)
orte = ImageChops.subtract(weich(orte, 40), skal(augen, 3.0))
ergebnis["T_AshAgeSpots_Face"] = flecken(160, orte)
ergebnis["T_AshAgeSpots_Body"] = flecken(900)
ergebnis["T_AshMask_Black"] = Image.new("L", (4, 4), 0)
for name, im in ergebnis.items():
    im.save(f"{OUT}/{name}.png")
    print("ASH-MASKEN gebaut", name, im.size, "hell", sum(1 for v in im.resize((128, 128)).getdata() if v > 60))

# Übersicht: Masken rot über der Grundfarbe
bc = Image.open(f"{E}/k1_basecolor.png").convert("RGB").resize((512, 512))
namen = [n for n in ergebnis if n not in ("T_AshMask_Black", "T_AshDirt_Body")]
out = Image.new("RGB", (512 * len(namen), 512))
for i, n in enumerate(namen):
    rot = Image.new("RGB", (512, 512), (255, 40, 40)); m = ergebnis[n].resize((512, 512))
    t = Image.composite(rot, bc, m); ImageDraw.Draw(t).text((6, 6), n, fill=(255, 220, 0)); out.paste(t, (i * 512, 0))
out.save(f"{OUT}/uebersicht.png")
print("ASH-MASKEN fertig", len(ergebnis))
