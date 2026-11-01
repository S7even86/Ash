# Blender (Hintergrund): Alchemietisch für Ash (Kapitel 16, S7even 02.11.: Bild des Lager-Tischs „Medieval Alchemist“, Bauweise
# „Tisch wie Schneiderbank + Lager-Teile“). Gleiche Familie wie make_schneiderbank.py: Bohlenplatte mit Eisenplatten an den Ecken,
# Vierkantbeine, Zarge, Eisenwinkel. Tisch 180 × 80 cm, Arbeitshöhe 86 cm. Hinten links ein Aufsatz: Kästchen mit drei Schubladen,
# darauf ein Brett, auf gedrechselten Pfosten ein zweites, schmaleres Brett. Aus Blender dazu: vier Kerzen auf Eisenständern,
# aufgeschlagenes Buch, zwei Schriftrollen. Kolben, Ofen, Mörser, Flaschen kommen später aus dem Lager (Editor, Platz 17) und werden
# dort mit dem Tisch verschmolzen – rechte Tischhälfte und Brettmitte bleiben dafür frei.
# Pivot unten Mitte, Vorderseite -Y. Materialslots: M_Holz, M_Eisen, M_Papier, M_Wachs, M_Leder.
# UVs: Würfelprojektion, 1 Kachel = 100 cm. Export: Tools/blender/out/SM_AshAlchemyTable_001.fbx (Meter, +Z oben).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_alchemytable.py [-- --preview]
#   --preview rendert zusätzlich Tools/blender/out/SM_AshAlchemyTable_001_vorschau.png (Cycles, CPU).
import math
import os
import random
import sys

import bpy

random.seed(23)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "SM_AshAlchemyTable_001.fbx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
CM = 0.01
MATS = {n: bpy.data.materials.new(n) for n in ("M_Holz", "M_Eisen", "M_Papier", "M_Wachs", "M_Leder")}
M_HOLZ, M_EISEN, M_PAPIER, M_WACHS, M_LEDER = MATS.values()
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


def kugel(cx, cy, cz, r, mat, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=r * CM, location=(cx * CM, cy * CM, cz * CM))
    o = bpy.context.object
    o.scale = scale
    return finish(o, mat, bevel=0)


# --- Maße ------------------------------------------------------------------------------------------------------------
W, D, TOP = 180.0, 80.0, 86.0
LX, LY = W / 2 - 10, D / 2 - 10                                            # Beinmitten (Platte steht 5 cm über)
# --- Platte: drei Bohlen, 7 cm dick, Eisenplatten mit Nieten an den Ecken -------------------------------------------
for y in (-D / 3, 0.0, D / 3):
    box(random.uniform(-0.6, 0.6), y, TOP - 3.5 + random.uniform(-0.2, 0.2), W, D / 3 - 0.6, 7, jitter=0.25, bevel=0.9)
for sx in (-1, 1):
    for sy in (-1, 1):
        px, py = sx * (W / 2 - 8), sy * (D / 2 - 8)
        box(px, py, TOP + 0.2, 12, 12, 0.6, mat=M_EISEN, bevel=0.15)
        for nx in (-4, 4):
            for ny in (-4, 4):
                zyl(px + nx, py + ny, TOP + 0.7, 0.55, 0.5, M_EISEN, sides=8)
# --- Beine 10 × 10 ---------------------------------------------------------------------------------------------------
for sx in (-1, 1):
    for sy in (-1, 1):
        box(sx * LX, sy * LY, (TOP - 7) / 2, 10, 10, TOP - 7, jitter=0.3, bevel=1.0)
# --- Zarge rundum, 16 cm hoch ------------------------------------------------------------------------------------------
Z_Z = TOP - 7 - 8
for sy in (-1, 1):
    box(0, sy * (LY + 2), Z_Z, 2 * LX - 10, 4, 16)
for sx in (-1, 1):
    box(sx * (LX + 2), 0, Z_Z, 4, 2 * LY - 10, 16)
