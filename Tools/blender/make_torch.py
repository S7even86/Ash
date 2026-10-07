# Blender (Hintergrund): einfache Stufe-1-Fackel für Ash (S7even 07.10., Vorbild-Bild: Stoffkopf, Stoffgriff, krummer Stock).
# Krummer Holzstock mit zwei Astansätzen, Griff aus Stoffwicklung, schmaler Kopf aus drei überlappenden Stofflagen mit
# ausgefranster Oberkante, Stockspitze schaut oben heraus. Maße wie die bisherige Hand-Fackel Fantasy Bundle SM_Torch01
# (103 cm hoch, Pivot in der Mitte, Kopf oben), damit Flamme/Licht von BP_UsableItem_Torch und die Haltung passen.
# Materialslots: Holz, Stoff (Kopf; neu/verkohlt tauscht in Ash nur dieses Material), Griff. UVs zylindrisch, Kachel 20 cm.
# Export: Tools/blender/out/SM_AshTorch_001.fbx (Meter, +Z oben).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_torch.py
import math
import os
import random

import bmesh
import bpy

random.seed(11)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "SM_AshTorch_001.fbx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
CM = 0.01
Z0, Z1 = -51.5, 51.5
TILE = 20.0
BEND = 1.6


def bend_x(z):
    return BEND * math.sin(math.pi * (z - Z0) / (Z1 - Z0)) + 0.4 * math.sin(z / 9.0)


def lathe(name, profile, sides, mat, wobble=0.0, ragged_top=0.0, ragged_bottom=0.0, caps=True, twist=0.0):
    """Drehkörper aus (z, r)-Profil um die gebogene Stockachse; ragged_* = zufällige Höhe der Randringe (ausgefranst)."""
    bm = bmesh.new()
    rings = []
    last = len(profile) - 1
    for k, (z, r) in enumerate(profile):
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides + twist * k
            rr = r * (1 + wobble * (random.random() - 0.5))
            zz = z + (ragged_top * random.random() if k == last else 0) - (ragged_bottom * random.random() if k == 0 else 0)
            ring.append(bm.verts.new(((bend_x(zz) + rr * math.cos(a)) * CM, rr * math.sin(a) * CM, zz * CM)))
        rings.append(ring)
    uv = bm.loops.layers.uv.new("UVMap")
    for k in range(last):
        for i in range(sides):
            j = (i + 1) % sides
            f = bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
            for loop, (ii, kk) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))):
                loop[uv].uv = (ii / sides * (2 * math.pi * profile[kk][1]) / TILE, loop.vert.co.z / CM / TILE)
    if caps:
        for ring, top in ((rings[0], False), (rings[-1], True)):
            f = bm.faces.new(ring if top else list(reversed(ring)))
            for loop in f.loops:
                loop[uv].uv = (loop.vert.co.x / CM / TILE + 0.5, loop.vert.co.y / CM / TILE + 0.5)
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    if not caps:   # offene Stofflagen: beidseitig sichtbar machen (Rückseite als zweite Schale)
        mod = ob.modifiers.new("Dicke", "SOLIDIFY")
        mod.thickness = 0.25 * CM
    return ob


def twig(z, angle, length, r):
    """kurzer Astansatz: Kegel schräg nach oben aus dem Stock"""
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r * CM, radius2=r * 0.35 * CM, depth=length * CM)
    ob = bpy.context.active_object
    ob.rotation_euler = (0, math.radians(55), angle)
    d = (math.cos(angle) * math.sin(math.radians(55)), math.sin(angle) * math.sin(math.radians(55)))
    ob.location = ((bend_x(z) + d[0] * (1.8 + length / 2)) * CM, d[1] * (1.8 + length / 2) * CM, (z + length * 0.28) * CM)
    ob.data.materials.append(wood)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return ob


wood, cloth, grip = bpy.data.materials.new("M_Holz"), bpy.data.materials.new("M_Stoff"), bpy.data.materials.new("M_Griff")
stick = lathe("Stock", [(Z0, 1.7), (Z0 + 1.5, 2.0)] + [(z, 2.0 + 0.4 * (z - Z0) / 100) for z in range(-48, 50, 4)] + [(50.8, 1.6), (Z1, 0.8)],
              10, wood, wobble=0.16)
twig(5, 0.6, 3.5, 0.7)
twig(-2, 3.6, 2.5, 0.55)
# Griff: Stoffwicklung unten, schräg gewickelt, unten/oben ausgefranst
lathe("Griff", [(-42, 2.45), (-38, 2.75), (-26, 2.7), (-14, 2.8), (-10, 2.5)], 12, grip, wobble=0.12, ragged_top=2.5, ragged_bottom=3.0, caps=False, twist=0.25)
# Kopf: drei Stofflagen, außen kürzer und weiter, Oberkante ausgefranst
lathe("Kopf_innen", [(26, 2.6), (28, 3.3), (34, 3.5), (42, 3.6), (48, 3.4), (49.5, 2.6)], 14, cloth, wobble=0.15, ragged_top=1.5)
lathe("Kopf_mitte", [(29, 3.6), (36, 3.95), (43, 4.0), (48.5, 3.7)], 14, cloth, wobble=0.18, ragged_top=3.0, ragged_bottom=1.5, caps=False, twist=0.3)
lathe("Kopf_aussen", [(31, 4.0), (37, 4.35), (42, 4.3), (45, 4.1)], 14, cloth, wobble=0.2, ragged_top=3.5, ragged_bottom=2.5, caps=False, twist=-0.25)

bpy.ops.object.select_all(action="SELECT")
bpy.context.view_layer.objects.active = stick
for ob in bpy.context.selected_objects:
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
bpy.context.view_layer.objects.active = stick
bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
ob.name = "SM_AshTorch_001"
# Slots zusammenfassen: alle Holz-/Stoff-Kopien auf zwei Slots
names = [s.material.name.split(".")[0] for s in ob.material_slots]
order = ["M_Holz", "M_Stoff", "M_Griff"]
keep = [order.index(names[p.material_index]) for p in ob.data.polygons]   # vor clear() merken – clear setzt alle Indizes auf 0
ob.data.materials.clear()
for m in (wood, cloth, grip):
    ob.data.materials.append(m)
for p, k in zip(ob.data.polygons, keep):
    p.material_index = k
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                         mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
d = ob.dimensions
print(f"ASH-TORCH exportiert {OUT}: {d.x / CM:.1f} x {d.y / CM:.1f} x {d.z / CM:.1f} cm, {len(ob.data.polygons)} Flächen, Slots {[m.name for m in ob.data.materials]}")
