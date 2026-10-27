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

# Tätowierungen (27.10. neu, S7even „paar coolere tattos“): nordisch/keltisch, Tinte ungleichmäßig (Rauschen), Kanten leicht verlaufen.
# Zeilennamen der alten drei bleiben (Figur-Dateien), Motive neu: Stirn = Knotenband, Wange = Krallen, Hals = Knotenband ums Hals.
import math
tz = random.Random(23)
tinte = rausch.point(lambda v: int(150 + v * 105 / 255))   # Tintendichte 60–100 %


def tusche(im, r=1.6):
    return ImageChops.multiply(weich(im, r), tinte)


def zopf(d, x0, x1, y, amp, periode, breite, rand=True):
    # zwei verflochtene Stränge (über/unter abwechselnd) zwischen zwei Randlinien
    def p(s, x): return (x, y + amp * math.sin((x - x0) / periode * math.pi + s * math.pi))
    xs = [x0 + i * 4 for i in range(int((x1 - x0) / 4) + 1)]
    for s in (0, 1):
        d.line([p(s, x) for x in xs], fill=255, width=breite, joint="curve")
    for k in range(1, int((x1 - x0) / periode) + 1):
        xc = x0 + k * periode; oben = k % 2
        seg = [p(oben, x) for x in xs if abs(x - xc) < periode * 0.3]
        if seg:
            d.line(seg, fill=0, width=breite + 14); d.line(seg, fill=255, width=breite, joint="curve")
    if rand:
        for dy in (-amp - breite - 10, amp + breite + 10):
            d.line((x0, y + dy, x1, y + dy), fill=255, width=max(4, breite // 2))


def keil(d, a, b, w0, w1):
    # Strich, der von Breite w0 auf w1 ausläuft
    (ax, ay), (bx, by) = a, b; l = math.hypot(bx - ax, by - ay) or 1; nx, ny = -(by - ay) / l, (bx - ax) / l
    d.polygon([(ax + nx * w0, ay + ny * w0), (bx + nx * w1, by + ny * w1), (bx - nx * w1, by - ny * w1), (ax - nx * w0, ay - ny * w0)], fill=255)


def neu():
    im = Image.new("L", (N, N), 0); return im, ImageDraw.Draw(im)


# Knotenband über die Stirn
im, d = neu(); zopf(d, *uv(0.31, 0.20)[:1], uv(0.69, 0)[0], uv(0, 0.215)[1], 26, 70, 11)
ergebnis["T_AshTattoo_Stirn"] = tusche(im)
# Krallen: drei auslaufende Risse schräg über die rechte Wange
im, d = neu()
for i in range(3):
    keil(d, uv(0.585 + i * 0.03, 0.43), uv(0.635 + i * 0.03, 0.60), 13, 2)
ergebnis["T_AshTattoo_Wange"] = tusche(im)
# Knotenband rund um den Hals (ganze Breite der Kachel = einmal herum)
im, d = neu(); zopf(d, 0, N, uv(0, 0.88)[1], 30, 82, 13)
ergebnis["T_AshTattoo_Hals"] = tusche(im)
# Rabenschwinge: Federn vom äußeren linken Augenwinkel zur Schläfe
im, d = neu(); ax, ay = uv(0.33, 0.37)
for i, w in enumerate(range(-172, -112, 9)):
    l = 150 + 22 * i + tz.uniform(-10, 10); b = math.radians(w)
    keil(d, (ax, ay), (ax + l * math.cos(b), ay + l * math.sin(b)), 9, 1)
    for t in (0.45, 0.7):   # Federkiel-Kerben
        cx, cy = ax + l * t * math.cos(b), ay + l * t * math.sin(b)
        d.line((cx, cy, cx + 16 * math.cos(b + 2.4), cy + 16 * math.sin(b + 2.4)), fill=0, width=4)
ergebnis["T_AshTattoo_Rabe"] = tusche(im)
# Runenkreis an der rechten Schläfe: Doppelring, acht Speichen mit Gabel/Balken/Punkt
im, d = neu(); cx, cy = uv(0.74, 0.28); R = 105
d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=255, width=8); d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), outline=255, width=7)
for k in range(8):
    b = k * math.pi / 4; ex, ey = cx + (R - 6) * math.cos(b), cy + (R - 6) * math.sin(b)
    d.line((cx + 26 * math.cos(b), cy + 26 * math.sin(b), ex, ey), fill=255, width=7)
    qx, qy = cx + (R - 34) * math.cos(b), cy + (R - 34) * math.sin(b)
    if k % 3 == 0:
        for s in (-0.5, 0.5): d.line((qx, qy, qx + 26 * math.cos(b + s), qy + 26 * math.sin(b + s)), fill=255, width=6)
    elif k % 3 == 1:
        d.line((qx - 16 * math.sin(b), qy + 16 * math.cos(b), qx + 16 * math.sin(b), qy - 16 * math.cos(b)), fill=255, width=6)
    else:
        d.ellipse((qx - 9, qy - 9, qx + 9, qy + 9), fill=255)
