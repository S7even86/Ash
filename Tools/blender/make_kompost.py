# Blender (Hintergrund): Komposthaufen für den Komposter (Kapitel 16, S7even 29.10.: Stationen bekommen eigene Modelle).
# Erdhügel für den Lattenkasten (innen 96 × 76 cm): Seiten bei 30 cm Höhe senkrecht (verdeckt die Kastenwand), oben gewölbt bis 92 cm,
# klumpig. Den Kasten aus Balken und das Material (Ash-Beeterde MI_AshCropPlot_Soil) setzt Tools/archiv-altes-ash/build_kompost.py in Ash.
# Pivot unten Mitte. Materialslot: M_Erde (UV: Würfelprojektion, 1 Kachel = 1 m). Export: Tools/blender/out/SM_AshCompost_Haufen.fbx
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_kompost.py
import math
import os

import bmesh
import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "SM_AshCompost_Haufen.fbx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
CM = 0.01
RX, RY, Z0, ZR, ZT = 48.0, 38.0, 30.0, 63.0, 92.0                  # halbe Breite/Tiefe, Fuß, Randhöhe (unter der Bretterkante 72), Scheitel

bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=40, y_segments=32, size=1.0)
for v in bm.verts:                                                  # Raster -1..1 -> Hügel über der Kastenfläche
    x, y = v.co.x, v.co.y
    r = min(1.0, max(abs(x), abs(y)) ** 2 * 0.35 + (x * x + y * y) * 0.65)
    z = ZR + (ZT - ZR) * (1 - r) ** 1.4
    z += noise.noise(Vector((x * 3.5, y * 3.5, 0.7))) * 3.0 + noise.noise(Vector((x * 11, y * 11, 1.9))) * 1.0
    v.co = Vector((x * RX * CM, y * RY * CM, z * CM))
rand = [e for e in bm.edges if e.is_boundary]
ex = bmesh.ops.extrude_edge_only(bm, edges=rand)                     # senkrechte Seiten bis zum Fuß
for v in [g for g in ex["geom"] if isinstance(g, bmesh.types.BMVert)]:
    v.co.z = Z0 * CM
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
uvl = bm.loops.layers.uv.new("UVMap")
for f in bm.faces:
    n = f.normal
    ax = max(range(3), key=lambda i: abs(n[i]))
    a, b = [(1, 2), (0, 2), (0, 1)][ax]
    for lp in f.loops:
        lp[uvl].uv = (lp.vert.co[a], lp.vert.co[b])
me = bpy.data.meshes.new("Haufen")
bm.to_mesh(me)
ob = bpy.data.objects.new("SM_AshCompost_Haufen", me)
bpy.context.collection.objects.link(ob)
ob.data.materials.append(bpy.data.materials.new("M_Erde"))
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                         mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
d = ob.dimensions
print(f"ASH-KOMPOST exportiert {OUT}: {d.x / CM:.0f} x {d.y / CM:.0f} x {d.z / CM:.0f} cm, {len(me.polygons)} Flächen")