# --- Riegel unten: seitlich zwischen den Beinen, ein Längsbalken in der Mitte --------------------------------------------
Z_R = 16.0
for sx in (-1, 1):
    box(sx * LX, 0, Z_R, 6, 2 * LY - 10, 8)
box(0, 0, Z_R, 2 * LX - 10, 8, 8)
# --- Eisenwinkel an den Beinen (Zarge und Riegel), außen vorn und seitlich ---------------------------------------------
for sx in (-1, 1):
    for sy in (-1, 1):
        for z in (Z_Z, Z_R):
            box(sx * LX, sy * (LY + 5.15), z, 4.5, 0.4, 4.5, mat=M_EISEN, bevel=0.1)
            box(sx * (LX + 5.15), sy * LY, z, 0.4, 4.5, 4.5, mat=M_EISEN, bevel=0.1)

# --- Aufsatz hinten links: Kästchen mit drei Schubladen, Brett, Pfosten, oberes Brett --------------------------------------
AX0, AX1 = -84.0, 4.0                                                      # Außenkanten des Kästchens in x
AX = (AX0 + AX1) / 2
AY0, AY1 = 10.0, 36.0                                                      # Tiefe des Kästchens in y
AY = (AY0 + AY1) / 2
H_K = 14.0                                                                 # Kästchen-Höhe
for x in (AX0 + 1.5, AX1 - 1.5):
    box(x, AY, TOP + H_K / 2, 3, AY1 - AY0, H_K)                           # Seiten
box(AX, AY1 - 1.5, TOP + H_K / 2, AX1 - AX0 - 6, 3, H_K)                   # Rückwand
for x in (AX0 + 3 + (AX1 - AX0 - 6) / 3, AX0 + 3 + 2 * (AX1 - AX0 - 6) / 3):
    box(x, AY, TOP + H_K / 2, 1.6, AY1 - AY0 - 3, H_K)                     # zwei Zwischenwände
fb = (AX1 - AX0 - 6) / 3                                                   # Fachbreite
for i in range(3):
    fx = AX0 + 3 + fb * (i + 0.5)
    box(fx, AY0 + 1.2, TOP + H_K / 2, fb - 1.4, 2.4, H_K - 2.4, jitter=0.3)  # Schubladenfront
    zyl(fx, AY0 - 0.9, TOP + H_K / 2, 0.9, 2.0, M_HOLZ, rot=(90, 0, 0), sides=8)   # Knaufhals
    kugel(fx, AY0 - 2.4, TOP + H_K / 2, 1.7, M_HOLZ, scale=(1, 0.8, 1))             # Knauf
B1 = TOP + H_K + 1.5                                                       # Mitte unteres Brett
box(AX, AY + 1, B1, AX1 - AX0 + 4, AY1 - AY0 + 4, 3, jitter=0.2)           # unteres Brett, steht 2 cm über
# Pfosten gedrechselt: Ring, Schaft, Wulst, Schaft, Ring
P_Y = 26.0
P_H = 13.0
for x in (AX0 + 5, AX1 - 5):
    z0 = B1 + 1.5
    zyl(x, P_Y, z0 + 0.6, 3.0, 1.2, M_HOLZ, sides=14)
    zyl(x, P_Y, z0 + P_H / 2, 2.0, P_H, M_HOLZ, sides=14)
    kugel(x, P_Y, z0 + P_H / 2, 2.9, M_HOLZ, scale=(1, 1, 0.7))
    zyl(x, P_Y, z0 + P_H - 0.6, 3.0, 1.2, M_HOLZ, sides=14)
B2 = B1 + 1.5 + P_H + 1.5                                                  # Mitte oberes Brett
box(AX, 27, B2, AX1 - AX0 + 4, 20, 3, jitter=0.2)                          # oberes Brett, schmaler, hinten bündig
box(AX, AY1 + 1, B2 + 1.5 + 2, AX1 - AX0 + 4, 2, 4)                        # Leiste hinten am oberen Brett