ergebnis["T_AshTattoo_Runenkreis"] = tusche(im)
# Triskele: drei Spiralen auf der linken Wange
im, d = neu(); cx, cy = uv(0.33, 0.50)
for k in range(3):
    b0 = k * 2 * math.pi / 3
    pts = [(cx + (4 + 13 * t) * math.cos(b0 + t), cy + (4 + 13 * t) * math.sin(b0 + t)) for t in [i * 0.08 for i in range(0, 120)]]
    d.line(pts, fill=255, width=8, joint="curve")
ergebnis["T_AshTattoo_Triskele"] = tusche(im)
# Kinnrunen: drei senkrechte Runenstäbe unter der Unterlippe
im, d = neu(); y0, y1 = uv(0, 0.635)[1], uv(0, 0.72)[1]
for i, x in enumerate((uv(0.465, 0)[0], uv(0.50, 0)[0], uv(0.535, 0)[0])):
    d.line((x, y0, x, y1), fill=255, width=11)
    m = (y0 + y1) / 2
    if i == 0: d.line((x, m - 30, x + 28, m - 55), fill=255, width=9)
    if i == 1: d.line((x - 28, m - 50, x, m - 25), fill=255, width=9); d.line((x + 28, m - 50, x, m - 25), fill=255, width=9)
    if i == 2: d.line((x, m - 30, x - 28, m - 55), fill=255, width=9)
ergebnis["T_AshTattoo_Kinn"] = tusche(im)

# Arm-Tätowierungen in der Körper-UV (27.10.): Lage der Arme aus den Kleidungsmasken (Blender nach Knochen, schwarz = Bereich).
# Linker Arm im Bild x 0.03–0.34: Oberarm oben (y 0.03–0.27), Unterarm darunter bis zum Handgelenk (y ≈ 0.42); quer = einmal um den Arm.
# Gezeichnet wird der linke Arm, der rechte ist gespiegelt.
KM = "G:/Game/Tools/blender/out/kleidung/masken"
def bereich(name):
    return ImageChops.invert(Image.open(f"{KM}/T_AshClothMask_{name}.png").convert("L")).resize((N, N)).filter(ImageFilter.MaxFilter(9))
oberarm, unterarm = bereich("UpperArms"), bereich("Forearms")
tinte_k = rausch_k.point(lambda v: int(150 + v * 105 / 255))
def arm_tusche(im, bereich_maske):
    beide = ImageChops.add(im, im.transpose(Image.FLIP_LEFT_RIGHT))
    return ImageChops.multiply(ImageChops.multiply(weich(beide, 1.6), bereich_maske), tinte_k)
RUNEN = [  # Strichrunen im Kasten 0..1 (x, y): ᚠ ᚢ ᚦ ᚱ ᚲ ᚷ ᛉ ᛟ
    [((0.3, 0), (0.3, 1)), ((0.3, 0.15), (0.8, 0)), ((0.3, 0.45), (0.8, 0.3))],
    [((0.25, 0), (0.25, 1)), ((0.25, 0), (0.75, 0.3)), ((0.75, 0.3), (0.75, 1))],
    [((0.3, 0), (0.3, 1)), ((0.3, 0.25), (0.75, 0.5)), ((0.75, 0.5), (0.3, 0.75))],
    [((0.3, 0), (0.3, 1)), ((0.3, 0), (0.75, 0.25)), ((0.75, 0.25), (0.3, 0.5)), ((0.3, 0.5), (0.75, 1))],
    [((0.7, 0.1), (0.3, 0.5)), ((0.3, 0.5), (0.7, 0.9))],
    [((0.2, 0.1), (0.8, 0.9)), ((0.8, 0.1), (0.2, 0.9))],
    [((0.5, 0), (0.5, 1)), ((0.5, 0.45), (0.15, 0)), ((0.5, 0.45), (0.85, 0))],
    [((0.5, 0), (0.85, 0.35)), ((0.85, 0.35), (0.15, 1)), ((0.5, 0), (0.15, 0.35)), ((0.15, 0.35), (0.85, 1))],
]
# Armbänder: Zopf um den Oberarm und ums Handgelenk
im, d = neu()
zopf(d, *uv(0.02, 0)[:1], uv(0.36, 0)[0], uv(0, 0.13)[1], 24, 64, 11)
zopf(d, *uv(0.10, 0)[:1], uv(0.36, 0)[0], uv(0, 0.385)[1], 16, 48, 9)
ergebnis["T_AshTattoo_Armbaender_Body"] = arm_tusche(im, ImageChops.add(oberarm, unterarm))
# Runenärmel: Runenreihe außen den Unterarm hinunter, Zopf an der Schulter
im, d = neu()
zopf(d, *uv(0.02, 0)[:1], uv(0.36, 0)[0], uv(0, 0.08)[1], 20, 56, 10)
x0, y0, s = uv(0.205, 0.235)[0], uv(0.205, 0.235)[1], 62
for i, rune in enumerate(RUNEN[:6]):
    for (a, b) in rune:
        d.line((x0 + a[0] * s * 0.7, y0 + i * s * 1.15 + a[1] * s, x0 + b[0] * s * 0.7, y0 + i * s * 1.15 + b[1] * s), fill=255, width=9)
