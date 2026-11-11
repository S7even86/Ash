# 28.10. Essen-Umzug A1: ein FBX-Modell in Blender auf eine Zielgröße (längste Seite in cm) bringen, Farben/UVs bleiben (der Neuaufbau in
# Unreal aus der Modellbeschreibung verlor bei Mais und Rübe die Farbe). Unterseite auf z=0, Mitte auf den Ursprung.
# Aufruf: blender.exe -b --python G:/Game/Tools/blender_skalieren.py -- <ein.fbx> <aus.fbx> <ziel_cm> <name>
import sys
import bpy
from mathutils import Vector

ein, aus, ziel, name = sys.argv[sys.argv.index("--") + 1:][:4]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.fbx_import(filepath=ein)
for x in [x for x in bpy.context.scene.objects if x.type != "MESH" or x.name.startswith("UCX_")]:
    bpy.data.objects.remove(x)
o = next(x for x in bpy.context.scene.objects if x.type == "MESH")
vs = [v.co for v in o.data.vertices]
lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
k = float(ziel) / 100.0 / (max(hi - lo) * o.scale.x)
mitte = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
for v in o.data.vertices:
    v.co = (v.co - mitte) * k
o.location = (0, 0, 0)
o.name = o.data.name = name
bpy.ops.export_scene.fbx(filepath=aus, use_selection=False, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=False,
                         mesh_smooth_type="FACE", path_mode="STRIP", colors_type="SRGB")
print("ASH-BLENDER", name, tuple(round(d * 100, 1) for d in o.dimensions))
