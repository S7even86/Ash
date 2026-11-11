# UV-Punkt -> 3D-Lage am Körper (27.10., Tattoo-Motive): welche Insel ist Brust/Rücken, wo ist oben.
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/uv_lage.py -- <koerper.fbx> u,v u,v ...
# Körper-UV liegt in Kachel 1002 (u 1..2) -> Kachel abziehen wie kleidung_masken.py.
# Ausgabe je Punkt: UV, 3D (x, y, z in cm, Ruhelage) – y < 0 = vorn (MetaHuman schaut nach -Y), z = Höhe.
import sys

import bpy
from mathutils import Vector
from mathutils.geometry import barycentric_transform, intersect_point_tri_2d

args = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=args[0])
ob = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))
me = ob.data
me.calc_loop_triangles()
uvl = me.uv_layers.active.data
mw = ob.matrix_world
tris = [([Vector((uvl[l].uv[0] % 1.0, uvl[l].uv[1] % 1.0, 0)) for l in t.loops], [mw @ me.vertices[v].co for v in t.vertices]) for t in me.loop_triangles]
for a in args[1:]:
    u, v = (float(x) for x in a.split(","))
    p = Vector((u, 1.0 - v, 0))   # Bild-v (oben 0) -> Blender-UV (unten 0)
    hit = None
    for uv, co in tris:
        if intersect_point_tri_2d(p, uv[0], uv[1], uv[2]):
            hit = barycentric_transform(p, uv[0], uv[1], uv[2], co[0], co[1], co[2]); break
    print("UVLAGE", a, "->", None if hit is None else tuple(round(c * 100 if max(abs(x) for x in hit) < 5 else c, 1) for c in hit))