ergebnis["T_AshTattoo_Runen_Body"] = arm_tusche(im, ImageChops.add(oberarm, unterarm))

# ---- 27.10. nachts: mehr Motive (Plan docs/superpowers/plans/2026-10-27-charakter-tattoos.md, Aufgabe 5; Auswahl selbst, S7even) ----
# Lage in der Körper-UV, gemessen mit Tools/blender/uv_lage.py am vollen Körper (MH_Ash_M_Body_voll.fbx):
#   Brust/Bauch = obere Mittel-Insel, aufrecht: Schlüsselbein v 0.14 (z 147), Brust v 0.20, Bauch v 0.36 (z 111), Breite x 0.35–0.65.
#   Rücken = untere Mittel-Insel, KOPFSTEHEND: Kreuz v 0.43 (z 110), Schulterblätter v 0.62, Nacken v 0.70 (z 150).
#   Linke Bildhälfte = rechter Arm der Figur (Figur schaut nach -Y, rechts = -X).
torso = bereich("Torso")
arme = ImageChops.add(oberarm, unterarm)
def body_tusche(im, maske, spiegeln=False):
    if spiegeln:
        im = ImageChops.add(im, im.transpose(Image.FLIP_LEFT_RIGHT))
    return ImageChops.multiply(ImageChops.multiply(weich(im, 1.6), maske), tinte_k)
def runenreihe(d, x0, y0, s, anzahl, start=0, dy=1.15, w=9, aufwaerts=False):
    for i in range(anzahl):
        rune = RUNEN[(start + i) % len(RUNEN)]
        for (a, b) in rune:
            ay, by = (1 - a[1], 1 - b[1]) if aufwaerts else (a[1], b[1])
            d.line((x0 + a[0] * s * 0.7, y0 + i * s * dy + ay * s, x0 + b[0] * s * 0.7, y0 + i * s * dy + by * s), fill=255, width=w)

# Ärmel: geflochtene Bänder dicht übereinander von der Schulter bis zum Handgelenk (rechter Arm = linke Bildhälfte)
im, d = neu()
for k, v in enumerate([0.045 + i * 0.042 for i in range(9)]):
    zopf(d, *uv(0.0, 0)[:1], uv(0.37, 0)[0], uv(0, v)[1], 18, 52 if k % 2 else 60, 10, rand=(k in (0, 8)))
aermel_r = ImageChops.multiply(weich(im, 1.6), arme)
ergebnis["T_AshTattoo_AermelRechts_Body"] = ImageChops.multiply(aermel_r, tinte_k)
ergebnis["T_AshTattoo_AermelLinks_Body"] = ImageChops.multiply(aermel_r.transpose(Image.FLIP_LEFT_RIGHT), tinte_k)
ergebnis["T_AshTattoo_AermelBeide_Body"] = ImageChops.multiply(ImageChops.add(aermel_r, aermel_r.transpose(Image.FLIP_LEFT_RIGHT)), tinte_k)
# Schulterrunen: Runenkreis außen an beiden Schultern
im, d = neu(); cx, cy = uv(0.17, 0.085); R = 85
d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=255, width=8); d.ellipse((cx - R + 22, cy - R + 22, cx + R - 22, cy + R - 22), outline=255, width=5)
for k in range(8):
    b = k * math.pi / 4 + 0.2
    rx, ry = cx + (R - 11) * math.cos(b), cy + (R - 11) * math.sin(b)
    d.line((rx - 9 * math.sin(b), ry + 9 * math.cos(b), rx + 9 * math.sin(b), ry - 9 * math.cos(b)), fill=255, width=6)
