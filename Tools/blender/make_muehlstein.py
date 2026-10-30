# Blender (Hintergrund): Handmühle für die Station Mühlstein (Kapitel 16, S7even 30.10.: „Passt, bau das alles so“ – Mühlstein aus Granit wie
# Mörser und Steinmetzbank). Zwei gedrehte Mahlsteine (Läufer oben mit Einfüllloch, Bodenstein unten, je 62 cm breit), Holzgriff steht oben
# am Rand des Läufers. Materialslots: M_Stein (Steine), M_Holz (Griff). UV: Würfelprojektion, 1 Kachel = 1 m. Pivot unten Mitte.
# Export: Tools/blender/out/SM_AshMillstone_Steine.fbx (beide Steine), SM_AshMillstone_Griff.fbx. Die Funktion gedreht() stammt aus
# Tools/blender/make_moerser.py. Aufruf:
#   "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_muehlstein.py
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
    print(f"ASH-MUEHLSTEIN {name}: {d.x / CM:.0f} x {d.y / CM:.0f} x {d.z / CM:.0f} cm, {len(me.polygons)} Flächen")


# Bodenstein (0–13 cm) und Läufer (14–25 cm) als ein Profil: außen hoch, Fuge, Läufer mit Einfüllloch (Ø 10 cm) oben in der Mitte
gedreht("SM_AshMillstone_Steine", [(0, 0), (29, 0), (31, 1.5), (31, 11.5), (29.5, 13), (28, 13.2), (28, 13.8), (29.5, 14), (31, 15.5), (31, 23.5),
                                   (29.5, 25), (6, 25), (5, 23), (5, 14.5), (0, 14.5)], "M_Stein", 0.8)
gedreht("SM_AshMillstone_Griff", [(0, 0), (2.4, 0.3), (2.6, 4), (2.2, 20), (2.5, 26), (2.0, 28.5), (0, 29)], "M_Holz", 0.15, 24)
