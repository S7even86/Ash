"""Vorschlag Ressourcen und Wald fürs Brushify-Tal (05.10. abends, S7even: Vorschlag, gesetzt wird noch nichts – die Ressourcen
bestimmt S7even). Offline (Engine-Python, kein Editor) aus:
  Ash/Saved/Valley/heightgrid.json (Original-Gelände 8 m), water_geo.json (Fluss/Seen), feste Orte (Start, Lager, Ruine).
Regeln je 8-m-Zelle: Hangneigung, Höhe, Abstand zum Wasser, Abstand zu den Orten, Hangrichtung (Nordhang = Moos).
Schreibt docs/tests/bilder/brushify_tal_wald_vorschlag.png, brushify_tal_ressourcen_vorschlag.png und
Ash/Saved/Valley/nature_plan.json (Zählungen, Waldzellen, Ressourcen-Stellen für place_valley_nature.py).
Aufruf: "<UE>/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/plan_valley_nature.py"""
import json
import math
import random
import struct
import zlib

V = "G:/Game/Ash/Saved/Valley/"
g = json.load(open(V + "heightgrid.json"))
H, N, S = g["h"], g["n"], g["step"]
wg = json.load(open(V + "water_geo.json"))
START, CAMP, RUIN = (1322, 1147), (1412, 821), (1561, 634)
rnd = random.Random(51026)


def h(i, j):
    i, j = min(N - 1, max(0, i)), min(N - 1, max(0, j))
    return H[i][j] if H[i][j] is not None else 0.0


def inside(poly, x, y):
    c = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
    return c


# Abstand zum Wasser je Zelle (Fluss-Punkte alle 10 m, Seen als Polygone)
water_pts = [tuple(p) for p in wg["fluss"]] + [tuple(p) for poly in wg["seen"].values() for p in poly]
dist_w = [[1e9] * N for _ in range(N)]
is_water = [[False] * N for _ in range(N)]
for i in range(N):
    for j in range(N):
        x, y = (i + .5) * S, (j + .5) * S
        if any(inside(poly, x, y) for poly in wg["seen"].values()):
            is_water[i][j] = True
            dist_w[i][j] = 0
            continue
        d = min(math.hypot(x - px, y - py) for px, py in water_pts) if water_pts else 1e9
        if d < 8:
            is_water[i][j] = True
        dist_w[i][j] = d


def slope(i, j):
    dx = (h(i + 1, j) - h(i - 1, j)) / (2 * S)
    dy = (h(i, j + 1) - h(i, j - 1)) / (2 * S)
    return math.degrees(math.atan(math.hypot(dx, dy))), dx, dy


def noise(i, j, scale=6.0):
    """billiges Wert-Rauschen für Waldränder/Lichtungen"""
    def v(a, b):
        return (math.sin(a * 12.9898 + b * 78.233) * 43758.5453) % 1.0
    a, b = i / scale, j / scale
    ia, ib = int(a), int(b)
    fa, fb = a - ia, b - ib
    top = v(ia, ib) * (1 - fa) + v(ia + 1, ib) * fa
    bot = v(ia, ib + 1) * (1 - fa) + v(ia + 1, ib + 1) * fa
    return top * (1 - fb) + bot * fb


def dpoi(x, y):
    return min(math.hypot(x - START[0], y - START[1]) - 60, math.hypot(x - CAMP[0], y - CAMP[1]) - 140, math.hypot(x - RUIN[0], y - RUIN[1]) - 30)


# --- Wald: 0 frei, 1 Laubwald, 2 Mischwald, 3 Nadelwald
forest = [[0] * N for _ in range(N)]
for i in range(N):
    for j in range(N):
        x, y = (i + .5) * S, (j + .5) * S
        sl, _, _ = slope(i, j)
        hh = h(i, j)
        if is_water[i][j] or dist_w[i][j] < 14 or dpoi(x, y) < 0 or sl > 40:
            continue
        n_ = noise(i, j)
        if hh < 15 and math.hypot(x - START[0], y - START[1]) < 320:   # Talboden am Start: Wiesen und Felder
            continue
        if n_ < 0.33:                                                # Lichtungen
            continue
        if sl > 18 or hh > 70:
            forest[i][j] = 3
        elif sl > 10 or hh > 40:
            forest[i][j] = 2
        else:
            forest[i][j] = 1

# --- Ressourcen-Punkte
res = {k: [] for k in ("Schilf", "Lehm", "Gras", "Busch", "Beeren", "Schafgarbe", "Brennnessel", "Moos", "Stein", "Kupfer", "Eisen")}
for i in range(1, N - 1):
    for j in range(1, N - 1):
        x, y = (i + .5) * S, (j + .5) * S
        if is_water[i][j]:
            continue
        sl, dx, dy = slope(i, j)
        hh, dw, f = h(i, j), dist_w[i][j], forest[i][j]
        edge = f and any(forest[a][b] == 0 for a in (i - 1, i + 1) for b in (j - 1, j + 1))
        r = rnd.random()
        if dw < 14 and sl < 15 and r < 0.35:
            res["Schilf"].append((x, y))
        elif dw < 30 and hh < 12 and sl < 10 and r < 0.04:
            res["Lehm"].append((x, y))
        elif f == 0 and sl < 12 and dw > 16 and dpoi(x, y) > 0 and r < 0.06:
            res["Gras"].append((x, y))
        elif f == 0 and sl < 12 and dw > 16 and dpoi(x, y) > 0 and r < 0.08:
            res["Schafgarbe"].append((x, y))
        elif edge and r < 0.10:
            res["Busch" if r < 0.08 else "Beeren"].append((x, y))
        elif f and dx > 0.15 and r < 0.03:                               # Nordhang (Gelände fällt nach Norden ab) im Wald
            res["Moos"].append((x, y))
        elif 0 < dpoi(x, y) < 80 and r < 0.05:
            res["Brennnessel"].append((x, y))
        elif sl > 28:
            dstart = math.hypot(x - START[0], y - START[1])
            if r < 0.004:
                res["Kupfer" if dstart < 700 else ("Eisen" if dstart > 900 else "Stein")].append((x, y))
            elif r < 0.02:
                res["Stein"].append((x, y))
        elif 18 < sl <= 28 and r < 0.006:
            res["Stein"].append((x, y))

