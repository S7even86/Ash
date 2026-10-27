# Kleidung 27.10.: Vorschau-Bilder eines umgebundenen Kleidungsstücks am MetaHuman-Körper (vorn, seitlich, hinten) – zur Kontrolle vor dem Import.
# Aufruf: blender -b -P Tools/blender/kleidung_vorschau.py -- <aus.png-Stamm> <kleidung.fbx> [<kleidung2.fbx> ...] [kopf]
import math
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
KOPF = "kopf" in args
args = [a for a in args if a != "kopf"]
STAMM, DATEIEN = args[0], args[1:]
OUT = "G:/Game/Tools/blender/out/kleidung/"
bpy.ops.wm.read_factory_settings(use_empty=True)


def lade(pfad, farbe):
    vor = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=pfad)
    for o in set(bpy.data.objects) - vor:
        if o.type == "MESH":
            o.color = farbe
    return [o for o in bpy.data.objects if o not in vor]


lade(OUT + "MH_Ash_M_Body_voll.fbx", (0.85, 0.62, 0.5, 1))
lade(OUT + "MH_Ash_M_K1_Face.fbx", (0.85, 0.62, 0.5, 1))
farben = [(0.25, 0.35, 0.7, 1), (0.6, 0.55, 0.3, 1), (0.3, 0.6, 0.35, 1)]
for i, d in enumerate(DATEIEN):
    lade(d, farben[i % 3])
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.color_type = "OBJECT"
sc.display.shading.light = "STUDIO"
sc.render.resolution_x, sc.render.resolution_y = (700, 700) if KOPF else (600, 1000)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = 0.45 if KOPF else 2.0
ziel = Vector((0, 0, 1.72 if KOPF else 0.95))
for name, winkel in (("vorn", -90), ("seite", 0), ("hinten", 90)):
    w = math.radians(winkel)
    cam.location = ziel + Vector((math.cos(w), math.sin(w), 0)) * 4
    cam.rotation_euler = (math.radians(90), 0, w + math.radians(90))
    sc.render.filepath = f"{STAMM}_{name}.png"
    bpy.ops.render.render(write_still=True)
print("VORSCHAU fertig", STAMM)
