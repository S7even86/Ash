"""Erzeugt die Heightmap für das neue Tal L_AshValley nach dem Lageplan (Spec docs/superpowers/specs/2026-10-04-neues-tal-design.md §3).
Läuft mit System-Python + numpy (nicht im Editor):  py -3 Tools/make_valley_heightmap.py [Ausgabeordner]
Ausgabe: L_AshValley_2041.r16 (16 bit, little endian, 2041 x 2041), Vorschau-PNG mit Lageplan, Prüfwerte an den Plan-Punkten.
Import in UE: Landschaft 2041 x 2041, Skalierung X/Y 100, Z 200 (= 1 Einheit 1/64 m), Lage (0, 0, 0) -> Mitte = Weltursprung.
Konvention wie in der Spec: +X = Norden, +Y = Osten, Meter. Bildspalte = UE-X, Bildzeile = UE-Y (so liest UE .r16)."""
import os
import struct
import sys
import zlib

import numpy as np

N = 2041                      # Punkte je Seite, 1 m Abstand
HALF = (N - 1) / 2            # 1020 m
Z_SCALE = 200                 # Landscape-Z-Skalierung in cm -> 1 Einheit = 200/128 cm
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "Ash", "Saved", "Valley")
rng = np.random.default_rng(4102026)

# Weltkoordinaten: Zeile r -> Y (Westen -> Osten), Spalte c -> X (Süden -> Norden)
ax = np.arange(N, dtype=np.float64) - HALF
X = np.broadcast_to(ax[None, :], (N, N))
Y = np.broadcast_to(ax[:, None], (N, N))


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def value_noise(cell, seed_off):
    """Glattes Rauschen -1..1 mit Zellgröße in Metern (bilinear mit Smoothstep)."""
    g = int(np.ceil((N - 1) / cell)) + 2
    grid = np.random.default_rng(4102026 + seed_off).uniform(-1, 1, (g, g))
    u = (np.arange(N) / cell)
    i0 = np.floor(u).astype(int)
    f = smooth(u - i0)
    a = grid[i0[:, None], i0[None, :]]
    b = grid[i0[:, None], i0[None, :] + 1]
    c = grid[i0[:, None] + 1, i0[None, :]]
    d = grid[i0[:, None] + 1, i0[None, :] + 1]
    fy, fx = f[:, None], f[None, :]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(cell, octaves, seed_off):
    out, amp, tot = np.zeros((N, N)), 1.0, 0.0
    for o in range(octaves):
        out += amp * value_noise(cell / (2 ** o), seed_off + o)
        tot += amp
        amp *= 0.5
    return out / tot


def px_to_world(px, py):
    """Skizzen-Pixel (Lageplan v2, 560 px = 2 km) -> (X, Y) in Metern."""
    return 1000 - (py - 30) / 0.28, (px - 60) / 0.28 - 1000


# ---------- 1. Talboden + Rauschen ----------
# leichtes Gefälle Nord -> Süd (Fluss fließt nach Süden), Westen hügeliger (Wildnis), Osten ruhiger
H = 0.004 * X
west = smooth((-Y - 100) / 500)                       # 0 im Osten, 1 tief im Westen
H += fbm(420, 4, 1) * (4.0 + 14.0 * west)            # große Wellen: Osten sanft, Westen kuppig
H += fbm(140, 3, 7) * (0.8 + 3.0 * west)
H += np.clip(fbm(500, 3, 9), 0, None) * 30 * west     # vereinzelte Kuppen in der Wildnis

# ---------- 2. Bergring ----------
edge_noise = fbm(300, 3, 20) * 70
d_edge = HALF - (np.abs(X) ** 5 + np.abs(Y) ** 5) ** 0.2 + edge_noise   # abgerundetes Quadrat, keine Eck-Kanten
rise = smooth((280 - d_edge) / 280)
peaks = 230 + fbm(220, 4, 30) * 90
H += (rise ** 1.6) * peaks + rise * fbm(60, 3, 40) * 12

# ---------- 3. Orte: Plateaus und Anhöhen ----------
def blob(cx, cy, r_flat, r_fall):
    d = np.hypot(X - cx, Y - cy)
    return 1 - smooth((d - r_flat) / r_fall)


