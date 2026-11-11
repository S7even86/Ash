# 27.10. (S7even: „bau den Kohl-Gegenstand in Blender aus 294“): SM_Cabbage_A (Ultimate Farming, Pflanze auf dem Feld)
# -> SM_Cabbage_Head: geernteter Kohlkopf. Pflanze = lose Blätter; die offenen Außen- und Hüllblätter (über 0,5 m) fallen weg,
# der geschlossene Kopf bleibt, Unterseite auf z=0, auf echte Größe (20 cm breit) verkleinert. Vorschaubild kohl_vorschau.png.
# Vorher SM_Cabbage_A aus dem Lager als FBX exportieren. Aufruf: blender.exe -b --python G:/Game/Tools/blender_kohl_kopf.py -- <ordner>
import sys
import bpy
from mathutils import Vector

ORDNER = sys.argv[sys.argv.index("--") + 1]
AUSSEN, BREITE = 0.5, 0.2   # m
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.fbx_import(filepath=f"{ORDNER}/SM_Cabbage_A.fbx")
o = next(x for x in bpy.context.scene.objects if x.type == "MESH" and not x.name.startswith("UCX_"))
for x in [x for x in bpy.context.scene.objects if x != o]:
    bpy.data.objects.remove(x)
bpy.context.view_layer.objects.active = o
o.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.separate(type="LOOSE")
bpy.ops.object.mode_set(mode="OBJECT")
teile = [x for x in bpy.context.scene.objects if x.type == "MESH"]
for x in teile:
    if max(x.dimensions.x, x.dimensions.y) > AUSSEN:   # nur waagrecht messen, die Kopfblätter sind höher als breit
        bpy.data.objects.remove(x)
teile = [x for x in bpy.context.scene.objects if x.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for x in teile:
    x.select_set(True)
bpy.context.view_layer.objects.active = teile[0]
bpy.ops.object.join()
o = bpy.context.view_layer.objects.active
vs = [v.co for v in o.data.vertices]
lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
mitte = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
k = BREITE / (max(hi.x - lo.x, hi.y - lo.y) * o.scale.x)
for v in o.data.vertices:
    v.co = (v.co - mitte) * k
o.location = (0, 0, 0)
o.name = o.data.name = "SM_Cabbage_Head"
bpy.ops.export_scene.fbx(filepath=f"{ORDNER}/SM_Cabbage_Head.fbx", use_selection=False, apply_scale_options="FBX_SCALE_UNITS",
                         bake_space_transform=False, mesh_smooth_type="FACE", path_mode="STRIP")
print("ASH-BLENDER fertig", len(o.data.polygons), tuple(round(d, 3) for d in o.dimensions))

sc = bpy.context.scene   # Vorschau ohne Grafikkarten-Renderer
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.color_type = "TEXTURE"
sc.render.resolution_x, sc.render.resolution_y = 800, 600
d = max(o.dimensions)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
cam.location = Vector((d * 1.6, -d * 1.6, d * 1.4))
cam.rotation_euler = (Vector((0, 0, o.dimensions.z / 2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
sc.render.filepath = f"{ORDNER}/kohl_vorschau.png"
bpy.ops.render.render(write_still=True)