runenreihe(d, cx - 18, cy - 36, 36, 2, start=6, dy=1.05, w=7)
ergebnis["T_AshTattoo_Schulter_Body"] = body_tusche(im, arme, spiegeln=True)
# Brust-Rabe: Rumpf mittig, Schwingen über beide Brusthälften, Schwanz zum Bauch
im, d = neu(); cx, cy = uv(0.5, 0.195)
d.ellipse((cx - 26, cy - 60, cx + 26, cy + 70), fill=255)                      # Leib
d.ellipse((cx - 20, cy - 108, cx + 20, cy - 62), fill=255)                     # Kopf
d.polygon([(cx - 8, cy - 92), (cx + 8, cy - 92), (cx, cy - 132)], fill=255)    # Schnabel nach oben
for seite in (-1, 1):
    for k in range(9):
        b = math.radians(-20 + k * 13)                                         # Federn fächern nach außen/unten
        l = 260 - k * 16
        ex, ey = cx + seite * l * math.cos(b), cy - 30 + l * math.sin(b) * 0.9
        keil(d, (cx + seite * 20, cy - 30 + k * 8), (ex, ey), 14, 2)
for k in (-1, 0, 1):
    keil(d, (cx, cy + 60), (cx + k * 34, cy + 190), 14, 3)                       # Schwanzfedern
d.ellipse((cx - 6, cy - 92, cx + 6, cy - 80), fill=0)                          # Auge
ergebnis["T_AshTattoo_BrustRabe_Body"] = body_tusche(im, torso)
# Brustknoten: großer Runenkreis mitten auf der Brust
im, d = neu(); cx, cy = uv(0.5, 0.215); R = 150
for r, w in ((R, 10), (R - 28, 6), (46, 8)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=255, width=w)
for k in range(16):
    b = k * math.pi / 8
    d.line((cx + 46 * math.cos(b), cy + 46 * math.sin(b), cx + (R - 28) * math.cos(b), cy + (R - 28) * math.sin(b)), fill=255, width=6 if k % 2 else 9)
for k in range(8):
    b = k * math.pi / 4 + math.pi / 8; qx, qy = cx + (R - 14) * math.cos(b), cy + (R - 14) * math.sin(b)
    d.ellipse((qx - 7, qy - 7, qx + 7, qy + 7), fill=255)
ergebnis["T_AshTattoo_Brustknoten_Body"] = body_tusche(im, torso)
# Weltenbaum auf dem Rücken: Wurzeln am Kreuz, Krone zwischen den Schulterblättern (Insel kopfstehend: „oben“ am Körper = +v im Bild)
im, d = neu()
def ast(x, y, b, l, w, tiefe):
    ex, ey = x + l * math.sin(b), y + l * math.cos(b)
    keil(d, (x, y), (ex, ey), w, max(1.5, w * 0.6))
    if tiefe:
        for db in (-0.45, 0.4):
            ast(ex, ey, b + db + tz.uniform(-0.12, 0.12), l * 0.72, w * 0.62, tiefe - 1)
bx, by = uv(0.5, 0.50)
keil(d, (bx, by), (bx, uv(0, 0.585)[1]), 22, 15)                                # Stamm
ast(bx, uv(0, 0.585)[1], 0.0, 70, 15, 5)                                       # Krone nach „oben“ (+v)
for b in (-2.5, -2.9, 2.9, 2.5, 3.14):
    ast(bx, by, b, 60, 12, 2)                                                  # Wurzeln nach „unten“ (−v)
d.ellipse((bx - 150, uv(0, 0.565)[1] - 150, bx + 150, uv(0, 0.565)[1] + 150), outline=255, width=7)
ergebnis["T_AshTattoo_Weltenbaum_Body"] = body_tusche(im, torso)
# Rippenrunen: Runenreihe an der rechten Rippenseite (vorn, Inselrand links)
im, d = neu(); runenreihe(d, uv(0.372, 0)[0], uv(0, 0.215)[1], 50, 6, start=2, dy=1.2, w=8)
ergebnis["T_AshTattoo_Rippen_Body"] = body_tusche(im, torso)
# Runenlinien (Ganzkörper): Runen die Brustmitte hinunter, den Rücken entlang (Wirbelsäule) und beide Arme
im, d = neu()
runenreihe(d, uv(0.5, 0)[0] - 18, uv(0, 0.14)[1], 44, 8, start=0, dy=1.18, w=8)
runenreihe(d, uv(0.5, 0)[0] - 18, uv(0, 0.45)[1], 44, 9, start=3, dy=1.18, w=8, aufwaerts=True)
links = Image.new("L", (N, N), 0); dl = ImageDraw.Draw(links)
runenreihe(dl, uv(0.205, 0)[0], uv(0, 0.07)[1], 50, 7, start=1, dy=1.1, w=8)
ganz = ImageChops.add(ImageChops.multiply(weich(im, 1.6), torso), ImageChops.multiply(weich(ImageChops.add(links, links.transpose(Image.FLIP_LEFT_RIGHT)), 1.6), arme))
ergebnis["T_AshTattoo_RunenGanz_Body"] = ImageChops.multiply(ganz, tinte_k)
# Kriegsbemalung Körper: breite Waid-Streifen quer über die Brust und um beide Oberarme (zum Gesichts-Waidstreifen)
im, d = neu()
for v in (0.175, 0.225):
    d.line((uv(0.33, 0)[0], uv(0, v)[1], uv(0.67, 0)[0], uv(0, v + 0.012)[1]), fill=255, width=46)
