# Blender (Hintergrund): Schacht des Schmelzofens als Rennofen für Ash (Kapitel 16, S7even 29.10.: „wir tauschen beides aus“, Esse gestrichen).
# Hoher Lehmschacht, 175 cm, unten 92 cm breit, oben 52 cm, leicht beulig; oben offen (Gicht, Ø 32 cm, 55 cm tief), vorn (−Y) ein Bogen
# zum Abstechen der Schlacke (32 breit, Scheitel 40 hoch), seitlich (+X) das Düsenloch mit schräg nach unten zeigendem Tonrohr für den Blasebalg.
# Steinsockel, Schlacke und Holzkohle setzt Tools/archiv-altes-ash/build_rennofen.py in Ash aus fertigen Modellen (wie beim Köhlermeiler).
# Pivot unten Mitte. Materialslots: M_Lehm, M_Russ (Innenseiten der Öffnungen). UVs: Würfelprojektion, 1 Kachel = 100 cm.
# Export: Tools/blender/out/SM_AshFurnace_Schacht.fbx (Meter, +Z oben). In Ash liegt −Y auf +Y: build_rennofen.py dreht um 180°.
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_rennofen.py
import math
import os

import bmesh
import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "SM_AshFurnace_Schacht.fbx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
CM = 0.01
M_LEHM, M_RUSS = bpy.data.materials.new("M_Lehm"), bpy.data.materials.new("M_Russ")
H, SEG = 175.0, 72


def radius(z):
    """Schacht: unten breit (46 cm), nach oben schlanker (26 cm), mit leichtem Bauch über dem Fuß."""
    t = z / H
    return 46 - 20 * t ** 1.15 + 3 * math.sin(math.pi * min(1.0, t * 1.6))


def aktiv(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def cut(obj, cutter):
    cutter.data.materials.append(M_RUSS)
    aktiv(obj)
    m = obj.modifiers.new("Cut", "BOOLEAN")
    m.operation, m.object, m.solver, m.material_mode = "DIFFERENCE", cutter, "EXACT", "TRANSFER"
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter)


# --- Schacht: Ringe von unten nach oben, Lehm beulig, Boden und Deckel geschlossen ---------------------------------------
bm = bmesh.new()
ringe = []
z = 0.0
while z <= H + 0.01:
    r = []
    for i in range(SEG):
        a = 2 * math.pi * i / SEG
        p = Vector((math.cos(a), math.sin(a), 0))
        rr = radius(z) + (noise.noise(Vector((p.x * 2.2, p.y * 2.2, z * 0.035))) * 1.6 + noise.noise(Vector((p.x * 7, p.y * 7, z * 0.12))) * 0.5 if 2 < z < H - 2 else 0)
        r.append(bm.verts.new((p.x * rr * CM, p.y * rr * CM, z * CM)))
    ringe.append(r)
    z += 5.0
for r1, r2 in zip(ringe, ringe[1:]):
    for i in range(SEG):
        bm.faces.new((r1[i], r1[(i + 1) % SEG], r2[(i + 1) % SEG], r2[i]))
bm.faces.new(list(reversed(ringe[0])))
bm.faces.new(ringe[-1])
me = bpy.data.meshes.new("Schacht")
bm.to_mesh(me)
ofen = bpy.data.objects.new("SM_AshFurnace_Schacht", me)
bpy.context.collection.objects.link(ofen)
ofen.data.materials.append(M_LEHM)

# Gicht oben, Bogen vorn, Düsenloch seitlich
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=16 * CM, depth=110 * CM, location=(0, 0, H * CM))
cut(ofen, bpy.context.object)
bpy.ops.mesh.primitive_cube_add(location=(0, -40 * CM, 12 * CM))
c = bpy.context.object; c.scale = (16 * CM, 30 * CM, 12 * CM)
cut(ofen, c)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=16 * CM, depth=60 * CM, location=(0, -40 * CM, 24 * CM), rotation=(math.pi / 2, 0, 0))
cut(ofen, bpy.context.object)
bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=5 * CM, depth=40 * CM, location=(40 * CM, 0, 34 * CM), rotation=(0, math.pi / 2, 0))
cut(ofen, bpy.context.object)

# Tonrohr (Düse) für den Blasebalg: schräg nach unten in das Düsenloch
bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=6.5 * CM, depth=46 * CM, location=(56 * CM, 0, 40 * CM), rotation=(0, math.radians(90 - 14), 0))
rohr = bpy.context.object
rohr.data.materials.append(M_LEHM)
bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=4 * CM, depth=60 * CM, location=(56 * CM, 0, 40 * CM), rotation=(0, math.radians(90 - 14), 0))
cut(rohr, bpy.context.object)
aktiv(ofen)
rohr.select_set(True)
bpy.ops.object.join()

bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.cube_project(cube_size=1.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")
keep = [0 if ofen.material_slots[p.material_index].material.name.startswith("M_Lehm") else 1 for p in ofen.data.polygons]
ofen.data.materials.clear()
ofen.data.materials.append(M_LEHM)
ofen.data.materials.append(M_RUSS)
for p, k in zip(ofen.data.polygons, keep):
    p.material_index = k
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                         mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
d = ofen.dimensions
print(f"ASH-RENNOFEN exportiert {OUT}: {d.x / CM:.1f} x {d.y / CM:.1f} x {d.z / CM:.1f} cm, {len(ofen.data.polygons)} Flächen")
