# Blender (Hintergrund): Steinmörser und Holzstößel für die Station Mörser (Kapitel 16, S7even 29.10.: Stationen bekommen eigene Modelle;
# der Porzellan-Mörser aus Fantasy Interior passte nicht). Mörser: gedrehte Schale aus Granit, 48 cm breit, 28 cm hoch, Mulde 30 cm breit und
# 18 cm tief, Außenseite leicht uneben. Stößel: gedrehter Holzkolben, 39 cm lang, unten 10 cm dick. Zwei Dateien, damit der Stößel in Ash
# ein eigenes Bauteil sein kann. Materialslots: M_Stein (Mörser), M_Holz (Stößel). UV: Würfelprojektion, 1 Kachel = 1 m. Pivot unten Mitte.
# Export: Tools/blender/out/SM_AshMortar_Schale.fbx, SM_AshMortar_Stoessel.fbx. Aufruf:
#   "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_moerser.py
import math
import os

import bmesh
import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
CM = 0.01


def gedreht(name, profil, mat, rau, schritte=64):
    """Profil (r, z in cm, von der Achse unten bis zur Achse oben) um Z drehen; rau = Beulen der Außenseite in cm."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bm = bmesh.new()
    ringe = []
    for r, z in profil:
        ring = []
        for i in range(schritte):
            a = 2 * math.pi * i / schritte
            p = Vector((math.cos(a), math.sin(a), 0))
            d = noise.noise(Vector((p.x * 3, p.y * 3, z * 0.15))) * rau if r > 1 else 0
            ring.append(bm.verts.new(((r + d) * p.x * CM, (r + d) * p.y * CM, z * CM)))
        ringe.append(ring)
    for r1, r2 in zip(ringe, ringe[1:]):
        for i in range(schritte):
            bm.faces.new((r1[i], r1[(i + 1) % schritte], r2[(i + 1) % schritte], r2[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)              # Ringe mit r = 0 fallen zur Spitze zusammen
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for lp in f.loops:
            lp[uvl].uv = (lp.vert.co[a], lp.vert.co[b])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(bpy.data.materials.new(mat))
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
    out = os.path.join(HERE, "out", name + ".fbx")
    bpy.ops.export_scene.fbx(filepath=out, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                             mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    d = ob.dimensions
    print(f"ASH-MOERSER {name}: {d.x / CM:.0f} x {d.y / CM:.0f} x {d.z / CM:.0f} cm, {len(me.polygons)} Flächen")


# außen von unten nach oben, über den Rand, innen hinunter zur Mitte der Mulde
gedreht("SM_AshMortar_Schale", [(0, 0), (19, 0), (21.5, 1.5), (22, 3), (21, 5), (22.5, 9), (24, 18), (24, 25), (23, 27.5), (21, 28), (16, 28),
                                (15, 26.5), (14.5, 22), (13, 16), (10, 12.5), (5, 10.5), (0, 10)], "M_Stein", 0.6)
gedreht("SM_AshMortar_Stoessel", [(0, 0), (3.5, 0.3), (5, 2), (5, 6), (4.2, 11), (3, 18), (2.6, 30), (3, 36), (2.4, 38.5), (0, 39)], "M_Holz", 0.15, 32)
