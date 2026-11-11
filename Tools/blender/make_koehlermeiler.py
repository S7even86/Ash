# Blender (Hintergrund): Kuppel des Köhlermeilers für Ash (Kapitel 16, S7even 29.10.: Konzeptblatt „Perspektive/Vorne/Oben/Seite“, Lehmkuppel).
# Nur die Lehmkuppel, 260 cm breit, 120 cm hoch, leicht beulig, mit Bogenöffnung vorn (−Y, 48 breit, Scheitel 76 hoch, 50 tief),
# vier Zuglöchern am Fuß (16 × 18 cm) und Rauchloch oben (kein Erdring: dessen Seitenflächen wurden in Ash schwarz). Die Steine setzt Tools/archiv-altes-ash/build_koehlermeiler.py in Ash
# aus fertigen Steinmodellen (S7even 29.10.: Steine aus einfachen Kugeln wirkten zu grob).
# Pivot unten Mitte, Vorderseite -Y. Materialslots: M_Lehm, M_Russ (Innenseiten der Öffnungen).
# UVs: Würfelprojektion, 1 Kachel = 100 cm. Export: Tools/blender/out/SM_AshCharcoalKiln_Kuppel.fbx (Meter, +Z oben).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_koehlermeiler.py
import math
import os

import bmesh
import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "SM_AshCharcoalKiln_Kuppel.fbx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
CM = 0.01
M_LEHM, M_RUSS = bpy.data.materials.new("M_Lehm"), bpy.data.materials.new("M_Russ")
R, H = 130.0, 120.0                     # Kuppel: Radius am Fuß, Höhe (cm)
ZUG = [math.radians(a) for a in (-145, -35, 35, 145)]


def aktiv(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def cut(dome, cutter):
    cutter.data.materials.append(M_RUSS)
    aktiv(dome)
    m = dome.modifiers.new("Cut", "BOOLEAN")
    m.operation, m.object, m.solver, m.material_mode = "DIFFERENCE", cutter, "EXACT", "TRANSFER"
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter)


# --- Kuppel: halbes Ellipsoid mit Boden, Lehm leicht beulig -------------------------------------------------------------
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=1.0)
for v in bm.verts:
    v.co = Vector((v.co.x * R * CM, v.co.y * R * CM, v.co.z * H * CM))
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
for v in bm.verts:
    if v.co.z > 0.02:
        n = v.co.normalized()
        v.co += n * (noise.noise(v.co * 3.0) * 0.03 + noise.noise(v.co * 11.0) * 0.008)
me = bpy.data.meshes.new("Kuppel")
bm.to_mesh(me)
dome = bpy.data.objects.new("SM_AshCharcoalKiln_Kuppel", me)
bpy.context.collection.objects.link(dome)
dome.data.materials.append(M_LEHM)
bpy.ops.mesh.primitive_cube_add(location=(0, (-R + 25) * CM, 38 * CM))
c = bpy.context.object; c.scale = (24 * CM, 50 * CM, 20 * CM)
cut(dome, c)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=24 * CM, depth=100 * CM, location=(0, (-R + 25) * CM, 52 * CM), rotation=(math.pi / 2, 0, 0))
cut(dome, bpy.context.object)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=9 * CM, depth=50 * CM, location=(0, 0, H * CM))
cut(dome, bpy.context.object)
for a in ZUG:
    bpy.ops.mesh.primitive_cube_add(location=(R * math.cos(a) * CM, R * math.sin(a) * CM, 9 * CM), rotation=(0, 0, a))
    c = bpy.context.object; c.scale = (30 * CM, 8 * CM, 9 * CM)
    cut(dome, c)
aktiv(dome)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.cube_project(cube_size=1.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")
keep = [0 if dome.material_slots[p.material_index].material.name.startswith("M_Lehm") else 1 for p in dome.data.polygons]
dome.data.materials.clear()
dome.data.materials.append(M_LEHM)
dome.data.materials.append(M_RUSS)
for p, k in zip(dome.data.polygons, keep):
    p.material_index = k
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                         mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
d = dome.dimensions
print(f"ASH-KOEHLER exportiert {OUT}: {d.x / CM:.1f} x {d.y / CM:.1f} x {d.z / CM:.1f} cm, {len(dome.data.polygons)} Flächen")
