# Vorschaubild Siegelkette (Cycles, CPU): Nahaufnahme der Platte + Gesamtansicht mit Schnur.
import bpy, math
D = "G:/Game/Tools/blender/out/siegel/"; T = "J:/Lager/_Sicherung/AshLager_alt/Import/2026-10-07/primal_hunter/"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=D + "SM_AshSiegelkette_001.fbx")
ob = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
def img(p, data=False):
    i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; return i
def mat(m, base, rough, height=None, metal=None, normal=None, emis=None):
    m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(base); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    r = nt.nodes.new("ShaderNodeTexImage"); r.image = img(rough, True); nt.links.new(r.outputs[0], b.inputs["Roughness"])
    if metal:
        mt = nt.nodes.new("ShaderNodeTexImage"); mt.image = img(metal, True); nt.links.new(mt.outputs[0], b.inputs["Metallic"])
    if height:
        h = nt.nodes.new("ShaderNodeTexImage"); h.image = img(height, True)
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.002
        nt.links.new(h.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    if emis:
        e = nt.nodes.new("ShaderNodeTexImage"); e.image = img(emis); nt.links.new(e.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.12
    if normal:
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = img(normal, True)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
mat(ob.material_slots[0].material, D + "T_Siegelkette_D.png", D + "T_Siegelkette_R.png", height=D + "T_Siegelkette_H.png", metal=D + "T_Siegelkette_M.png", emis=D + "T_Siegelkette_E.png")
mat(ob.material_slots[1].material, D + "T_Siegelkette_Leder_D.png", T + "Rope_R.jpeg", normal=T + "Rope_N.jpg")
sc = bpy.context.scene
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, -0.004))
fl = bpy.context.active_object; fm = bpy.data.materials.new("Boden"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.008, 0.006, 1); fl.data.materials.append(fm)
key = bpy.data.objects.new("Licht", bpy.data.lights.new("Licht", "AREA")); key.data.energy = 14; key.data.size = 0.3
key.location = (0.25, -0.1, 0.35); key.rotation_euler = (0.4, 0.6, 0); sc.collection.objects.link(key)
fill = bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", "AREA")); fill.data.energy = 3; fill.data.size = 0.5; fill.data.color = (1, 0.75, 0.5)
fill.location = (-0.3, 0.1, 0.3); fill.rotation_euler = (0.3, -0.7, 0); sc.collection.objects.link(fill)
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.01
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = "CYCLES"; sc.cycles.samples = 96; sc.cycles.device = "CPU"
for name, loc, rot, lens, res in (("nah", (0.07, -0.13, 0.12), (math.radians(50), 0, math.radians(28)), 60, (900, 900)),
                                  ("gesamt", (0.0, 0.05, 0.62), (math.radians(8), 0, 0), 45, (700, 1000))):
    cam.location = loc; cam.rotation_euler = rot; cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = D + f"SM_AshSiegelkette_001_{name}.png"
    bpy.ops.render.render(write_still=True)
# Inventar-Symbol: frontal auf die Platte, transparenter Hintergrund, 512 px (ICON)
fl.hide_render = True; sc.render.film_transparent = True
cam.location = (0.0, 0.008, 0.34); cam.rotation_euler = (0, 0, 0); cam.data.lens = 80
sc.render.resolution_x = sc.render.resolution_y = 512
sc.render.filepath = D + "T_AshIcon_Ash_Siegelkette.png"
bpy.ops.render.render(write_still=True)
print("ASH-SIEGEL Vorschau gespeichert")
