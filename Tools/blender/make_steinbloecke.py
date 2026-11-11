# Blender (Hintergrund): Werksteine für die Steinmetzbank (Kapitel 16, S7even 29.10.: „in guter Quali“).
# Zwei Blöcke mit gebrochenen Kanten und ein Splitter-Häufchen: SM_AshMason_Roh (bossiert, stark uneben, Werkstück auf der Bank),
# SM_AshMason_Glatt (fertig behauen, leicht uneben, gestapelt neben der Bank), SM_AshMason_Splitter (Abschlag unter der Bank). Material setzt Tools/archiv-altes-ash/build_steinmetzbank.py in Ash
# (Brushify-Granit MI_Stone_02, S7even 29.10.). UV als Würfel-Projektion, 1 Kachel = 1 m. Pivot unten Mitte. Export: Tools/blender/out/SM_AshMason_*.fbx
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_steinbloecke.py
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
CM = 0.01


def block(name, gx, gy, gz, rau, fase, seed):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((gx * CM, gy * CM, gz * CM)), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=fase * CM, segments=3, profile=0.6, affect="EDGES")
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=6, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    o = Vector((seed * 7.1, seed * 3.3, seed * 1.9))
    for v in bm.verts:                                   # Oberfläche: große Beulen + feine Hiebspuren, entlang der Normalen
        p = v.co / CM
        d = noise.noise(p * 0.06 + o) * rau + noise.noise(p * 0.35 + o) * rau * 0.25
        v.co += v.normal * d * CM
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:                                   # Würfel-Projektion nach der Hauptrichtung der Fläche
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for lp in f.loops:
            lp[uvl].uv = (lp.vert.co[a], lp.vert.co[b])
    zmin = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= zmin
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(bpy.data.materials.new("M_Stein"))
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    out = os.path.join(HERE, "out", name + ".fbx")
    bpy.ops.export_scene.fbx(filepath=out, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                             mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    d = ob.dimensions
    print(f"ASH-STEIN {name}: {d.x / CM:.0f} x {d.y / CM:.0f} x {d.z / CM:.0f} cm, {len(me.polygons)} Flächen")


def splitter(name, n, rx, ry, seed):
    """Häufchen Steinsplitter: n kantige Scherben (verbeulte Würfel, flach), dicht in der Mitte, locker am Rand eines Ovals rx × ry cm."""
    import random
    random.seed(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    for i in range(n):
        r, a = random.random() ** 0.7, random.uniform(0, 2 * math.pi)
        x, y = math.cos(a) * r * rx, math.sin(a) * r * ry
        g = random.uniform(2.0, 7.0) * (1.3 - 0.6 * r)                     # größere Stücke eher in der Mitte
        geo = bmesh.ops.create_cube(bm, size=1.0)
        vs = geo["verts"]
        for v in vs:                                                        # jede Ecke anders: Scherbe statt Würfel
            v.co = Vector((v.co.x * g * random.uniform(0.7, 1.5), v.co.y * g * random.uniform(0.5, 1.2), v.co.z * g * random.uniform(0.25, 0.5)))
        rot = Matrix.Rotation(random.uniform(0, 6.3), 3, "Z") @ Matrix.Rotation(random.uniform(-0.4, 0.4), 3, "X")
        z = (1 - r) * 2.5                                                   # Mitte etwas aufgehäuft
        for v in vs:
            v.co = (rot @ v.co + Vector((x, y, z + g * 0.15))) * CM
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    for f in bm.faces:
        n_ = f.normal
        ax = max(range(3), key=lambda i: abs(n_[i]))
        a_, b_ = [(1, 2), (0, 2), (0, 1)][ax]
        for lp in f.loops:
            lp[uvl].uv = (lp.vert.co[a_], lp.vert.co[b_])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(bpy.data.materials.new("M_Stein"))
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    out = os.path.join(HERE, "out", name + ".fbx")
    bpy.ops.export_scene.fbx(filepath=out, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                             mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    print(f"ASH-STEIN {name}: {n} Splitter, {len(me.polygons)} Flächen")


block("SM_AshMason_Roh", 52, 36, 30, 3.2, 3.5, 1)
block("SM_AshMason_Glatt", 48, 30, 26, 0.35, 1.2, 2)
splitter("SM_AshMason_Splitter", 70, 55, 35, 3)
