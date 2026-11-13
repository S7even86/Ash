# Blender (Hintergrund): Schneiderbank für Ash (Kapitel 16, S7even 29.10.: Konzeptblatt „Perspektive/Vorne/Oben/Seite“).
# Schwerer Tisch 160 × 75 cm, Arbeitshöhe 86 cm: Platte aus drei dicken Bohlen mit Eisenplatten an den Ecken, vier Vierkantbeine,
# Zarge mit zwei Schubladen (Eisengriffe), unten eine Bretterablage auf Riegeln, Eisenwinkel an den Verbindungen.
# Darauf: zwei Garnrollen, Nadelkissen, Holzmaß (rotes Tuch 29.10. auf Wunsch entfernt); auf der Ablage drei gefaltete Stoffe.
# Pivot unten Mitte, Vorderseite -Y. Materialslots: M_Holz, M_Eisen, M_Leinen, M_Stoff_Rot, M_Stoff_Gruen.
# UVs: Würfelprojektion, 1 Kachel = 100 cm. Export: Tools/blender/out/SM_AshTailorBench_001.fbx (Meter, +Z oben).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_schneiderbank.py [-- --preview]
#   --preview rendert zusätzlich Tools/blender/out/SM_AshTailorBench_001_vorschau.png (Cycles, CPU).
import math
import os
import random
import sys

import bpy

random.seed(11)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "SM_AshTailorBench_001.fbx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
CM = 0.01
MATS = {n: bpy.data.materials.new(n) for n in ("M_Holz", "M_Eisen", "M_Leinen", "M_Stoff_Rot", "M_Stoff_Gruen")}
M_HOLZ, M_EISEN, M_LEINEN, M_ROT, M_GRUEN = MATS.values()
parts = []


def finish(o, mat, bevel=0.6):
    o.data.materials.append(mat)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if bevel:
        b = o.modifiers.new("Bevel", "BEVEL")
        b.width, b.segments, b.limit_method = bevel * CM, 2, "ANGLE"
        bpy.ops.object.modifier_apply(modifier=b.name)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=1.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    parts.append(o)
    return o


def box(cx, cy, cz, sx, sy, sz, mat=M_HOLZ, rot=(0, 0, 0), bevel=0.6, jitter=0.0):
    """Balken/Brett, Mitte (cx,cy,cz) in cm; jitter = zufälliger Dreh (Grad) für unebene Bretter."""
    bpy.ops.mesh.primitive_cube_add(location=(cx * CM, cy * CM, cz * CM))
    o = bpy.context.object
    o.scale = (sx * CM / 2, sy * CM / 2, sz * CM / 2)
    o.rotation_euler = [math.radians(a + random.uniform(-jitter, jitter)) for a in rot]
    return finish(o, mat, bevel)


def zyl(cx, cy, cz, r, l, mat, rot=(0, 0, 0), sides=12, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=r * CM, depth=l * CM, location=(cx * CM, cy * CM, cz * CM))
    o = bpy.context.object
    o.rotation_euler = [math.radians(a) for a in rot]
    return finish(o, mat, bevel)


# --- Maße ------------------------------------------------------------------------------------------------------------
W, D, TOP = 160.0, 75.0, 86.0
LX, LY = W / 2 - 9, D / 2 - 9                                              # Beinmitten (Platte steht 4 cm über)
# --- Platte: drei Bohlen, 7 cm dick, Eisenplatten an den Ecken -------------------------------------------------------
for y in (-D / 3, 0.0, D / 3):
    box(random.uniform(-0.6, 0.6), y, TOP - 3.5 + random.uniform(-0.2, 0.2), W, D / 3 - 0.6, 7, jitter=0.25, bevel=0.9)
for sx in (-1, 1):
    for sy in (-1, 1):
        box(sx * (W / 2 - 6), sy * (D / 2 - 6), TOP + 0.15, 5, 5, 0.5, mat=M_EISEN, bevel=0.15)
# --- Beine 10 × 10 ---------------------------------------------------------------------------------------------------
for sx in (-1, 1):
    for sy in (-1, 1):
        box(sx * LX, sy * LY, (TOP - 7) / 2, 10, 10, TOP - 7, jitter=0.3, bevel=1.0)
