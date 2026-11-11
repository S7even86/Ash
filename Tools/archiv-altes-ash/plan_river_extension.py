"""Fluss bis zum Kartenrand verlängern: Weg planen (05.10., S7even: "kannst du den Fluss bis zum Ende der Karte realistisch ziehen?").
Offline (Engine-Python, kein Editor). Sucht vom letzten Flusspunkt den günstigsten Weg zum Kartenrand über das saubere
Höhenraster (Tools/valley_heightgrid.py): tief liegendes Gelände ist billig, Anstiege teuer, Gebäude/Ruinen/Mühlen werden
umgangen, der bestehende Fluss wird nicht wieder berührt. Der Weg wird geglättet und alle ~50 m ein Spline-Punkt gesetzt.
Schreibt Ash/Saved/Valley/river_extension.json: {"punkte": [[x m, y m, Boden m], ...], "kosten": ..., "rand": ...}.
Aufruf: "<UE>/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/plan_river_extension.py"""
import heapq
import json
import math

V = "G:/Game/Ash/Saved/Valley/"
g = json.load(open(V + "heightgrid.json"))
STEP, N, H = g["step"], g["n"], g["h"]
riv = json.load(open(V + "river_user.json"))
pts = riv["punkte"]                      # [s, x, y, z, breite, tiefe]
sx, sy = pts[-1][1], pts[-1][2]
px, py = pts[-2][1], pts[-2][2]
survey = json.load(open(V + "survey.json"))
AVOID = [(o[0], o[1]) for grp in ("Haus", "Festung", "Muehle", "Ruine", "Bruecke") for o in survey["objekte"].get(grp, [])]


def cell(x, y):
    return min(N - 1, max(0, int(x / STEP))), min(N - 1, max(0, int(y / STEP)))


def h(i, j):
    v = H[i][j]
    return 999.0 if v is None else v


# Strafe: Gebäude (30 m) und der bestehende Fluss (40 m, außer am Startpunkt)
penalty = [[0.0] * N for _ in range(N)]
for ox, oy in AVOID:
    ci, cj = cell(ox, oy)
    for i in range(ci - 4, ci + 5):
        for j in range(cj - 4, cj + 5):
            if 0 <= i < N and 0 <= j < N and math.hypot((i + .5) * STEP - ox, (j + .5) * STEP - oy) < 30:
                penalty[i][j] = 1e6
for _, x, y, *_ in riv["samples"]:
    if math.hypot(x - sx, y - sy) < 60:
        continue
    ci, cj = cell(x, y)
    for i in range(ci - 5, ci + 6):
        for j in range(cj - 5, cj + 6):
            if 0 <= i < N and 0 <= j < N and math.hypot((i + .5) * STEP - x, (j + .5) * STEP - y) < 40:
                penalty[i][j] = 1e6

# Kosten je Schritt: Länge * (1 + 0,06 * Höhe) + 25 * Anstieg; Rückwärts zur alten Flussrichtung verboten (erste 60 m)
dirx, diry = sx - px, sy - py
start = cell(sx, sy)
dist = {start: 0.0}
prev = {}
pq = [(0.0, start)]
end = None
while pq:
    c, (i, j) = heapq.heappop(pq)
    if c > dist.get((i, j), 1e18):
        continue
    if i in (0, N - 1) or j in (0, N - 1):
        end = (i, j)
        break
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            if not di and not dj:
                continue
            ni, nj = i + di, j + dj
            if not (0 <= ni < N and 0 <= nj < N):
                continue
            x, y = (ni + .5) * STEP, (nj + .5) * STEP
            if math.hypot(x - sx, y - sy) < 60 and (x - sx) * dirx + (y - sy) * diry < 0:
                continue
            step = STEP * math.hypot(di, dj)
            dh = h(ni, nj) - h(i, j)
            nc = c + step * (1 + 0.06 * h(ni, nj)) + 25 * max(0.0, dh) + penalty[ni][nj]
            if nc < dist.get((ni, nj), 1e18):
                dist[(ni, nj)] = nc
                prev[(ni, nj)] = (i, j)
                heapq.heappush(pq, (nc, (ni, nj)))
if end is None:
    raise SystemExit("kein Weg zum Rand gefunden")
path = [end]
while path[-1] != start:
    path.append(prev[path[-1]])
path.reverse()
line = [(sx, sy)] + [((i + .5) * STEP, (j + .5) * STEP) for i, j in path[1:]]
# Randpunkt genau auf die Kartenkante (plus 1 m darüber hinaus, damit der Fluss sichtbar aus der Karte läuft)
ei, ej = end
lx, ly = line[-1]
line[-1] = (-1.0 if ei == 0 else N * STEP + 1 if ei == N - 1 else lx, -1.0 if ej == 0 else N * STEP + 1 if ej == N - 1 else ly)
# glätten (Chaikin, 3 Durchgänge; Start und Ende bleiben)
for _ in range(3):
    nl = [line[0]]
    for a, b in zip(line, line[1:]):
        nl += [(.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]), (.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1])]
    nl.append(line[-1])
    line = nl
# alle ~50 m ein Punkt (ohne den Startpunkt, der ist schon der letzte Flusspunkt)
out, acc = [], 0.0
for a, b in zip(line, line[1:]):
    acc += math.hypot(b[0] - a[0], b[1] - a[1])
    if acc >= 50:
        out.append(b)
        acc = 0.0
if out and math.hypot(out[-1][0] - line[-1][0], out[-1][1] - line[-1][1]) < 25:
    out.pop()
out.append(line[-1])
res = [[round(x, 1), round(y, 1), h(*cell(x, y))] for x, y in out]
length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip([(sx, sy)] + out, out))
edge = "Sued (X=0)" if ei == 0 else "Nord" if ei == N - 1 else "West (Y=0)" if ej == 0 else "Ost"
json.dump({"punkte": res, "laenge": round(length), "rand": edge}, open(V + "river_extension.json", "w"), indent=1)
print(f"Verlaengerung {length:.0f} m bis {edge}, {len(res)} Punkte; Boden " + " ".join(f"{p[2]:.0f}" for p in res))
print("max Boden", max(p[2] for p in res), "Rand bei", res[-1][:2])
