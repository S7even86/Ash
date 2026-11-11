# Vergleichsbilder Glasflasche (02.11., S7even „erst vergleichen“): Alchemist-Flasche aus den Tisch-Exporten (Tools/archiv-altes-ash/lager_alchemytisch_export.py)
# und, falls schon exportiert, die acht Wikinger-Flaschen (Tools/archiv-altes-ash/lager_flaschen_export.py). Gleicher Hintergrund, gleiches Licht, je Flasche ein Bild.
# Einfache Farben statt Paket-Materialien; die Wikinger-Flaschen tragen ihre echte Farbtextur. Ergebnis: Tools/blender/out/flaschen/*.jpg (Cycles, CPU).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/render_flaschen.py
import glob
import json
import math
import os

import bpy
import mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
TEILE = os.path.join(HERE, "out", "alchemy_parts")
VIKING = os.path.join(HERE, "out", "flaschen_viking")
OUT = os.path.join(HERE, "out", "flaschen")
os.makedirs(OUT, exist_ok=True)


def mat(name, farbe, rau=0.5, metall=0.0, glas=False, bild=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = farbe, rau, metall
    if glas:
        p.inputs["Transmission Weight"].default_value = 1.0
        p.inputs["IOR"].default_value = 1.45
    if bild:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(bild)
        m.node_tree.links.new(t.outputs["Color"], p.inputs["Base Color"])
    return m


def laden(pfad):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.import_scene.fbx(filepath=pfad)   # UE schreibt cm, der Importer legt 0,01 als Objekt-Maßstab an
    objs = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    return bpy.context.view_layer.objects.active


def leeren():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def bild(objs, name):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ mathutils.Vector(c) for o in objs for c in o.bound_box]
    lo = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    mitte, h = (lo + hi) / 2, hi - lo
    print(f"ASH-FLASCHE {name} Maße cm {h.x * 100:.1f} x {h.y * 100:.1f} x {h.z * 100:.1f}")
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, lo.z))
    boden = mat("Boden", (0.32, 0.27, 0.21, 1), 0.8)
    bpy.context.object.data.materials.append(boden)
    groesse = h.length
    bpy.ops.object.light_add(type="AREA", location=mitte + mathutils.Vector((-1, -1.2, 1.4)) * groesse)
    l = bpy.context.object
    l.data.energy, l.data.size = 90 * groesse * groesse, groesse * 1.5
    l.rotation_euler = (mitte - l.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.location = mitte + mathutils.Vector((0.25, -1.0, 0.22)).normalized() * groesse * 2.3
    cam.rotation_euler = (mitte - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 70
    sc = bpy.context.scene
    sc.camera = cam
    sc.world = bpy.data.worlds.new("W")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.6, 0.56, 1)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 96, True
    sc.render.resolution_x, sc.render.resolution_y = 750, 1000
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 82
    sc.render.filepath = os.path.join(OUT, name + ".jpg")
    bpy.ops.render.render(write_still=True)


# Alchemist-Flasche: Bauteile von BP_Bottle_003 ohne Flüssigkeit (Glasflasche ist leer), Lage wie auf dem Demo-Tisch
inst = [i for i in json.load(open("G:/Game/Ash/Saved/lager_alchemytisch_parts.json", encoding="utf-8"))
        if i["actor"] == "BP_Bottle_003" and "liquid" not in i["mesh"]]
leeren()
objs = []
for i in inst:
    o = laden(os.path.join(TEILE, i["mesh"] + ".fbx"))
    o.location = (i["loc"][0] * 0.01, -i["loc"][1] * 0.01, i["loc"][2] * 0.01)
    o.rotation_euler = tuple(math.radians(a) * s for a, s in zip(i["rot"], (1, -1, -1)))
    o.scale = [a * b for a, b in zip(i["scale"], o.scale)]
    o.data.materials.clear()
    if "Glassware" in i["mesh"]:
        o.data.materials.append(mat("Glas", (0.82, 0.92, 0.88, 1), 0.04, glas=True))
    elif "Lid" in i["mesh"]:
        o.data.materials.append(mat("Korken", (0.35, 0.22, 0.12, 1), 0.8))
    else:
        o.data.materials.append(mat("Etikett", (0.8, 0.72, 0.55, 1), 0.9))
    objs.append(o)
bild(objs, "alchemist")

# Wikinger-Flaschen, sobald exportiert
for fbx in sorted(glob.glob(os.path.join(VIKING, "SM_Bottle_*.fbx"))):
    leeren()
    o = laden(fbx)
    o.data.materials.clear()
    o.data.materials.append(mat("Kit", (0.5, 0.5, 0.5, 1), 0.45, bild=os.path.join(VIKING, "T_BottleKit_01a_A.tga")))
    bild([o], "viking_" + os.path.basename(fbx)[10:-4])