# --- Bilder (Norden oben, Osten rechts; 3 px je Zelle)
SC = 3
W_ = N * SC


def base():
    img = [[(0, 0, 0)] * W_ for _ in range(W_)]
    for i in range(N):
        for j in range(N):
            hh = h(i, j)
            shade = max(0.4, min(1.0, 0.78 + 0.05 * ((h(i + 1, j) - hh) - (h(i, j + 1) - hh))))
            g_ = min(1.0, hh / 140)
            col = (int((150 + 70 * g_) * shade), int((150 + 60 * g_) * shade), int((135 + 75 * g_) * shade))
            if is_water[i][j]:
                col = (60, 120, 200)
            for a in range(SC):
                for b in range(SC):
                    img[(N - 1 - i) * SC + a][j * SC + b] = col
    return img


def dot(img, x, y, col, rad):
    cx, cy = (N - x / S) * SC, y / S * SC
    for a in range(int(cx - rad), int(cx + rad) + 1):
        for b in range(int(cy - rad), int(cy + rad) + 1):
            if 0 <= a < W_ and 0 <= b < W_ and math.hypot(a - cx, b - cy) <= rad:
                img[a][b] = col


def save(img, path):
    raw = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in img)
    png = b"\x89PNG\r\n\x1a\n"
    for tag, data in ((b"IHDR", struct.pack(">IIBBBBB", W_, W_, 8, 2, 0, 0, 0)), (b"IDAT", zlib.compress(raw, 9)), (b"IEND", b"")):
        png += struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    open(path, "wb").write(png)


FCOL = {1: (120, 185, 70), 2: (70, 140, 60), 3: (30, 85, 45)}
img = base()
for i in range(N):
    for j in range(N):
        if forest[i][j]:
            c = FCOL[forest[i][j]]
            for a in range(SC):
                for b in range(SC):
                    if (a + b) % 2 == 0:
                        img[(N - 1 - i) * SC + a][j * SC + b] = c
for p, c in ((START, (255, 255, 255)), (CAMP, (220, 40, 40)), (RUIN, (230, 200, 40))):
    dot(img, p[0], p[1], (0, 0, 0), 9)
    dot(img, p[0], p[1], c, 7)
save(img, "G:/Game/docs/tests/bilder/brushify_tal_wald_vorschlag.png")

RCOL = {"Schilf": (40, 220, 220), "Lehm": (170, 100, 50), "Gras": (200, 230, 90), "Schafgarbe": (255, 255, 255), "Busch": (40, 120, 40),
        "Beeren": (200, 40, 160), "Moos": (90, 160, 90), "Brennnessel": (140, 200, 40), "Stein": (130, 130, 130), "Kupfer": (230, 120, 40),
        "Eisen": (150, 60, 50)}
img = base()
for k in ("Gras", "Schafgarbe", "Busch", "Beeren", "Moos", "Brennnessel", "Lehm", "Schilf", "Stein", "Kupfer", "Eisen"):
    big = 4 if k in ("Kupfer", "Eisen", "Stein", "Lehm") else 2
    for x, y in res[k]:
        if k in ("Kupfer", "Eisen"):
            dot(img, x, y, (0, 0, 0), big + 1)
        dot(img, x, y, RCOL[k], big)
for p, c in ((START, (255, 255, 255)), (CAMP, (220, 40, 40)), (RUIN, (230, 200, 40))):
    dot(img, p[0], p[1], (0, 0, 0), 9)
    dot(img, p[0], p[1], c, 7)
save(img, "G:/Game/docs/tests/bilder/brushify_tal_ressourcen_vorschlag.png")

cells = sum(1 for i in range(N) for j in range(N) if forest[i][j])
counts = {k: len(v) for k, v in res.items()}
area = {n_: sum(1 for i in range(N) for j in range(N) if forest[i][j] == n_) * S * S / 10000 for n_ in (1, 2, 3)}
# Einzelheiten für Tools/place_valley_nature.py: Waldzellen [x_m, y_m, Art 1-3] (Zellmitte) und Ressourcen-Stellen [x_m, y_m]
cells_out = [[round((i + .5) * S, 1), round((j + .5) * S, 1), forest[i][j]] for i in range(N) for j in range(N) if forest[i][j]]
json.dump({"wald_ha": area, "ressourcen": counts, "zelle_m": S, "waldzellen": cells_out,
           "stellen": {k: [[round(x, 1), round(y, 1)] for x, y in v] for k, v in res.items()}},
          open(V + "nature_plan.json", "w"))
print("Wald ha (Laub/Misch/Nadel):", {k: round(v) for k, v in area.items()}, "von", round(N * N * S * S / 10000), "ha")
print("Ressourcen-Stellen:", counts)
