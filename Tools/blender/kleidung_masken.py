# Kleidung Aufgabe 2 (Plan docs/superpowers/plans/2026-10-25-kleidung.md): Ausblend-Masken in der Körper-UV des MetaHuman.
# Eingabe: FBX-Export des Körpers SKM_MH_Ash_M_BodyMesh (mit Gewichten). Je Bereich eine Maske: weiß = Haut bleibt, schwarz = Haut weg.
# Ein Dreieck wird schwarz, wenn alle drei Ecken ihren stärksten Gewichts-Knochen im Bereich haben. Bereiche nach Knochen:
#   Forearms = Unterarme (lowerarm*, wrist*)      -> unter langen Ärmeln
#   Calves   = Unterschenkel (calf*)              -> unter Hosen
#   Feet     = Füße (foot*, ball*, *toe*)         -> unter Stiefeln/Schuhen
#   Thighs   = Oberschenkel (thigh*)              -> unter Hosen, falls sie durchstoßen
#   UpperArms = Oberarme (upperarm*)              -> unter Ärmeln von Wams/Tunika
#   Torso    = Rumpf (spine*, clavicle*, pelvis)    -> unter Hemd/Wams/Tunika (nur am vollen Körper vorhanden)
#   Neck     = Hals (neck*)                         -> unter hohen Kragen
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/kleidung_masken.py -- <koerper.fbx> <ausordner> [groesse=1024]
# Ausgabe: <ausordner>/T_AshClothMask_<Bereich>.png (+ Uebersicht.png: alle Bereiche farbig zur Kontrolle)
import math
import os
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
ein, aus = args[0], args[1]
N = int(args[2]) if len(args) > 2 else 1024
os.makedirs(aus, exist_ok=True)
# Test je Punkt: b = Knochen mit dem größten Gewicht, z = Höhe in der Ruhelage (cm), y = vorn (-) / hinten (+) in cm
def knee_oben(x, y):
    import math
    dx, dy = x, y + 2.7
    r = math.hypot(dx, dy) or 1.0
    vorn, hinten, seite = max(0.0, -dy / r), max(0.0, dy / r), abs(dx) / r
    return (110.0 * vorn + 113.0 * hinten + 111.5 * seite) / (vorn + hinten + seite)


BEREICHE = {
    "Forearms": lambda b, z, y=0.0, x=0.0: b.startswith("lowerarm") or b.startswith("wrist"),
    "Calves": lambda b, z, y=0.0, x=0.0: b.startswith("calf"),
    "Feet": lambda b, z, y=0.0, x=0.0: b.startswith("foot") or b.startswith("ball") or "toe" in b,
    "Thighs": lambda b, z, y=0.0, x=0.0: b.startswith("thigh"),
    "UpperArms": lambda b, z, y=0.0, x=0.0: b.startswith("upperarm"),
    "Torso": lambda b, z, y=0.0, x=0.0: b.startswith("spine") or b.startswith("clavicle"),   # Rumpf ohne Becken (Becken = eigene Maske)
    "Neck": lambda b, z, y=0.0, x=0.0: b.startswith("neck"),
    "Pelvis": lambda b, z, y=0.0, x=0.0: b == "pelvis",   # Becken ganz (unter Hosen; unter der Bruche allein wirkte die Hose hohl, 25.10.)
    # Hautstreifen in Bundhöhe der Bruche (Bund z 97–103,5 in Ruhelage, ohne Arme/Hände): in der Spielhaltung schiebt sich die Haut mit der gemalten
    # Unterwäsche über den Bund; nur dieser Streifen weg, der Rest des Beckens bleibt (sonst schaut man von oben in eine leere Hose).
    # Kurze Lumpenhose (Cultist slave_pants_short, Saum z 65, Fransen ab z 99): Becken + Oberschenkel nur zwischen Saum und Fransenansatz,
    # sonst Löcher am Saum und in den Fransen (S7even 25.10.: „Haut clipt noch immer durch“, „keine lange Hose“).
    "Shorts": lambda b, z, y=0.0, x=0.0: (b == "pelvis" or b.startswith("thigh")) and 66.0 <= z <= 99.0,
    # Knielange Leinenhose (Cultist-Stoffhose geschnitten, Saum z 47, Bund bis z 111): Becken, Oberschenkel und Bauch zwischen Saum und Bund
    # Oberkante rundum 110: der Bund reicht in Ruhelage bis 112–116 (4 cm angehoben), so liegt die Maskenkante auch in Bewegung unter dem
    # Stoff. Vorher: 109,5 → fehlendes Bauchstück (Bund rutscht in Bewegung ~2 cm tiefer), 105 vorn → Bauch wölbt sich gezackt über den Bund.
    # Oberkante je Richtung 1 cm unter der gemessenen Bundkante (vorn 110,8 / seitlich 112,4 / hinten 114,2): vorn 110, seitlich 111,5,
    # hinten 113 – mit 110 rundum wölbten sich die Hüften seitlich über den Bund (27.10.). x/y relativ zur Beckenmitte (y -2,7).
    "Knee": lambda b, z, y=0.0, x=0.0: (b == "pelvis" or b.startswith("thigh") or b.startswith("spine")) and 49.0 <= z <= knee_oben(x, y),
    "Waist": lambda b, z, y=0.0, x=0.0: 95.5 <= z <= 104.0 and not b.startswith(("hand", "wrist", "lowerarm", "upperarm", "index", "middle", "ring", "pinky", "thumb")),
}
FARBEN = {"Forearms": (1, 0.3, 0.3), "Calves": (0.3, 0.5, 1), "Feet": (1, 0.9, 0.2), "Thighs": (0.3, 1, 0.4), "UpperArms": (1, 0.5, 1), "Torso": (0.4, 0.9, 0.9), "Neck": (0.6, 0.6, 0.6), "Pelvis": (0.9, 0.4, 0.9), "Waist": (0.2, 0.2, 0.2), "Shorts": (0.9, 0.7, 0.2), "Knee": (0.5, 0.3, 0.9)}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=ein)
mesh = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
me = mesh.data
uv = me.uv_layers.active.data
namen = {g.index: g.name for g in mesh.vertex_groups}
dom = []
for v in me.vertices:
    best = max(v.groups, key=lambda g: g.weight, default=None)
    dom.append(namen.get(best.group, "") if best else "")
