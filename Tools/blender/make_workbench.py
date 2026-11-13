# Blender (Hintergrund): Werkbank Variante K für Ash (S7even 20.10., Konzeptblatt J–M: „Rückwand mit Pflöcken, Ablage, Schubfächer“).
# Dicke Dreibretter-Platte mit Hobelanschlag, zwei Schubfächer in der Vorderzarge, vier Stammbeine, hintere Beine laufen als Pfosten
# hoch und tragen eine Bretterrückwand mit zwei Pflockreihen und einer Ablage. Kein loses Werkzeug. Maße 180 × 78 × 186 cm,
# Arbeitshöhe 92 cm, Pivot unten Mitte, Vorderseite -Y. Materialslots: M_Holz (Bretter/Balken), M_Stamm (Beine/Pfosten).
# UVs: Würfelprojektion, 1 Kachel = 100 cm. Export: Tools/blender/out/SM_AshWorkbench_001.fbx (Meter, +Z oben).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_workbench.py [-- --preview]
#   --preview rendert zusätzlich Tools/blender/out/SM_AshWorkbench_001_vorschau.png (Cycles, CPU, Holz aus dem Lager primal_hunter).
import math
import os
import random
import sys

import bpy

random.seed(7)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "SM_AshWorkbench_001.fbx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
CM = 0.01
M_HOLZ, M_STAMM = bpy.data.materials.new("M_Holz"), bpy.data.materials.new("M_Stamm")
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


def log(cx, cy, z0, z1, r, mat=M_STAMM, taper=0.9, wobble=0.08, sides=14, rot=None):
    """Stammstück von z0 bis z1, oben auf r*taper verjüngt, Umriss leicht unrund."""
    h = z1 - z0
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=r * CM, depth=h * CM, location=(cx * CM, cy * CM, (z0 + h / 2) * CM))
    o = bpy.context.object
    if rot:
        o.rotation_euler = [math.radians(a) for a in rot]
    for v in o.data.vertices:
        t = (v.co.z / (h * CM)) + 0.5                                    # 0 unten, 1 oben
        f = (1 - t) + t * taper
        f *= 1 + random.uniform(-wobble, wobble)
        v.co.x, v.co.y = v.co.x * f, v.co.y * f
    return finish(o, mat, bevel=0)


def peg(x, z, y_wall):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.4 * CM, depth=12 * CM, location=(x * CM, (y_wall - 5) * CM, z * CM))
    o = bpy.context.object
    o.rotation_euler = (math.radians(80), 0, 0)                           # zeigt nach vorn (-Y), leicht angehoben
    return finish(o, M_HOLZ, bevel=0.3)


# --- Platte: drei dicke Bretter, Oberkante 92 cm -------------------------------------------------------------------
TOP = 92.0
for i, y in enumerate((-24.0, 0.0, 24.0)):
    box(random.uniform(-1, 1), y, TOP - 5 + random.uniform(-0.3, 0.3), 180, 23.4, 10, jitter=0.25)
box(-68, -22, TOP + 2, 14, 8, 4)                                          # Hobelanschlag
# --- Zargen und Schubfächer --------------------------------------------------------------------------------------
box(0, -31, 77, 164, 4, 16)                                               # Vorderzarge
box(0, 31, 77, 164, 4, 16)                                                # Hinterzarge
for x in (-80, 80):
    box(x, 0, 77, 4, 58, 16)                                              # Seitenzargen
box(0, 0, 69, 164, 62, 2.5)                                               # Boden des Schubkastens
box(0, 0, 77, 4, 58, 16)                                                  # Mittelsteg zwischen den Fächern
for x in (-41, 41):
    box(x, -34.2, 77, 74, 2.5, 12.5, jitter=0.4)                          # Schubladenfront
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=2.2 * CM, depth=4 * CM, location=(x * CM, -37.2 * CM, 77 * CM))
    k = bpy.context.object
    k.rotation_euler = (math.radians(90), 0, 0)
    finish(k, M_HOLZ, bevel=0.5)                                          # Knauf
# --- Beine: vorn bis unter die Zarge, hinten als Pfosten bis 186 ---------------------------------------------------
for x in (-78, 78):
    log(x, -26, 0, 70, 8.5)
    log(x, 26, 0, 186, 8.5, taper=0.85)
