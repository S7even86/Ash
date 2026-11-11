# Scharfe Textur für den legendären Bogen auf der Hunyuan3D-Form, nach dem Konzeptbild (S7even 21.10.: „bau ihn so wie auf dem Bild“).
# Längs-UV aus legend_uv.py: u = Lage entlang des Bogens (0 = Spitze unten, 1 = Spitze oben), v = Winkel um den Querschnitt
# (0,5 = Rücken, 0,25/0,75 = Seitenflächen, 0/1 = Bauch zur Sehne). Zonen in |z| (m vom Bogenmittelpunkt, Gesamtlänge LAENGE):
# Leder (kreuzende Riemen) | Bronzeband schräg mit Nieten | Holz, fast schwarz, feine Maserung, Fischgrät-Gravur + Raute auf beiden Seiten |
# Schnurwicklung | Bronzezwinge mit Nieten | Knochenklaue elfenbein-gold.  Maße: 4096 px auf 199 cm = 20,5 px/cm.
# Aufruf: python Tools/blender/legend_textur2.py <aus.png> [breite=4096] [hoehe=1024]
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

aus = sys.argv[1]
W = int(sys.argv[2]) if len(sys.argv) > 2 else 4096
H = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
LAENGE = 1.994                      # Hunyuan-Form (z von -1,0 bis 0,994), Mitte bei -0,003
MITTE = -0.003
LEDER, BRONZE_G = 0.098, 0.128      # |z|: Leder bis, Griff-Bronze bis
SCHNUR, BRONZE_S, KNOCHEN = 0.845, 0.857, 0.885   # |z|: Schnurwicklung ab, Bronzezwinge ab, Knochen ab
rng = np.random.default_rng(7)


def u_von_z(z):
    return (z + 1.0) / LAENGE


