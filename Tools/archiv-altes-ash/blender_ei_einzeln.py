# 27.10. (S7even: „für das rohe ei bitte in blender 173 als einzelnes ei bauen“): SM_Eggs (Dungeon Medieval Tavern Props, zwei Eier)
# -> SM_Egg_Single: ein Ei, Kollisionsnetz weg, auf den Ursprung gesetzt (Unterseite z=0), auf echte Eigröße (6 cm lang) verkleinert.
# Vorher SM_Eggs aus dem Lager als FBX exportieren (keine Quelldatei im Paket).
# Aufruf: blender.exe -b --python G:/Game/Tools/blender_ei_einzeln.py -- <ordner mit SM_Eggs.fbx>
import sys
import bpy
from mathutils import Vector

ORDNER = sys.argv[sys.argv.index("--") + 1]
LAENGE = 0.06   # m; die Taverne-Eier sind 17 cm lang
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.fbx_import(filepath=f"{ORDNER}/SM_Eggs.fbx")
o = next(x for x in bpy.context.scene.objects if x.type == "MESH" and not x.name.startswith("UCX_"))
for x in [x for x in bpy.context.scene.objects if x != o]:
    bpy.data.objects.remove(x)
bpy.context.view_layer.objects.active = o
o.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.separate(type="LOOSE")
bpy.ops.object.mode_set(mode="OBJECT")
for x in [x for x in bpy.context.scene.objects if x != o]:   # nur das erste Ei behalten
    bpy.data.objects.remove(x)
vs = [v.co for v in o.data.vertices]
lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
mitte = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
k = LAENGE / (max(hi - lo) * o.scale.x)
for v in o.data.vertices:
    v.co = (v.co - mitte) * k
o.location = (0, 0, 0)
o.name = o.data.name = "SM_Egg_Single"
bpy.ops.export_scene.fbx(filepath=f"{ORDNER}/SM_Egg_Single.fbx", use_selection=False, apply_scale_options="FBX_SCALE_UNITS",
                         bake_space_transform=False, mesh_smooth_type="FACE", path_mode="STRIP")
print("ASH-BLENDER fertig", len(o.data.polygons), tuple(round(d, 3) for d in o.dimensions))