def flatten(cx, cy, r_flat, r_fall, level=None):
    """Plateau auf die mittlere Umgebungshöhe legen, mindestens auf `level` (über dem Wasser)."""
    global H
    w = blob(cx, cy, r_flat, r_fall)
    ring = (w > 0.05) & (w < 0.95)
    lvl = float(H[ring].mean()) if ring.any() else float(H[int(cy + HALF), int(cx + HALF)])
    if level is not None:
        lvl = max(lvl, level)
    H = H * (1 - w) + lvl * w


def hill(cx, cy, height, r_top, r_fall):
    global H
    d = np.hypot(X - cx, Y - cy) * (1 + 0.25 * fbm(120, 2, int(cx) & 63))   # unregelmäßiger Rand
    w = 1 - smooth((d - r_top) / r_fall)
    top = height + float(0.004 * cx)
    H = np.maximum(H, H * (1 - w) + top * w)


PLACES = {  # Name: (X, Y) aus der Spec §3
    "Dorf": (571, 321), "Bruecke": (564, 157), "Wassermuehle": (321, 426), "Felder West": (339, -89),
    "Felder Sued": (-400, 107), "Banditenlager": (-521, -600), "Steg": (-593, -371), "Siedlung": (36, -614),
    "Kreaturenlager": (357, -757), "Ruine": (707, -607), "Start": (186, 607), "Teich": (-71, -482),
}
hill(*PLACES["Banditenlager"], 20, 38, 70)
hill(*PLACES["Ruine"], 40, 30, 90)
flatten(*PLACES["Dorf"], 95, 60, level=0.004 * 571 + 1.5)
flatten(*PLACES["Felder West"], 80, 50, level=0.004 * 339 + 0.8)
flatten(*PLACES["Felder Sued"], 85, 50, level=0.004 * -400 + 0.8)
flatten(*PLACES["Start"], 30, 40, level=0.004 * 186 + 1.0)
flatten(*PLACES["Wassermuehle"], 18, 20, level=0.004 * 321 + 0.6)

# ---------- 4. Fluss: S-Kurve aus dem Lageplan ----------
def bez(p0, p1, p2, p3, n):
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 3) * p0 + 3 * ((1 - t) ** 2) * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3


segs = [((300, 30), (300, 150), (470, 160), (462, 260)),
        ((462, 260), (455, 350), (225, 330), (222, 430)),
        ((222, 430), (220, 520), (340, 530), (345, 590))]
pts = []
for s in segs:
    w = [np.array(px_to_world(*p)) for p in s]
    pts.append(bez(*w, 700))
river = np.vstack(pts)
# über den Kartenrand hinaus verlängern, damit die Schlucht am Rand offen ist
d0, d1 = river[0] - river[1], river[-1] - river[-2]
river = np.vstack([river[0] + d0 / np.linalg.norm(d0) * np.arange(80, 0, -2)[:, None], river,
                   river[-1] + d1 / np.linalg.norm(d1) * np.arange(2, 82, 2)[:, None]])
along = np.cumsum(np.r_[0, np.hypot(*np.diff(river, axis=0).T)])
along /= along[-1]

dist = np.full((N, N), 1e9)
tpar = np.zeros((N, N))
R = 160
for (rx, ry), tv in zip(river[::2], along[::2]):
    c, r = int(round(rx + HALF)), int(round(ry + HALF))
    c0, c1, r0, r1 = max(c - R, 0), min(c + R + 1, N), max(r - R, 0), min(r + R + 1, N)
    if c0 >= c1 or r0 >= r1:
        continue
    dd = np.hypot(X[r0:r1, c0:c1] - rx, Y[r0:r1, c0:c1] - ry)
    m = dd < dist[r0:r1, c0:c1]
    dist[r0:r1, c0:c1][m] = dd[m]
    tpar[r0:r1, c0:c1][m] = tv

water = 4.5 - 9.0 * tpar                     # Wasserspiegel: Nord +4,5 m -> Süd -4,5 m
half_w = 6.0 + fbm(400, 2, 50) * 1.5          # halbe Breite 4,5..7,5 m -> 9..15 m breit
bank = water + 0.6                            # Uferkante knapp über dem Wasser
# Talaue: um den Fluss herum auf Ufer-Niveau setzen (hebt Senken über das Wasser, öffnet die Schluchten am Kartenrand)
aue_ziel = bank + 0.5 + (dist - half_w).clip(0) * 0.03
aue = 1 - smooth((dist - 30) / 110)
H = H * (1 - aue) + aue_ziel * aue
# Rinne: 2,5 m unter Wasserspiegel, Böschung 6 m
bed = water - 2.5
chan = 1 - smooth((dist - half_w) / 6.0)
H = H * (1 - chan) + np.minimum(H, bed + (dist / half_w) ** 2 * 1.2) * chan

