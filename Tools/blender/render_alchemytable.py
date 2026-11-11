# Vorschau des gedeckten Demo-Tischs (Medieval Alchemist) aus den fensterlos exportierten Teilen (Tools/archiv-altes-ash/lager_alchemytisch_export.py):
# FBX je Modell aus Tools/blender/out/alchemy_parts/, Instanzen aus Ash/Saved/lager_alchemytisch_parts.json, einfache Farben nach
# Materialnamen (keine Paket-Texturen). Ergebnis: Tools/blender/out/SM_AshAlchemyTable_001_vorschau.png (Cycles, CPU).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/render_alchemytable.py
import json
import math
import os

import bpy
import mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
TEILE = os.path.join(HERE, "out", "alchemy_parts")
OUT = os.path.join(HERE, "out", "SM_AshAlchemyTable_001_vorschau.png")
inst = json.load(open("G:/Game/Ash/Saved/lager_alchemytisch_parts.json", encoding="utf-8"))
bpy.ops.wm.read_factory_settings(use_empty=True)

FARBEN = [  # (Namensteil, Farbe, Rauheit, Metall, Alpha)
    ("Liquid", (0.1, 0.5, 0.15, 1), 0.2, 0, 0.9), ("Glassware_support", (0.3, 0.2, 0.08, 1), 0.5, 0.6, 1),
    ("Glassware", (0.55, 0.7, 0.6, 1), 0.05, 0, 0.35), ("Hourglass_Glass", (0.6, 0.7, 0.7, 1), 0.05, 0, 0.35),
    ("Table", (0.45, 0.3, 0.16, 1), 0.7, 0, 1), ("Bookstand", (0.4, 0.26, 0.14, 1), 0.7, 0, 1),
    ("Book_Text", (0.85, 0.8, 0.65, 1), 0.9, 0, 1), ("Book_Paper", (0.85, 0.8, 0.65, 1), 0.9, 0, 1), ("Books", (0.45, 0.12, 0.08, 1), 0.8, 0, 1),
    ("Paper_Tags", (0.8, 0.72, 0.55, 1), 0.9, 0, 1), ("Tags", (0.8, 0.72, 0.55, 1), 0.9, 0, 1),
    ("Candle_Holder", (0.08, 0.07, 0.06, 1), 0.5, 1, 1), ("Candle", (0.85, 0.8, 0.65, 1), 0.5, 0, 1),
    ("Jar_lid", (0.35, 0.22, 0.12, 1), 0.8, 0, 1), ("Mortar", (0.3, 0.3, 0.3, 1), 0.7, 0, 1), ("Powder", (0.6, 0.5, 0.3, 1), 1, 0, 1),
    ("Scale", (0.6, 0.45, 0.2, 1), 0.4, 1, 1), ("Inkwell", (0.1, 0.1, 0.12, 1), 0.3, 0.5, 1), ("Feather", (0.9, 0.9, 0.85, 1), 0.9, 0, 1),
    ("Magnifying", (0.5, 0.4, 0.2, 1), 0.4, 0.8, 1), ("Hourglass_Metal", (0.5, 0.4, 0.2, 1), 0.4, 0.8, 1),
    ("WorldGrid", (0.5, 0.5, 0.5, 1), 0.8, 0, 1),
]
mats = {}


def material(name):
    key = next((k for k, *_ in FARBEN if k.lower() in name.lower()), "WorldGrid")
    if key not in mats:
        _, farbe, rau, metall, alpha = next(f for f in FARBEN if f[0] == key)
        m = bpy.data.materials.new(key); m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = farbe, rau, metall
        p.inputs["Alpha"].default_value = alpha
        if alpha < 1:
            m.blend_method = "BLEND"
            p.inputs["Transmission Weight"].default_value = 0.6
        mats[key] = m
    return mats[key]


vorlagen = {}
for name in sorted({i["mesh"] for i in inst}):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.import_scene.fbx(filepath=os.path.join(TEILE, name + ".fbx"))   # UE schreibt cm, der Importer legt 0,01 als Objekt-Maßstab an
    objs = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    vorlagen[name] = bpy.context.view_layer.objects.active
    vorlagen[name].hide_render = vorlagen[name].hide_viewport = True

alle = []
for i in inst:
    v = vorlagen[i["mesh"]]
    o = v.copy(); o.data = v.data.copy()
    o.hide_render = o.hide_viewport = False
    bpy.context.scene.collection.objects.link(o)
    o.location = (i["loc"][0] * 0.01, -i["loc"][1] * 0.01, i["loc"][2] * 0.01)
    roll, pitch, yaw = (math.radians(a) for a in i["rot"])
    o.rotation_euler = (roll, -pitch, -yaw)
    o.scale = [a * b for a, b in zip(i["scale"], v.scale)]   # Import-Maßstab (cm -> m) sitzt am Vorlagen-Objekt
    o.data.materials.clear()
    for mname in i["mats"]:
        o.data.materials.append(material(mname))
    alle.append(o)

# Boden, Licht, Kamera auf die Hülle aller Teile
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
fm = bpy.data.materials.new("Boden"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.34, 0.32, 1)
bpy.context.object.data.materials.append(fm)
bpy.ops.object.light_add(type="SUN", location=(3, -4, 6), rotation=(math.radians(50), math.radians(15), math.radians(35)))
bpy.context.object.data.energy = 4
bpy.ops.object.light_add(type="AREA", location=(-3, -3, 3))
bpy.context.object.data.energy, bpy.context.object.data.size = 400, 3
bpy.context.object.rotation_euler = (math.radians(55), 0, math.radians(-45))
bpy.context.view_layer.update()   # sonst sind die Welt-Matrizen der Kopien noch leer
pts = [o.matrix_world @ mathutils.Vector(c) for o in alle for c in o.bound_box]
lo = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
mitte, groesse = (lo + hi) / 2, (hi - lo).length
print(f"ASH-ALCHEMIE Hülle {lo} .. {hi}")
t0 = vorlagen[inst[0]["mesh"]]
print("ASH-ALCHEMIE Vorlage", inst[0]["mesh"], "scale", tuple(t0.scale), "dim", tuple(t0.dimensions), "Kopie", tuple(alle[0].location), tuple(alle[0].scale), tuple(alle[0].dimensions))
import sys
if "--pruefen" in sys.argv:
    sys.exit(0)
sc = bpy.context.scene
for k, (dx, dy, dz, name) in enumerate(((-1.0, -1.3, 0.75, ""), (0.0, -1.6, 0.35, "_vorn"))):
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.location = mitte + mathutils.Vector((dx, dy, dz)).normalized() * groesse * 1.15
    cam.rotation_euler = (mitte - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 40
    sc.camera = cam
    sc.world = sc.world or bpy.data.worlds.new("W"); sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.5, 0.5, 1)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 96, True
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    sc.render.filepath = OUT.replace(".png", name + ".png")
    bpy.ops.render.render(write_still=True)
    print("ASH-ALCHEMIE Vorschau", sc.render.filepath)