def rauschen(w, h, zx, zy):
    """Wertrauschen: Zufallsgitter (w/zx × h/zy Zellen), weich auf w×h; Werte -1..1; umlaufend in v."""
    gw, gh = max(2, int(w / zx) + 2), max(2, int(h / zy) + 2)
    g = rng.uniform(-1, 1, (gh, gw))
    g[-1] = g[0]
    ys = np.linspace(0, gh - 1.001, h)
    xs = np.linspace(0, gw - 1.001, w)
    y0 = ys.astype(int)
    x0 = xs.astype(int)
    fy = (ys - y0)[:, None]
    fx = (xs - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    return (g[y0][:, x0] * (1 - fy) * (1 - fx) + g[y0][:, x0 + 1] * (1 - fy) * fx
            + g[y0 + 1][:, x0] * fy * (1 - fx) + g[y0 + 1][:, x0 + 1] * fy * fx)


X = np.linspace(0, LAENGE, W, endpoint=False) - 1.0       # z je Spalte
V = np.linspace(0, 1, H, endpoint=False)[:, None]          # v je Zeile
A = np.broadcast_to(np.abs(X - MITTE)[None, :], (H, W))
SCHRAEG = 0.005 * np.sin(2 * np.pi * V)                   # Bänder schräg gewickelt (±5 mm je nach Winkel)
AS = A - SCHRAEG

# ---- Holz: dunkelbraun mit vielen hellen, silbrig-braunen Maserstreifen (altes Holz), feine Risse, Patina; Rücken/Bauch abgegriffen
maser = rauschen(W, H, 260, 3) * 0.5 + rauschen(W, H, 90, 7) * 0.3 + rauschen(W, H, 500, 160) * 0.3
k = 1.0 + 0.45 * maser + rng.uniform(-0.05, 0.05, (H, W))
streif = np.clip((rauschen(W, H, 320, 2.5) * 0.7 + rauschen(W, H, 120, 4) * 0.3 - 0.35) / 0.5, 0, 1)   # helle Streifen (~25 % der Fläche)
riss = (rauschen(W, H, 420, 2.2) > 0.78).astype(float)                                                   # dunkle feine Risse
patina = rauschen(W, H, 700, 250) * 0.12
kante = np.maximum(0.0, np.cos(V * 2 * np.pi)) ** 6 * 0.35 + np.maximum(0.0, -np.cos(V * 2 * np.pi)) ** 6 * 0.2   # Rücken/Bauch heller abgegriffen
kh = k * (1.0 + patina) * (1.0 - 0.45 * riss)
holz = np.stack([56 * kh + 48 * streif + 44 * kante, 43 * kh + 40 * streif + 38 * kante, 32 * kh + 30 * streif + 32 * kante], -1)

# ---- Leder: zwei kreuzende Riemenfamilien, 1,4 cm breit, dunkle Kanten, matter Glanz in der Riemenmitte
zcm = (X[None, :] + 1.0) * 100
b1 = (zcm / 1.4 + V * 2.0) % 1.0
b2 = (zcm / 1.4 - V * 2.0 + 0.5) % 1.0
oben = (np.floor(zcm / 2.8) % 2) == 0                     # abwechselnd liegt die eine Familie oben
b = np.where(oben, b1, b2)
rk = np.where((b > 0.12) & (b < 0.88), 1.0, 0.3) * (0.7 + 0.6 * np.abs(np.sin(b * np.pi)))
rk = rk * (1.0 + rng.uniform(-0.07, 0.07, (H, W)) + 0.15 * rauschen(W, H, 30, 30))
leder = np.stack([46 * rk, 35 * rk, 27 * rk], -1)

# ---- Bronze: dunkel, mit helleren Schlieren, dunkler Kante an den Bandrändern
kb = 1.0 + 0.25 * rauschen(W, H, 5, 60) + 0.15 * rauschen(W, H, 40, 10) + rng.uniform(-0.06, 0.06, (H, W))
bronze = np.stack([118 * kb, 86 * kb, 44 * kb], -1)
# ---- Schnurwicklung (dunkle Kordel, Rillen quer)
ks = 0.75 + 0.35 * np.abs(np.sin(zcm / 0.25 * np.pi))
schnur = np.stack([40 * ks, 32 * ks, 24 * ks], -1)
# ---- Knochen: an der Basis dunkel-honig, zur Spitze elfenbein, feine Streifen längs
t = np.clip((A - KNOCHEN) / (LAENGE / 2 - KNOCHEN), 0, 1)
kk = 0.62 + 0.42 * t + 0.07 * rauschen(W, H, 150, 8) + rng.uniform(-0.03, 0.03, (H, W))
knochen = np.stack([206 * kk, 184 * kk, 140 * kk + 25 * t], -1)

LEDER_BIS = LEDER + 0.012                                  # Leder reicht bis unter den Riemen, darüber Holz
farbe = np.where((A < LEDER_BIS)[..., None], leder,
        np.where((A < SCHNUR)[..., None], holz,
        np.where((AS < BRONZE_S)[..., None], schnur,
        np.where((AS < KNOCHEN)[..., None], bronze, knochen))))
# Griffbänder wie im Konzept: 2 cm breiter Bronzeriemen, schräg um den Griff gewickelt (Steigung 2,5 cm je Umlauf), das Ende überlappt
# auf der Seitenfläche (v 0,25); gehämmert, helle Ziselierkante, dunkler Schatten unter der unteren Riemenkante
PITCH, RIEMEN = 0.025, 0.010
haemmer = 1.0 + 0.22 * rauschen(W, H, 7, 7) + 0.12 * rauschen(W, H, 30, 30) + rng.uniform(-0.05, 0.05, (H, W))
riemen_farbe = np.stack([124 * haemmer, 90 * haemmer, 46 * haemmer], -1)
kante_farbe = np.stack([200 * haemmer, 164 * haemmer, 98 * haemmer], -1)
Z = np.broadcast_to(X[None, :], (H, W))
for s_ in (-1, 1):
    z0 = MITTE + s_ * LEDER_BIS
    helix = z0 + PITCH * (((V - 0.25) % 1.0) - 0.5)
    dz = Z - helix
    weich = 0.0006                                            # Übergang ~1 px, gegen Treppen
    m_riemen = np.clip((RIEMEN - np.abs(dz)) / weich, 0, 1)[..., None]
    m_kante = np.clip((0.0012 - np.abs(np.abs(dz) - RIEMEN + 0.0012)) / weich, 0, 1)[..., None] * m_riemen
    m_schatten = (np.clip((-RIEMEN - dz) / weich, 0, 1) * np.clip((dz + RIEMEN + 0.003) / weich, 0, 1))[..., None]
    farbe = farbe * (1 - 0.65 * m_schatten)
    farbe = farbe * (1 - m_riemen) + riemen_farbe * m_riemen
    farbe = farbe * (1 - m_kante) + kante_farbe * m_kante
# dunkle Kanten an den geraden Bändern (1,5 mm)
for g in (BRONZE_S, KNOCHEN):
    farbe = np.where((np.abs(AS - g) < 0.0015)[..., None], farbe * 0.45, farbe)
farbe = np.where((np.abs(A - SCHNUR) < 0.0015)[..., None], farbe * 0.45, farbe)
img = Image.fromarray(np.clip(farbe, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(0.4))
# Gravur und Nieten in doppelter Auflösung zeichnen und am Ende herunterrechnen (Kantenglättung)
W0, H0 = W, H
W, H = 2 * W, 2 * H
img = img.resize((W, H), Image.LANCZOS)
d = ImageDraw.Draw(img)
PX = W / LAENGE / 100          # Pixel je cm längs


def xz(z):
    return u_von_z(z) * W


# ---- Gravur (matte Goldlinien, dünner dunkler Schatten) auf beiden Seitenflächen
GOLD = (158, 126, 72)
GOLD_H = (196, 162, 96)
SCHATTEN = (14, 10, 7)
STRICH = max(2, int(0.12 * PX))     # 1,2 mm


def linie(p, q, farbe=GOLD, breite=STRICH):
    d.line([p, q], fill=SCHATTEN, width=breite + 2)
    d.line([(p[0] + 1, p[1] + 1), (q[0] + 1, q[1] + 1)], fill=farbe, width=breite)


def gravur_arm(s, vm):
    """Fischgrät: Mittellinie über den ganzen Wurfarm, Äste auf den inneren 60 %, Raute mit Punkt in der Armmitte, zwei Marken außen."""
    z0, z1 = MITTE + s * (LEDER + 0.04), MITTE + s * (SCHNUR - 0.015)
    linie((xz(z0), vm * H), (xz(z1), vm * H))
    halb = 0.09                                   # halbe Astbreite in v (~0,85 cm)
    ast = 0.018                                   # Astlänge längs (m)
    zr = MITTE + s * 0.50                         # Raute
    z = MITTE + s * (LEDER + 0.065)
    while abs(z - MITTE) < 0.80:
        if abs(abs(z - MITTE) - 0.50) > 0.04:     # Platz für die Raute lassen
            for r in (-1, 1):
                linie((xz(z), vm * H), (xz(z + s * ast), (vm + r * halb) * H))
        z += s * 0.021
    # Raute mit Punkt
    rz, rv = 0.028, 0.075
    eck = [(xz(zr - rz), vm * H), (xz(zr), (vm - rv) * H), (xz(zr + rz), vm * H), (xz(zr), (vm + rv) * H)]
    for i in range(4):
        linie(eck[i], eck[(i + 1) % 4], GOLD_H)
    d.ellipse([xz(zr) - 8, vm * H - 8, xz(zr) + 8, vm * H + 8], fill=GOLD_H)
    # kleine Marken auf dem äußeren Arm
    for zm in (0.70, 0.76):
        zq = MITTE + s * zm
        linie((xz(zq - 0.008), (vm - 0.04) * H), (xz(zq + 0.008), (vm + 0.04) * H))
        linie((xz(zq - 0.008), (vm + 0.04) * H), (xz(zq + 0.008), (vm - 0.04) * H))


for s in (-1, 1):
    for vm in (0.25, 0.75):
        gravur_arm(s, vm)
    # Nieten: drei auf jedem Griffriemen (auf der Helix), ein Kranz auf der Spitzenzwinge
    def niete(x, y, r):
        d.ellipse([x - r - 1, y - r + 1, x + r + 1, y + r + 3], fill=SCHATTEN)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 112, 60))
        d.ellipse([x - r * 0.4, y - r * 0.5, x + r * 0.2, y], fill=GOLD_H)
    z0 = MITTE + s * (LEDER + 0.012)
    for v in (0.25, 0.6, 0.9):
        niete(xz(z0 + 0.025 * (((v - 0.25) % 1.0) - 0.5)), v * H, 0.1 * PX)
    zb = MITTE + s * (BRONZE_S + KNOCHEN) / 2
    for i in range(8):
        v = (i + 0.5) / 8
        niete(xz(zb + 0.005 * math.sin(2 * math.pi * v)), v * H, 0.08 * PX)

img = img.resize((W0, H0), Image.LANCZOS)
img.save(aus)
print("TEXTUR2 geschrieben", aus, img.size)