# ---------- 5. Teich ----------
tx, ty = PLACES["Teich"]
dt = np.hypot((X - tx) / 25, (Y - ty) / 17)
lvl = float(H[int(ty + HALF), int(tx + HALF)])
H = np.where(dt < 1.6, np.minimum(H, lvl - 2.2 * (1 - smooth(dt - 0.6))), H)

# ---------- Ausgabe ----------
os.makedirs(OUT, exist_ok=True)
vals = np.clip(np.round(32768 + H * 100 * 128 / Z_SCALE), 0, 65535).astype("<u2")
vals.tofile(os.path.join(OUT, "L_AshValley_2041.r16"))
np.save(os.path.join(OUT, "L_AshValley_2041_m.npy"), H.astype(np.float32))


def png(path, rgb):
    h, w, _ = rgb.shape
    raw = b"".join(b"\x00" + rgb[i].tobytes() for i in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


# Vorschau: Norden oben, Osten rechts (Bildzeile = -X, Bildspalte = +Y), 1020 px
S = 2
Hs = H[::S, ::S].T[::-1, :]
gy, gx = np.gradient(Hs, S)
gx3, gy3 = gx * 4, gy * 4                                  # Relief für die Vorschau überhöht
shade = np.clip(0.55 + (-gx3 * 0.7 + gy3 * 0.7) / np.sqrt(gx3 ** 2 + gy3 ** 2 + 1) * 0.6, 0, 1)
hn = np.clip((Hs + 10) / 300, 0, 1)
base = np.stack([0.55 + 0.35 * hn, 0.65 + 0.15 * hn, 0.40 + 0.40 * hn], -1)
img = base * shade[..., None]
wet = (dist[::S, ::S].T[::-1, :] < half_w[::S, ::S].T[::-1, :]) | ((dt[::S, ::S].T[::-1, :] < 1.0))
img[wet] = [0.22, 0.54, 0.87]
rgb = (img * 255).astype(np.uint8)
for name, (px_, py_) in PLACES.items():
    r, c = int((HALF - px_) / S), int((py_ + HALF) / S)
    rgb[max(r - 4, 0):r + 5, max(c - 4, 0):c + 5] = [200, 30, 30]
# Spielbereich (gestrichelt)
x_min, x_max, y_min, y_max = -950, 836, -821, 829
r0, r1, c0, c1 = int((HALF - x_max) / S), int((HALF - x_min) / S), int((y_min + HALF) / S), int((y_max + HALF) / S)
for k in range(c0, c1, 8):
    rgb[r0, k:k + 4] = rgb[r1, k:k + 4] = [20, 20, 20]
for k in range(r0, r1, 8):
    rgb[k:k + 4, c0] = rgb[k:k + 4, c1] = [20, 20, 20]
png(os.path.join(OUT, "L_AshValley_2041_vorschau.png"), rgb)

# ---------- Prüfwerte ----------
gyw, gxw = np.gradient(H)
slope = np.degrees(np.arctan(np.hypot(gxw, gyw)))
print(f"Hoehe min/max: {H.min():.1f} / {H.max():.1f} m | Datei: {os.path.abspath(OUT)}")
for name, (px_, py_) in PLACES.items():
    r, c = int(py_ + HALF), int(px_ + HALF)
    win = slope[r - 10:r + 11, c - 10:c + 11]
    print(f"{name:15} Hoehe {H[r, c]:7.1f} m  Neigung max (20 m) {win.max():5.1f} Grad  Fluss-Abstand {min(dist[r, c], 999):4.0f} m")
inside = (dist < half_w * 0.5)
outer = (dist > half_w + 6) & (dist < half_w + 12)
print(f"Flussrinne: Sohle Mittel {np.mean(H[inside] - water[inside]):.2f} m unter Wasser, Ufer Mittel {np.mean(H[outer] - water[outer]):.2f} m ueber Wasser")