for v in (0.12, 0.16):
    d.line((0, uv(0, v)[1], uv(0.37, 0)[0], uv(0, v)[1]), fill=255, width=40)
krieg = ImageChops.add(ImageChops.multiply(ImageChops.subtract(weich(im, 12), rausch_k.point(lambda v: v // 2)).point(lambda v: min(255, v * 2)), torso),
                       ImageChops.multiply(ImageChops.subtract(weich(ImageChops.add(im, im.transpose(Image.FLIP_LEFT_RIGHT)), 12), rausch_k.point(lambda v: v // 2)).point(lambda v: min(255, v * 2)), arme))
ergebnis["T_AshTattoo_Kriegsbemalung_Body"] = ImageChops.multiply(krieg, tinte_k)

# Gesicht, neu: Waidstreifen über die Augen, Bartrunen am Kiefer, Schläfenknoten
im, d = neu()
d.line((uv(0.17, 0)[0], uv(0, 0.36)[1], uv(0.83, 0)[0], uv(0, 0.36)[1]), fill=255, width=95)
def gemalt(im, r=14):
    # aufgetragene Farbe statt Balken: weich auslaufen lassen, Rauschen abziehen -> ausgefranste Ränder
    return ImageChops.subtract(weich(im, r), rausch.point(lambda v: v // 2)).point(lambda v: min(255, v * 2))
ergebnis["T_AshTattoo_Waid"] = ImageChops.multiply(gemalt(im), tinte)
im, d = neu()
for seite in (-1, 1):
    for k in range(4):
        t = k / 3
        x, y = uv(0.5 + seite * (0.20 + 0.06 * t), 0.66 - 0.10 * t)
        rune = RUNEN[(k * 3 + (seite > 0)) % len(RUNEN)]
        for (a, b) in rune:
            d.line((x + (a[0] - 0.5) * 30, y + (a[1] - 0.5) * 44, x + (b[0] - 0.5) * 30, y + (b[1] - 0.5) * 44), fill=255, width=7)
ergebnis["T_AshTattoo_Bartrunen"] = tusche(im)
im, d = neu()
for x in (0.22, 0.78):
    zopf(d, uv(x - 0.05, 0)[0], uv(x + 0.05, 0)[0], uv(0, 0.29)[1], 14, 34, 8)
ergebnis["T_AshTattoo_Schlaefen"] = tusche(im)

# Sommersprossen: Epics Bilder, Kanal mit dem meisten Inhalt, als eigene Graustufen-Masken (kein Plugin-Verweis zur Laufzeit)
from PIL import ImageStat
for quelle, name in (("freckles_1", "T_AshFreckles_Leicht"), ("freckles_3", "T_AshFreckles_Stark")):
    im = Image.open(f"{E}/{quelle}.png").convert("RGBA")
    # Epics Bild: weißer Grund, Punkte dunkel im G-Kanal -> invertieren (26.10.: R 248, G 168, B/A 255)
    g = im.split()[1]
    # 27.10. (S7even, Schmutz/Sommersprossen Stark: helle Flächen mit Kante am Hals): Epics Bild füllt alles außerhalb des Gesichts mit
    # groben grauen Randflächen (Kantenauffüllung); nur im Gesicht behalten und zum Hals hin auslaufen lassen
    nur_gesicht = ImageChops.multiply(ImageChops.invert(weich(gesicht, 12)), ImageChops.invert(weich(halsband.point(lambda v: 255 if v else 0), 24)))
    ergebnis[name] = ImageChops.multiply(g.point(lambda v: 255 - v).resize((N, N), Image.LANCZOS), nur_gesicht)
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
