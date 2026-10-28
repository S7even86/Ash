# Kleidung 27.10.: Ausblend-Maske aus einem umgebundenen Kleidungsstück (Tools/blender/kleidung_umbinden.py) statt aus Knochen-Bereichen.
# Haut wird schwarz (= ausgeblendet), wo das Stück sie wirklich bedeckt: Strahl von der Haut entlang der Normalen trifft das Stück
# innerhalb von 8 cm, oder das Stück liegt näher als 8 mm. Löcher schließen, danach zwei Ringe Rand weg (Maskenkante liegt sicher unter dem Stoff –
# Lehre Bruche 27.10.: Kante deutlich unter der Stoffkante). Grund: die Bereichsmasken hätten am V-Ausschnitt des Hemds aus Teil 650
# ein Loch in die Brust geschnitten und an der Wadenhose die Unterschenkel weggenommen.
# Aufruf: blender -b -P Tools/blender/kleidung_maske_aus_stueck.py -- <stueck.fbx> <aus.png> [groesse=1024] [ringe=2]
import math
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1:]
# haende (28.10.): ganze Hände samt Fingern ausblenden (Haut mit Hand-/Fingergewicht >= 0,5) – fertige Handschuhe stehen in ihrer eigenen
# Fingerhaltung, der Abstandstest fand die Finger nicht, die Haut stach durch
# knochen=a,b (28.10.): zusätzlich Haut mit diesem Knochengewicht >= 0,5 ausblenden (Namensanfang, z. B. thigh,calf für Hosen)
KNOCHEN = ["hand", "thumb", "index", "middle", "ring", "pinky"] if "haende" in args else []
for a in args:
    if a.startswith("knochen="):
        KNOCHEN += a.split("=", 1)[1].split(",")
args = [a for a in args if a != "haende" and not a.startswith("knochen=")]
STUECK, AUS = args[0], args[1]
N = int(args[2]) if len(args) > 2 else 1024
RINGE = int(args[3]) if len(args) > 3 else 2
bpy.ops.wm.read_factory_settings(use_empty=True)


def lade(pfad):
    vor = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=pfad)
    return [o for o in bpy.data.objects if o not in vor and o.type == "MESH"]


koerper = max(lade("G:/Game/Tools/blender/out/kleidung/MH_Ash_M_Body_voll.fbx"), key=lambda o: len(o.data.vertices))
stuecke = lade(STUECK)
punkte, flaechen = [], []
for o in stuecke:
    m, basis = o.matrix_world, len(punkte)
    punkte += [m @ v.co for v in o.data.vertices]
    flaechen += [[basis + i for i in p.vertices] for p in o.data.polygons]
bvh = BVHTree.FromPolygons(punkte, flaechen)
me = koerper.data
mw, mn = koerper.matrix_world, koerper.matrix_world.to_3x3().inverted().transposed()
bedeckt = []
for v in me.vertices:
    p = mw @ v.co
    n = (mn @ v.normal).normalized()
    hit = bvh.ray_cast(p + n * 0.001, n, 0.08)[0]
    nah = bvh.find_nearest(p, 0.008)[0]
    bedeckt.append(hit is not None or nah is not None)
if KNOCHEN:
    hg = {g.index for g in koerper.vertex_groups if g.name.split("_")[0] in KNOCHEN}
    for v in me.vertices:
        if sum(g.weight for g in v.groups if g.group in hg) >= 0.5:
            bedeckt[v.index] = True
nachbarn = [[] for _ in me.vertices]
for e in me.edges:
    a, b = e.vertices
    nachbarn[a].append(b); nachbarn[b].append(a)
# Löcher schließen (weite Stellen, Falten): 4 Ringe wachsen, 4 schrumpfen; danach RINGE weiter schrumpfen (Rand unter dem Stoff)
for _ in range(4):
    bedeckt = [b or any(bedeckt[k] for k in nachbarn[i]) for i, b in enumerate(bedeckt)]
for _ in range(4 + RINGE):
    bedeckt = [b and all(bedeckt[k] for k in nachbarn[i]) for i, b in enumerate(bedeckt)]
print("MASKE bedeckte Hautpunkte:", sum(bedeckt), "von", len(bedeckt))

uv = me.uv_layers.active.data
px = [1.0] * (N * N * 4)


def kante(p, q, r):
    return (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x)


def dreieck(a, b, c):
    xs, ys = [a.x, b.x, c.x], [a.y, b.y, c.y]
    y0, y1 = max(int(min(ys)) - 1, 0), min(int(max(ys)) + 2, N - 1)
    x0, x1 = max(int(min(xs)) - 1, 0), min(int(max(xs)) + 2, N - 1)
    fl = kante(a, b, c)
    if abs(fl) < 1e-9:
        return
    tol = -1.5 * max(abs(fl) ** 0.5, 1.0)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            p = Vector((x + 0.5, y + 0.5))
            w0, w1, w2 = kante(b, c, p), kante(c, a, p), kante(a, b, p)
            if (w0 >= tol and w1 >= tol and w2 >= tol) if fl > 0 else (w0 <= -tol and w1 <= -tol and w2 <= -tol):
                i = (y * N + x) * 4
                px[i:i + 3] = (0.0, 0.0, 0.0)


zahl = 0
for poly in me.polygons:
    if not all(bedeckt[v] for v in poly.vertices):
        continue
    # Körper-UV in Kachel 1002: Kachel abziehen (wie Tools/blender/kleidung_masken.py)
    pts = [Vector(((uv[l].uv.x - math.floor(uv[l].uv.x)) * N, (uv[l].uv.y - math.floor(uv[l].uv.y)) * N)) for l in poly.loop_indices]
    for k in range(1, len(pts) - 1):
        dreieck(pts[0], pts[k], pts[k + 1])
    zahl += 1
img = bpy.data.images.new("maske", N, N, alpha=False)
img.pixels.foreach_set(px)
img.filepath_raw = AUS
img.file_format = "PNG"
img.save()
print("MASKE", zahl, "Flächen ->", AUS)
