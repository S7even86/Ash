# Blender: mehrere Bogen-FBX untereinander rendern (Workbench, Texturfarbe), Vorderansicht und Draufsicht.
# Aufruf: blender -b -P Tools/blender/bogen_render.py -- <aus.png> <fbx1> <albedo1|-> [<fbx2> <albedo2|-> ...]
# Schreibt <aus>_vorn.png und <aus>_oben.png. Bögen liegen auf X (Export aus Ash), Abstand 0,4 m untereinander.
import math
import sys

import bpy
from mathutils import Vector

arg = sys.argv[sys.argv.index("--") + 1:]
aus = arg[0]
paare = [(arg[i], arg[i + 1]) for i in range(1, len(arg) - 1, 2)]
ABSTAND = 0.4
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for i, (fbx, tex) in enumerate(paare):
    vorher = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=fbx)
    neu = [o for o in bpy.data.objects if o not in vorher and o.type == "MESH" and not o.name.startswith("UCX_")]
    for o in [o for o in bpy.data.objects if o not in vorher and o.name.startswith("UCX_")]:
        bpy.data.objects.remove(o)
    for o in neu:
        o.location.z -= i * ABSTAND   # von oben nach unten in Aufrufreihenfolge
        if tex == "-" and o.data.materials:
            continue   # eigene Materialien des FBX behalten (z. B. legend_bauen.py mit mehreren Slots)
        mat = bpy.data.materials.new(f"m{i}")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        if tex != "-":
            img = bpy.data.images.load(tex)
            tn = mat.node_tree.nodes.new("ShaderNodeTexImage")
            tn.image = img
            mat.node_tree.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
        o.data.materials.clear()
        o.data.materials.append(mat)
    print("RENDER", fbx.split("/")[-1], [o.name for o in neu])
hoehe = ABSTAND * (len(paare) - 1)
mitte_z = -hoehe / 2
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "TEXTURE"
sc.render.resolution_x, sc.render.resolution_y = 1600, max(600, int(220 + 300 * len(paare)))
sc.world = bpy.data.worlds.new("w")
sc.world.color = (0.18, 0.18, 0.2)
cam = bpy.data.cameras.new("c")
cam.type = "ORTHO"
cam.ortho_scale = max(1.9, (hoehe + 0.5) * sc.render.resolution_x / sc.render.resolution_y)
co = bpy.data.objects.new("c", cam)
sc.collection.objects.link(co)
sc.camera = co
for name, ort, rot in (("vorn", (0, -3, mitte_z), (math.radians(90), 0, 0)), ("oben", (0, 0, 3 + mitte_z), (0, 0, 0))):
    co.location = Vector(ort)
    co.rotation_euler = rot
    if name == "oben":
        # Draufsicht: die Bögen liegen in Blickrichtung übereinander – darum nebeneinander in y versetzen
        for i, (fbx, _) in enumerate(paare):
            for o in bpy.data.objects:
                if o.type == "MESH" and abs(o.location.z + i * ABSTAND) < 1e-6:
                    o.location.y -= i * ABSTAND
                    o.location.z = 0
        co.location = Vector((0, -hoehe / 2, 3))
    sc.render.filepath = aus.replace(".png", f"_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER geschrieben", sc.render.filepath)
