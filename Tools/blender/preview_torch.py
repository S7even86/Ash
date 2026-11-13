# Vorschaubild: neue Fackel links, brennende (verkohlter Stoff + Glut) rechts – Cycles, CPU.
import bpy
T = "J:/Lager/_Sicherung/AshLager_alt/Import/2026-10-07/primal_hunter/"; O = "G:/Game/Tools/blender/out/tex/"
bpy.ops.wm.read_factory_settings(use_empty=True)
def img(p, data=False):
    i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; return i
def mat(name, base, rough, normal, emis=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    i = nt.nodes.new("ShaderNodeTexImage"); i.image = img(base); nt.links.new(i.outputs[0], b.inputs["Base Color"])
    r = nt.nodes.new("ShaderNodeTexImage"); r.image = img(rough, True); nt.links.new(r.outputs[0], b.inputs["Roughness"])
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = img(normal, True)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    if emis:
        e = nt.nodes.new("ShaderNodeTexImage"); e.image = img(emis); nt.links.new(e.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 6
    return m
holz = mat("Holz", O + "T_AshTorch_Wood_D.png", T + "WoodStick_R.jpeg", T + "WoodStick_N.jpg")
stoff = mat("Stoff", O + "T_AshTorch_Cloth_D.png", T + "Rope_R.jpeg", T + "Rope_N.jpg")
brand = mat("Brand", O + "T_AshTorch_ClothBurnt_D.png", T + "Rope_R.jpeg", T + "Rope_N.jpg", O + "T_AshTorch_ClothBurnt_E.png")
for x, cm in ((-0.12, stoff), (0.12, brand)):
    bpy.ops.import_scene.fbx(filepath="G:/Game/Tools/blender/out/SM_AshTorch_001.fbx")
    ob = bpy.context.selected_objects[0]; ob.location.x = x
    ob.material_slots[0].material = holz; ob.material_slots[1].material = cm; ob.material_slots[2].material = stoff
sc = bpy.context.scene
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -1.55, 0.25); cam.rotation_euler = (1.5, 0, 0); cam.data.lens = 50
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 3; sun.rotation_euler = (0.9, 0.3, 0.5); sc.collection.objects.link(sun)
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.08, 0.08, 0.09, 1); bg.inputs[1].default_value = 1.0
sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.device = "CPU"
sc.render.resolution_x, sc.render.resolution_y = 700, 900
sc.render.filepath = "G:/Game/Tools/blender/out/SM_AshTorch_001_vorschau.png"
bpy.ops.render.render(write_still=True)
print("ASH-TORCH Vorschau gespeichert")