# --- Kleinkram: Kerzen auf Eisenständern, Buch, Schriftrollen ----------------------------------------------------------
def kerze(x, y, z, h=9.0):
    zyl(x, y, z + 0.4, 4.5, 0.8, M_EISEN, sides=16, bevel=0.1)              # Fuß
    zyl(x, y, z + 0.8 + 3.5, 0.7, 7, M_EISEN, sides=8)                      # Schaft
    zyl(x, y, z + 7.8 + 0.75, 2.3, 1.5, M_EISEN, sides=14, bevel=0.1)       # Schale
    zyl(x, y, z + 9.0 + h / 2, 1.6, h, M_WACHS, sides=12, bevel=0.2)        # Kerze
    zyl(x, y, z + 9.0 + h + 0.5, 0.15, 1.0, M_EISEN, sides=5)               # Docht


kerze(-72, -28, TOP)                                                       # vorn links auf dem Tisch
kerze(74, -24, TOP, h=6)                                                   # vorn rechts, abgebrannt
kerze(AX0 + 17, AY - 1, B1 + 1.5, h=7)                                       # unteres Brett links
kerze(AX1 - 8, 27, B2 + 1.5, h=8)                                          # oberes Brett rechts
# Buch, aufgeschlagen, leicht schräg vorn links neben der Mitte
bx, by, bd = -34.0, -20.0, 12.0
box(bx, by, TOP + 0.5, 30, 22, 1.0, mat=M_LEDER, rot=(0, 0, bd), bevel=0.3)         # Einband
for s in (-1, 1):
    ox, oy = s * 7.2 * math.cos(math.radians(bd)), s * 7.2 * math.sin(math.radians(bd))
    box(bx + ox, by + oy, TOP + 1.0 + 1.1, 13.5, 20, 2.2, mat=M_PAPIER, rot=(0, s * 5, bd), bevel=0.4)   # Seitenblöcke, leicht geöffnet
# Schriftrollen: eine auf dem Tisch, eine auf dem unteren Brett
for (sx_, sy_, sz_, rz) in ((-64, -8, TOP, 25), (AX + 8, AY + 2, B1 + 1.5, 4)):
    zyl(sx_, sy_, sz_ + 2.2, 2.2, 22, M_PAPIER, rot=(0, 90, rz), sides=14)
    zyl(sx_, sy_, sz_ + 2.2, 1.4, 23, M_PAPIER, rot=(0, 90, rz), sides=10)                # Rollenkern schaut heraus
    zyl(sx_ + 3 * math.cos(math.radians(rz)), sy_ + 3 * math.sin(math.radians(rz)), sz_ + 4.45, 1.3, 0.5, M_LEDER, sides=10)   # Siegel

# --- Zusammenfügen, Slots ordnen, Export ----------------------------------------------------------------------------
bpy.ops.object.select_all(action="DESELECT")
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
ob.name = "SM_AshAlchemyTable_001"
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
print(f"ASH-ALCHEMIE exportiert {OUT}: {d.x / CM:.1f} x {d.y / CM:.1f} x {d.z / CM:.1f} cm, {len(ob.data.polygons)} Flächen, Slots {list(MATS)}")

if "--preview" in sys.argv:
    T = "G:/AshLager/Import/2026-10-07/primal_hunter/"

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
    for m, farbe, rau, metall in ((M_EISEN, (0.05, 0.045, 0.04, 1), 0.6, 1.0), (M_PAPIER, (0.62, 0.55, 0.38, 1), 0.9, 0.0),
                                  (M_WACHS, (0.75, 0.68, 0.5, 1), 0.5, 0.0), (M_LEDER, (0.16, 0.05, 0.03, 1), 0.7, 0.0)):
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = farbe, rau, metall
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
    bpy.ops.object.camera_add(location=(-1.6, -2.75, 1.85), rotation=(math.radians(66), 0, math.radians(-30)))
    cam = bpy.context.object
    cam.data.lens = 38
    sc = bpy.context.scene
    sc.camera = cam
    sc.world = bpy.data.worlds.new("W"); sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.5, 0.5, 1)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 96, True
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    sc.render.filepath = OUT.replace(".fbx", "_vorschau.png")
    bpy.ops.render.render(write_still=True)
    print("ASH-ALCHEMIE Vorschau", sc.render.filepath)