# --- Zarge mit zwei Schubladen vorn ------------------------------------------------------------------------------------
Z_Z = TOP - 7 - 8                                                           # Mitte der 16 cm hohen Zarge
box(0, LY + 2, Z_Z, 2 * LX - 10, 4, 16)                                     # hinten
for sx in (-1, 1):
    box(sx * (LX + 2), 0, Z_Z, 4, 2 * LY - 10, 16)                          # Seiten
box(0, -LY - 2, Z_Z + 7, 2 * LX - 10, 4, 2)                                 # vorn: Rahmen oben
box(0, -LY - 2, Z_Z - 7, 2 * LX - 10, 4, 2)                                 # vorn: Rahmen unten
box(0, -LY - 2, Z_Z, 4, 4, 12)                                              # Mittelsteg
for sx in (-1, 1):
    fx = sx * (LX - 5) / 2
    box(fx, -LY - 3.6, Z_Z, LX - 9, 2.4, 11.6, jitter=0.3)                 # Schubladenfront
    box(fx, -LY - 4.95, Z_Z + 0.5, 11, 0.3, 3.2, mat=M_EISEN, bevel=0.1)   # Griffplatte
    for gx in (-4, 4):
        zyl(fx + gx, -LY - 6.2, Z_Z + 0.5, 0.45, 2.6, M_EISEN, rot=(90, 0, 0), sides=8)
    zyl(fx, -LY - 7.4, Z_Z - 1.0, 0.55, 9, M_EISEN, rot=(0, 90, 0), sides=8)  # Bügel hängt leicht nach unten
    for gx in (-4, 4):
        zyl(fx + gx, -LY - 7.2, Z_Z - 0.2, 0.45, 2.0, M_EISEN, sides=8)
# --- Untere Ablage: Riegel rundum, Bretter darauf ----------------------------------------------------------------------
Z_R = 14.0
for sy in (-1, 1):
    box(0, sy * LY, Z_R, 2 * LX - 10, 6, 8)
for sx in (-1, 1):
    box(sx * LX, 0, Z_R, 6, 2 * LY - 10, 8)
for y in (-LY + 6.5, -LY / 3 + 1, LY / 3 - 1, LY - 6.5):
    box(0, y, Z_R + 5.5, 2 * LX + 4, (2 * LY - 6) / 4 - 0.5, 3, jitter=0.3)
# --- Eisenwinkel an den Beinen (Zarge und Riegel), außen vorn und seitlich ---------------------------------------------
for sx in (-1, 1):
    for sy in (-1, 1):
        for z in (Z_Z, Z_R):
            box(sx * LX, sy * (LY + 5.15), z, 4.5, 0.4, 4.5, mat=M_EISEN, bevel=0.1)
            box(sx * (LX + 5.15), sy * LY, z, 0.4, 4.5, 4.5, mat=M_EISEN, bevel=0.1)
# --- Kleinkram oben: Garnrollen, Nadelkissen, Holzmaß -----------------------------------------------------------------
for x, garn in ((-64, M_LEINEN), (-57, M_ROT)):
    zyl(x, -15, TOP + 3.5, 1.1, 7, M_HOLZ, sides=10)                        # Rollenkern
    for z in (TOP + 0.4, TOP + 6.6):
        zyl(x, -15, z, 2.2, 0.8, M_HOLZ, sides=14)                          # Rand oben/unten
    zyl(x, -15, TOP + 3.5, 1.9, 5.4, garn, sides=14)                        # Garn
zyl(-44, -14, TOP + 0.8, 4.8, 1.6, M_HOLZ, sides=16)                        # Nadelkissen: Holzfuß
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=4.5 * CM, location=(-44 * CM, -14 * CM, (TOP + 2.2) * CM))
k = bpy.context.object
k.scale = (1, 1, 0.65)
finish(k, M_LEINEN, bevel=0)
for i in range(7):
    a = 2 * math.pi * i / 7
    zyl(-44 + 2.6 * math.cos(a), -14 + 2.6 * math.sin(a), TOP + 5.4, 0.15, 2.4, M_EISEN, rot=(math.cos(a) * 15, -math.sin(a) * 15, 0), sides=5)
box(-50, -24, TOP + 0.3, 62, 3.5, 0.6, rot=(0, 0, 7), bevel=0.15)          # Holzmaß
# --- Gefaltete Stoffe auf der Ablage links --------------------------------------------------------------------------
z = Z_R + 7
for mat, h in ((M_LEINEN, 3.6), (M_GRUEN, 3.2), (M_LEINEN, 3.8)):
    box(-42 + random.uniform(-1.5, 1.5), -6 + random.uniform(-1.5, 1.5), z + h / 2, 42, 32, h, mat=mat, rot=(0, 0, random.uniform(-3, 3)), bevel=1.3)
    z += h

