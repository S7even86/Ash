# Blender (Hintergrund): Bienenkorb (Strohkorb) für Ash (Kapitel 16, S7even 29.10.: Strohkorb statt Farm-Kasten, „diesmal in guter Quali“).
# Glockenform aus 15 übereinander liegenden Strohwülsten (je ein leicht ovaler Ring, 1,6 cm dick, Mitten 2,9 cm übereinander), Fuß 40 cm,
# Höhe 44 cm; zwischen den Wülsten versetzte, schräge Weidenbänder (schmale flache Streifen, etwa alle 11 cm). Unten vorn (−Y) das Flugloch als Lücke im untersten
# Wulst; innen eine dunkle Schale, damit man durch das Flugloch nicht ins Leere sieht. Ständer, Material und Bienen setzt Tools/archiv-altes-ash/build_bienenkorb.py in Ash.
# Pivot unten Mitte, Vorderseite -Y. Materialslots: M_Stroh (UV: u entlang des Wulstes, 1 Kachel = 20 cm; v einmal um den Wulst),
# M_Band (Weidenbänder), M_Dunkel (Innenschale). Export: Tools/blender/out/SM_AshBeeSkep_Korb.fbx (Meter, +Z oben).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_bienenkorb.py [-- --preview]
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

random.seed(5)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "SM_AshBeeSkep_Korb.fbx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
CM = 0.01
MATS = [bpy.data.materials.new(n) for n in ("M_Stroh", "M_Band", "M_Dunkel")]
R0, H = 20.0, 44.0                      # Fuß-Radius (Wulstmitte), Höhe (cm)
DICK, ABST = 1.6, 2.9                   # Wulst-Halbdicke radial, Abstand der Wulstmitten
FLUG = math.radians(8)                  # halbe Breite des Fluglochs (Winkel um −Y)
SEG, TUB = 120, 10                      # Teilung entlang/um den Wulst

bm = bmesh.new()
uvl = bm.loops.layers.uv.new("UVMap")


def profil(z):
    """Radius der Wulstmitte in Höhe z: Glocke, steil unten, rund oben."""
    t = min(1.0, z / H)
    return R0 * (1 - t ** 2.6) ** 0.5


def wulst(zc, rc, luecke=False):
    a0, a1 = (-math.pi / 2 + FLUG, 3 * math.pi / 2 - FLUG) if luecke else (0.0, 2 * math.pi)
    n = SEG if not luecke else int(SEG * (a1 - a0) / (2 * math.pi))
    ringe = []
    for i in range(n + (1 if luecke else 0)):
        a = a0 + (a1 - a0) * i / n
        ra = rc + noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, zc * 0.3))) * 0.35
        dick = DICK * (1 + noise.noise(Vector((a * 2, zc, 1.7))) * 0.12)
        ringe.append([bm.verts.new(((ra + math.cos(b) * dick) * math.cos(a) * CM, (ra + math.cos(b) * dick) * math.sin(a) * CM,
                                    (zc + math.sin(b) * dick * 0.92) * CM)) for b in (2 * math.pi * j / TUB for j in range(TUB))])
    zu = 0 if luecke else 1
    for i in range(len(ringe) - 1 + zu):
        r1, r2 = ringe[i], ringe[(i + 1) % len(ringe)]
        for j in range(TUB):
            f = bm.faces.new((r1[j], r2[j], r2[(j + 1) % TUB], r1[(j + 1) % TUB]))
            f.material_index = 0
            bogen = rc * (a1 - a0) / n
            for loop, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uvl].uv = (ii * bogen / 20.0, jj / TUB)


