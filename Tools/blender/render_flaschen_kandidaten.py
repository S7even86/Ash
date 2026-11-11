# Bilder der Glasflaschen-Kandidaten ohne Vorschaubild (02.11.), aus den Exporten von Tools/archiv-altes-ash/lager_flaschen_kandidaten_export.py. Echte Farbtextur, Glas nur bei durchscheinendem Material.
# Ergebnis: Tools/blender/out/flaschen_kandidaten/bilder/<id>.jpg (Cycles, CPU).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/render_flaschen_kandidaten.py
import json
import os

import bpy
import mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
QUELLE = os.path.join(HERE, "out", "flaschen_kandidaten")
OUT = os.path.join(QUELLE, "bilder")
os.makedirs(OUT, exist_ok=True)
info = json.load(open(os.path.join(QUELLE, "kandidaten.json"), encoding="utf-8"))


def material(platz):
    m = bpy.data.materials.new(platz["material"])
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    if "TRANSLUCENT" in platz["art"]:
        p.inputs["Base Color"].default_value = (0.72, 0.85, 0.74, 1)
        p.inputs["Roughness"].default_value = 0.05
        p.inputs["Transmission Weight"].default_value = 1.0
        p.inputs["IOR"].default_value = 1.45
    elif platz["texturen"]:
        name = next((t for t in platz["texturen"] if t.endswith("_D")), platz["texturen"][0])
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(QUELLE, name + ".tga"))
        m.node_tree.links.new(t.outputs["Color"], p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = 0.55
    return m


for id_, eintrag in info.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(QUELLE, id_ + ".fbx"))
    objs = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    print("ASH-FLASCHE Plätze", id_, [s.material.name if s.material else "" for s in o.material_slots])
    for slot in o.material_slots:
        # das FBX trägt die Platznamen des Modells oder die Materialnamen
        name = slot.material.name.split(".")[0] if slot.material else ""
        platz = next((p for p in eintrag["materialien"] if name in (p["slot"], p["material"])), eintrag["materialien"][0])
        slot.material = material(platz)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    lo = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    mitte, h = (lo + hi) / 2, hi - lo
    print(f"ASH-FLASCHE {id_} Maße cm {h.x * 100:.1f} x {h.y * 100:.1f} x {h.z * 100:.1f}")
    g = h.length
    bpy.ops.mesh.primitive_plane_add(size=g * 30, location=(mitte.x, mitte.y, lo.z))
    boden = bpy.data.materials.new("Boden")
    boden.use_nodes = True
    boden.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.27, 0.21, 1)
    bpy.context.object.data.materials.append(boden)
    bpy.ops.object.light_add(type="AREA", location=mitte + mathutils.Vector((-1, -1.2, 1.4)) * g)
    l = bpy.context.object
    l.data.energy, l.data.size = 90 * g * g, g * 1.5
    l.rotation_euler = (mitte - l.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.location = mitte + mathutils.Vector((0.25, -1.0, 0.22)).normalized() * g * 2.3
    cam.rotation_euler = (mitte - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 70
    sc = bpy.context.scene
    sc.camera = cam
    sc.world = bpy.data.worlds.new("W")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.6, 0.56, 1)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 64, True
    sc.render.resolution_x = sc.render.resolution_y = 512
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85
    sc.render.filepath = os.path.join(OUT, id_ + ".jpg")
    bpy.ops.render.render(write_still=True)
