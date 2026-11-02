# Symbole der Glasflasche (02.11., S7even: „wenn sie voll ist brauch sie auch ein gefüllt symbol“): Piratenflasche mit Korken, leer und mit Wasser.
# Eingang: Tools/blender/out/flaschen_kandidaten/ (pirat.fbx, korken.fbx, T_Pirate_Cork_00_BC.tga). 256 x 256, durchsichtiger Hintergrund wie die übrigen T_AshIcon_*.
# Ergebnis: Tools/blender/out/flaschen_symbole/T_AshIcon_Usable_WaterJar.png und _Voll.png (Cycles, CPU).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/render_flaschen_symbole.py
import math
import os

import bmesh
import bpy
import mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
QUELLE = os.path.join(HERE, "out", "flaschen_kandidaten")
OUT = os.path.join(HERE, "out", "flaschen_symbole")
os.makedirs(OUT, exist_ok=True)
FUELLHOEHE = 0.6      # Anteil der Flaschenhöhe, bis zu dem das Wasser steht
KORKEN_RAUS = 0.55     # Anteil der Korkenhöhe, der oben aus dem Hals schaut


def laden(name):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.import_scene.fbx(filepath=os.path.join(QUELLE, name + ".fbx"))
    objs = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def huelle(o):
    pts = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    return (mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def mat(name, farbe, rau, glas=False, bild=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = farbe, rau
    if glas:
        p.inputs["Transmission Weight"].default_value = 1.0
        p.inputs["IOR"].default_value = glas
    if bild:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(QUELLE, bild))
        m.node_tree.links.new(t.outputs["Color"], p.inputs["Base Color"])
    return m


def setzen(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)


def wasser(flasche, lo, hi):
    # Innenkörper: verkleinerte Kopie der Flasche, oben bei der Füllhöhe abgeschnitten und verschlossen
    w = flasche.copy()
    w.data = flasche.data.copy()
    bpy.context.scene.collection.objects.link(w)
    mitte = (lo + hi) / 2
    bm = bmesh.new()
    bm.from_mesh(w.data)
    for v in bm.verts:
        v.co.x = mitte.x + (v.co.x - mitte.x) * 0.9
        v.co.y = mitte.y + (v.co.y - mitte.y) * 0.9
        v.co.z = lo.z + (v.co.z - lo.z) * 0.97 + (hi.z - lo.z) * 0.02
    z = lo.z + (hi.z - lo.z) * FUELLHOEHE
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    schnitt = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_outer=True)
    kanten = [e for e in schnitt["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    bmesh.ops.holes_fill(bm, edges=kanten)
    bm.to_mesh(w.data)
    bm.free()
    setzen(w, mat("Wasser", (0.1, 0.38, 0.85, 1), 0.03, glas=1.33))
    return w


for voll, datei in ((False, "T_AshIcon_Usable_WaterJar.png"), (True, "T_AshIcon_Usable_WaterJar_Voll.png")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    flasche = laden("pirat")
    korken = laden("korken")
    setzen(flasche, mat("Glas", (0.85, 0.95, 0.88, 1), 0.04, glas=1.45))
    setzen(korken, mat("Korken", (0.5, 0.35, 0.2, 1), 0.8, bild="T_Pirate_Cork_00_BC.tga"))
    bpy.context.view_layer.update()
    lo, hi = huelle(flasche)
    klo, khi = huelle(korken)
    # Hals-Mitte aus den obersten Punkten der Flasche, dort sitzt der Korken
    welt = [flasche.matrix_world @ v.co for v in flasche.data.vertices]
    oben = [p for p in welt if p.z > hi.z - (hi.z - lo.z) * 0.03]
    hals = sum(oben, mathutils.Vector()) / len(oben)
    korken.location += mathutils.Vector((hals.x - (klo.x + khi.x) / 2, hals.y - (klo.y + khi.y) / 2, hi.z - klo.z - (khi.z - klo.z) * (1 - KORKEN_RAUS)))
    bpy.context.view_layer.update()
    print(f"ASH-FLASCHE Flasche {(hi - lo) * 100} Korken {(khi - klo) * 100} Hals-Oben {len(oben)} Punkte")
    if voll:
        wasser(flasche, lo, hi)
    _, khi = huelle(korken)
    obersteZ = max(hi.z, khi.z)
    mitte = mathutils.Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + obersteZ) / 2))
    g = obersteZ - lo.z
    # helles Licht von vorn links, dazu weiße Umgebung, damit das Glas Kanten bekommt
    bpy.ops.object.light_add(type="AREA", location=mitte + mathutils.Vector((-1, -1.3, 1.2)) * g)
    l = bpy.context.object
    l.data.energy, l.data.size = 60 * g * g, g * 1.5
    l.rotation_euler = (mitte - l.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.location = mitte + mathutils.Vector((0.15, -1.0, 0.18)).normalized() * g * 2.55
    cam.rotation_euler = (mitte - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 70
    sc = bpy.context.scene
    sc.camera = cam
    sc.world = bpy.data.worlds.new("W")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.75, 0.75, 1)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 128, True
    sc.render.film_transparent = True
    sc.cycles.film_transparent_glass = True
    sc.render.resolution_x = sc.render.resolution_y = 256
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = os.path.join(OUT, datei)
    bpy.ops.render.render(write_still=True)