# --- Zusammenfügen, Slots ordnen, Export ----------------------------------------------------------------------------
bpy.ops.object.select_all(action="DESELECT")
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
ob.name = "SM_AshTailorBench_001"
order = list(MATS)
keep = [order.index(ob.material_slots[p.material_index].material.name.split(".")[0]) for p in ob.data.polygons]
ob.data.materials.clear()
for m in MATS.values():
    ob.data.materials.append(m)
for p, k in zip(ob.data.polygons, keep):
    p.material_index = k
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                         mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
d = ob.dimensions
print(f"ASH-SCHNEIDER exportiert {OUT}: {d.x / CM:.1f} x {d.y / CM:.1f} x {d.z / CM:.1f} cm, {len(ob.data.polygons)} Flächen, Slots {list(MATS)}")

ICON = "--icon" in sys.argv   # Inventar-Symbol 256 px, freigestellt (render_icons.py liefert auf L_AshTests_V2 nur Schwarz)
if "--preview" in sys.argv or ICON:
    T = "J:/Lager/_Sicherung/AshLager_alt/Import/2026-10-07/primal_hunter/"

    def img(p, data=False):
        i = bpy.data.images.load(p)
        i.colorspace_settings.name = "Non-Color" if data else "sRGB"
        return i

    M_HOLZ.use_nodes = True
    nt = M_HOLZ.node_tree
    b = nt.nodes["Principled BSDF"]
    c = nt.nodes.new("ShaderNodeTexImage"); c.image = img(T + "WoodStick_D.jpg")
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 1.0
    mix.inputs[7].default_value = (0.85, 0.66, 0.42, 1)
    nt.links.new(c.outputs[0], mix.inputs[6]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    r = nt.nodes.new("ShaderNodeTexImage"); r.image = img(T + "WoodStick_R.jpeg", True)
    nt.links.new(r.outputs[0], b.inputs["Roughness"])
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = img(T + "WoodStick_N.jpg", True)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.5
    nt.links.new(n.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    for m, farbe, rau, metall in ((M_EISEN, (0.05, 0.045, 0.04, 1), 0.6, 1.0), (M_LEINEN, (0.19, 0.16, 0.11, 1), 0.95, 0.0),
                                  (M_ROT, (0.11, 0.012, 0.014, 1), 0.95, 0.0), (M_GRUEN, (0.045, 0.06, 0.03, 1), 0.95, 0.0)):
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = farbe, rau, metall
    if not ICON:
        bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
        floor = bpy.context.object
        fm = bpy.data.materials.new("Boden"); fm.use_nodes = True
        fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.34, 0.32, 1)
        floor.data.materials.append(fm)
    bpy.ops.object.light_add(type="SUN", location=(3, -4, 6), rotation=(math.radians(50), math.radians(15), math.radians(35)))
    bpy.context.object.data.energy = 4
    bpy.ops.object.light_add(type="AREA", location=(-3, -3, 3))
    bpy.context.object.data.energy, bpy.context.object.data.size = 400, 3
    bpy.context.object.rotation_euler = (math.radians(55), 0, math.radians(-45))
    bpy.ops.object.camera_add(location=(-1.55, -2.45, 1.75), rotation=(math.radians(66), 0, math.radians(-32)))
    cam = bpy.context.object
    cam.data.lens = 40
    sc = bpy.context.scene
    sc.camera = cam
    sc.world = bpy.data.worlds.new("W"); sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.5, 0.5, 1)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 96, True
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    sc.render.filepath = OUT.replace(".fbx", "_vorschau.png")
    if ICON:
        sc.render.resolution_x = sc.render.resolution_y = 256
        sc.render.film_transparent = True
        sc.render.image_settings.color_mode = "RGBA"
        cam.data.lens = 50
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.update()
        import mathutils
        mitte = sum((ob.matrix_world @ mathutils.Vector(c) for c in ob.bound_box), mathutils.Vector()) / 8
        richtung = (cam.location - mitte).normalized()
        cam.location = mitte + richtung * 2.6
        sc.render.filepath = os.path.join(HERE, "out", "T_AshIcon_Ash_Build_TailorBench.png")
    bpy.ops.render.render(write_still=True)
    print("ASH-SCHNEIDER Vorschau", sc.render.filepath)