box(0, -26, 18, 150, 5, 7)                                                # untere Längsstrebe vorn
box(0, 26, 18, 150, 5, 7)                                                 # hinten
for x in (-78, 78):
    box(x, 0, 18, 5, 44, 7)                                               # Seitenstreben
# --- Rückwand: zwei Riegel am Pfosten, davor stehende Bretter ------------------------------------------------------
Y_WALL = 36.0
box(0, Y_WALL - 2.5, 102, 170, 5, 8)                                      # unterer Riegel
box(0, Y_WALL - 2.5, 176, 170, 5, 8)                                      # oberer Riegel
x = -85
while x < 85:
    w = random.uniform(9, 12)
    h = random.uniform(84, 90)
    box(x + w / 2, Y_WALL + 1.5 + random.uniform(-0.3, 0.3), 96 + h / 2, w - 0.6, 3, h, jitter=0.3)
    x += w
# --- Ablage mit zwei Knaggen, Pflockreihen ---------------------------------------------------------------------
box(0, Y_WALL - 10, 150, 156, 20, 3.5)                                    # Ablagebrett (endet in den Pfosten)
for x in (-60, 60):
    box(x, Y_WALL - 8, 143, 4, 14, 3.5)                                   # Knagge waagerecht
    box(x, Y_WALL - 5, 137, 4, 4, 12, rot=(35, 0, 0))                     # Knagge schräg
for x in range(-72, 73, 24):
    peg(x, 166, Y_WALL)                                                   # obere Reihe
for x in range(-60, 61, 24):
    peg(x, 122, Y_WALL)                                                   # untere Reihe unter der Ablage

# --- Zusammenfügen, Slots ordnen, Export ----------------------------------------------------------------------------
bpy.ops.object.select_all(action="DESELECT")
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
ob.name = "SM_AshWorkbench_001"
names = [s.material.name.split(".")[0] for s in ob.material_slots]
order = ["M_Holz", "M_Stamm"]
keep = [order.index(names[p.material_index]) for p in ob.data.polygons]
ob.data.materials.clear()
for m in (M_HOLZ, M_STAMM):
    ob.data.materials.append(m)
for p, k in zip(ob.data.polygons, keep):
    p.material_index = k
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                         mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
d = ob.dimensions
print(f"ASH-WORKBENCH exportiert {OUT}: {d.x / CM:.1f} x {d.y / CM:.1f} x {d.z / CM:.1f} cm, {len(ob.data.polygons)} Flächen, Slots {[m.name for m in ob.data.materials]}")

if "--preview" in sys.argv:
    T = "J:/Lager/_Sicherung/AshLager_alt/Import/2026-10-07/primal_hunter/"

    def img(p, data=False):
        i = bpy.data.images.load(p)
        i.colorspace_settings.name = "Non-Color" if data else "sRGB"
        return i

    for m, tint, scale in ((M_HOLZ, (0.55, 0.42, 0.30, 1), 1.0), (M_STAMM, (0.45, 0.33, 0.22, 1), 2.0)):
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        c = nt.nodes.new("ShaderNodeTexImage"); c.image = img(T + "WoodStick_D.jpg")
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 1.0
        mix.inputs[7].default_value = tint
        nt.links.new(mp.outputs[0], c.inputs["Vector"]); nt.links.new(c.outputs[0], mix.inputs[6]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        r = nt.nodes.new("ShaderNodeTexImage"); r.image = img(T + "WoodStick_R.jpeg", True)
        nt.links.new(mp.outputs[0], r.inputs["Vector"]); nt.links.new(r.outputs[0], b.inputs["Roughness"])
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = img(T + "WoodStick_N.jpg", True)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.5
        nt.links.new(mp.outputs[0], n.inputs["Vector"]); nt.links.new(n.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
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
    bpy.ops.object.camera_add(location=(2.7, -3.3, 1.6), rotation=(math.radians(78), 0, math.radians(40)))
    cam = bpy.context.object
    cam.data.lens = 38
    sc = bpy.context.scene
    sc.camera = cam
    sc.world = bpy.data.worlds.new("W"); sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.5, 0.5, 1)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 96, True
    sc.render.resolution_x, sc.render.resolution_y = 1300, 1500
    sc.render.filepath = OUT.replace(".fbx", "_vorschau.png")
    bpy.ops.render.render(write_still=True)
    print("ASH-WORKBENCH Vorschau", sc.render.filepath)
