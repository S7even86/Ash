# 28.10. Essen-Umzug A4: Futterstellen aus dem Megascans-Holztrog (MGE SM_OldWoodenTrough, 78×270×83 cm) – je leer und voll, wie ESRPG
# (BP_Building_PigFeeder/ChickenFeeder tauschen EmptyMesh/FoodMesh). Schwein: Trog 122 cm lang, voll = Körnerschicht + sechs Rüben
# (Ultimate Farming SM_Turnip, 15 cm). Huhn: Trog 68 cm lang, voll = Körnerschicht. Körnerschicht: Fläche im Trog, Material-Platz 2 (Ash: Korn des Getreidesacks MI_GrainBag_1_Grain).
# Aufruf: blender.exe -b --python G:/Game/Tools/blender_futter.py -- <SM_OldWoodenTrough.fbx> <SM_Turnip.fbx> <Ausgabe-Ordner>
import math
import random
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

trog_fbx, ruebe_fbx, aus = sys.argv[sys.argv.index("--") + 1:][:3]
PLAN = {"PigFeeder": (122.0, 6), "ChickenFeeder": (68.0, 0)}   # Trog-Länge in cm, Rüben


def laden(pfad):
    vorher = set(bpy.data.objects)
    bpy.ops.wm.fbx_import(filepath=pfad)
    neu = [o for o in bpy.data.objects if o not in vorher]
    netze = [x for x in neu if x.type == "MESH" and not x.name.startswith("UCX_")]
    o = max(netze, key=lambda x: len(x.data.vertices))   # 28.10.: der Megascans-Trog bringt LOD1–5 als eigene Netze mit – nur LOD0 behalten
    for x in [x for x in neu if x is not o]:
        bpy.data.objects.remove(x)
    o.data.transform(o.matrix_basis)
    o.matrix_basis.identity()
    return o


def ausgeben(name):
    bpy.ops.export_scene.fbx(filepath=f"{aus}/{name}.fbx", use_selection=False, apply_scale_options="FBX_SCALE_UNITS", mesh_smooth_type="FACE", path_mode="STRIP")


for name, (laenge, rueben) in PLAN.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    trog = laden(trog_fbx)
    vs = [v.co for v in trog.data.vertices]
    lo = [min(v[i] for v in vs) for i in range(3)]
    hi = [max(v[i] for v in vs) for i in range(3)]
    lang = 1 if hi[1] - lo[1] > hi[0] - lo[0] else 0
    k = laenge / 100.0 / (hi[lang] - lo[lang])
    mx, my = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    for v in trog.data.vertices:
        v.co = ((v.co.x - mx) * k, (v.co.y - my) * k, (v.co.z - lo[2]) * k)
    if lang == 0:   # lange Seite nach Y wie beim Original
        for v in trog.data.vertices:
            v.co = (v.co.y, -v.co.x, v.co.z)
    trog.name = trog.data.name = f"SM_Ash{name}_Empty"
    ausgeben(trog.name)
    # Innenboden: Strahl von oben in die Trogmitte (der Boden ist eine große Fläche ohne Eckpunkte in der Mitte)
    w = [v.co for v in trog.data.vertices]
    bx, by, h = max(abs(v.x) for v in w), max(abs(v.y) for v in w), max(v.z for v in w)
    treffer = BVHTree.FromObject(trog, bpy.context.evaluated_depsgraph_get()).ray_cast(Vector((0, 0, h + 0.1)), Vector((0, 0, -1)))[0]
    boden = treffer.z if treffer else h * 0.5
    zf = boden + (h - boden) * 0.5
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, zf))
    fl = bpy.context.active_object
    fl.scale = (bx * 1.75, by * 1.85, 1.0)   # Plane size 1 -> halbe Breite 0,5; reicht bis in die schrägen Wände
    bpy.ops.object.transform_apply(scale=True)
    for luv in fl.data.uv_layers.active.data:
        luv.uv = (luv.uv[0] * bx * 2 / 0.25, luv.uv[1] * by * 2 / 0.25)   # Körner kacheln je 25 cm
    mat_t = trog.data.materials[0] if trog.data.materials else None
    korn = bpy.data.materials.new("Futter")
    fl.data.materials.append(korn)
    teile = [fl]
    if rueben:
        random.seed(7)
        r0 = laden(ruebe_fbx)
        rs = [v.co for v in r0.data.vertices]
        rk = 0.15 / max(max(v[i] for v in rs) - min(v[i] for v in rs) for i in range(3))
        for v in r0.data.vertices:
            v.co = v.co * rk
        for i in range(rueben):
            r = r0 if i == 0 else r0.copy()
            if i:
                r.data = r0.data.copy()
                bpy.context.scene.collection.objects.link(r)
            r.location = ((random.random() - 0.5) * bx * 0.9, (i / max(1, rueben - 1) - 0.5) * by * 1.4, zf + 0.02)
            r.rotation_euler = (random.uniform(1.2, 1.9), 0, random.uniform(0, math.tau))
            teile.append(r)
    for o in teile:   # Join übernimmt UVs nur bei gleichem Kanalnamen – sonst landen Körner und Rüben auf UV 0,0
        o.data.uv_layers[0].name = trog.data.uv_layers[0].name
    bpy.ops.object.select_all(action="DESELECT")
    for o in [trog] + teile:
        o.select_set(True)
    bpy.context.view_layer.objects.active = trog
    bpy.ops.object.join()
    trog.name = trog.data.name = f"SM_Ash{name}_Full"
    ausgeben(trog.name)
    print("ASH-FUTTER", name, tuple(round(d * 100, 1) for d in trog.dimensions), "Boden", round(boden * 100, 1), "Körner", round(zf * 100, 1),
          "Plätze", [m.name for m in trog.data.materials])