print("MASKEN", mesh.name, len(me.vertices), "Ecken,", len(me.polygons), "Flächen, UV", me.uv_layers.active.name)


def dreieck(px, a, b, c, farbe):
    """Dreieck in Pixelkoordinaten füllen (einfacher Scanline-Füller mit 1 px Rand nach außen)."""
    xs = [a.x, b.x, c.x]
    ys = [a.y, b.y, c.y]
    y0, y1 = max(int(min(ys)) - 1, 0), min(int(max(ys)) + 2, N - 1)
    x0, x1 = max(int(min(xs)) - 1, 0), min(int(max(xs)) + 2, N - 1)

    def kante(p, q, r):
        return (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x)

    fl = kante(a, b, c)
    if abs(fl) < 1e-9:
        return
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            p = Vector((x + 0.5, y + 0.5))
            w0, w1, w2 = kante(b, c, p), kante(c, a, p), kante(a, b, p)
            # 1 px Toleranz, damit keine Nähte bleiben
            tol = -1.5 * max(abs(fl) ** 0.5, 1.0)
            if (w0 >= tol and w1 >= tol and w2 >= tol) if fl > 0 else (w0 <= -tol and w1 <= -tol and w2 <= -tol):
                i = (y * N + x) * 4
                px[i:i + 3] = farbe


uebersicht = [1.0] * (N * N * 4)
for name, test in BEREICHE.items():
    px = [1.0] * (N * N * 4)
    n = 0
    for poly in me.polygons:
        vs = list(poly.vertices)
        treffer = [test(dom[v], me.vertices[v].co.z, me.vertices[v].co.y, me.vertices[v].co.x) for v in vs]
        if not (any(treffer) if name in ("Shorts", "Knee") else all(treffer)):   # Shorts/Knee: ein Punkt genügt, sonst Lücken im Schritt
            continue
        li = list(poly.loop_indices)
        # Körper-UV liegt in Kachel 1002 (x 1..2): Kachel abziehen, UE kachelt die 0..1-Textur ebenso (Wrap). Blender zählt Pixelzeilen von unten, also y nicht spiegeln.
        pts = [Vector(((uv[l].uv.x - math.floor(uv[l].uv.x)) * N, (uv[l].uv.y - math.floor(uv[l].uv.y)) * N)) for l in li]
        for k in range(1, len(pts) - 1):
            dreieck(px, pts[0], pts[k], pts[k + 1], (0.0, 0.0, 0.0))
            dreieck(uebersicht, pts[0], pts[k], pts[k + 1], FARBEN[name])
        n += 1
    img = bpy.data.images.new(name, N, N, alpha=False)
    img.pixels.foreach_set(px)
    img.filepath_raw = os.path.join(aus, f"T_AshClothMask_{name}.png")
    img.file_format = "PNG"
    img.save()
    print("MASKE", name, n, "Flächen ->", img.filepath_raw)
img = bpy.data.images.new("Uebersicht", N, N, alpha=False)
img.pixels.foreach_set(uebersicht)
img.filepath_raw = os.path.join(aus, "Uebersicht.png")
img.file_format = "PNG"
img.save()
print("MASKEN fertig", aus)