def klammer(a, zc, rc):
    """Weidenband zwischen zwei Wülsten: flacher Kasten auf der Außenseite, entlang des Meridians."""
    m = (Matrix.Translation(Vector(((rc + DICK * 0.62) * math.cos(a), (rc + DICK * 0.62) * math.sin(a), zc)) * CM)
         @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(random.uniform(-25, -15)), 4, "X"))
    g = bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal(Vector((0.3 * CM, 0.7 * CM, ABST * 1.15 * CM, 1))))
    for f in {f for v in g["verts"] for f in v.link_faces}:
        f.material_index = 1
        for loop in f.loops:
            loop[uvl].uv = (loop.vert.co.z * 5, loop.vert.co.x * 5)


z, i = DICK * 0.92, 0
stufen = []
while z < H - 1.0:
    rc = profil(z)
    if rc < 2.5:
        break
    wulst(z, rc, luecke=(i == 0))
    stufen.append((z, rc))
    z += ABST * (1 - 0.25 * (z / H) ** 3)     # oben rücken die Wülste etwas enger
    i += 1
for k in range(len(stufen) - 1):              # Weidenbänder, je Reihe versetzt, etwa alle 11 cm
    (z1, r1), (z2, r2) = stufen[k], stufen[k + 1]
    n = max(4, int(2 * math.pi * r1 / 11))
    for s in range(n):
        a = 2 * math.pi * (s + 0.5 * (k % 2)) / n
        if k == 0 and abs((a + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) < FLUG * 2:
            continue
        klammer(a, (z1 + z2) / 2, (r1 + r2) / 2)
zt, rt = stufen[-1]                           # Knauf oben: kleiner Strohknoten
g = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0,
                              matrix=Matrix.Translation(Vector((0, 0, (zt + 1.2) * CM))) @ Matrix.Diagonal(Vector(((rt + 1.2) * CM, (rt + 1.2) * CM, 1.8 * CM, 1))))
for f in {f for v in g["verts"] for f in v.link_faces}:
    f.material_index = 0
    for loop in f.loops:
        loop[uvl].uv = (math.atan2(loop.vert.co.y, loop.vert.co.x) * 0.6, loop.vert.co.z * 20)
g = bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=16, radius=1.0)   # dunkle Innenschale
for v in g["verts"]:
    v.co = Vector((v.co.x * (R0 - DICK * 1.1) * CM, v.co.y * (R0 - DICK * 1.1) * CM, max(0.0, v.co.z) * (H - 4) * CM))
for f in {f for v in g["verts"] for f in v.link_faces}:
    f.material_index = 2
bmesh.ops.remove_doubles(bm, verts=g["verts"], dist=0.0001)
me = bpy.data.meshes.new("Korb")
bm.to_mesh(me)
ob = bpy.data.objects.new("SM_AshBeeSkep_Korb", me)
bpy.context.collection.objects.link(ob)
for m in MATS:
    ob.data.materials.append(m)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                         mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
d = ob.dimensions
print(f"ASH-KORB exportiert {OUT}: {d.x / CM:.1f} x {d.y / CM:.1f} x {d.z / CM:.1f} cm, {len(stufen)} Wülste, {len(me.polygons)} Flächen")

if "--preview" in sys.argv:
    for m, farbe in zip(MATS, ((0.45, 0.33, 0.14, 1), (0.16, 0.10, 0.05, 1), (0.01, 0.01, 0.01, 1))):
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = farbe
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), math.radians(10), math.radians(30)))
    bpy.context.object.data.energy = 2.5
    bpy.ops.object.camera_add(location=(0.35, -0.85, 0.45))
    cam = bpy.context.object
    bpy.ops.object.empty_add(location=(0, 0, 0.2))
    tr = cam.constraints.new("TRACK_TO"); tr.target = bpy.context.object
    sc = bpy.context.scene
    sc.camera = cam
    sc.world = bpy.data.worlds.new("W"); sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.4, 0.4, 0.4, 1)
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 900, 900
    sc.render.filepath = OUT.replace(".fbx", "_vorschau.png")
    bpy.ops.render.render(write_still=True)
    print("ASH-KORB Vorschau", sc.render.filepath)
