# Planke (02.11., S7even: „sieht zu alt aus, nicht wie eine neue“): frisch gesägtes helles Brett, kein Paket-Modell passte. Schreibt ein freigestelltes PNG 256 px nach Ash/Saved/Icons,
# Import danach mit Tools/symbole_esrpg.py png Component_Plank. Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/make_planke_symbol.py
import math

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 128
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 256
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
sc.world = w
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(35)))
bpy.context.object.data.energy = 3.0
bpy.ops.object.camera_add(location=(0, -3.4, 2.5), rotation=(math.radians(53.6), 0, 0))
sc.camera = bpy.context.object
sc.camera.data.lens = 70

# Maserung: in Längsrichtung (X) gestrecktes Rauschen; regelmäßige Wellenbänder sahen aus wie Terrassendielen
m = bpy.data.materials.new("Kiefer")
m.use_nodes = True
n, l = m.node_tree.nodes, m.node_tree.links
b = n["Principled BSDF"]
b.inputs["Roughness"].default_value = 0.62
tc = n.new("ShaderNodeTexCoord")
wave = n.new("ShaderNodeTexNoise")
wave.inputs["Scale"].default_value = 16
wave.inputs["Detail"].default_value = 7
wave.inputs["Roughness"].default_value = 0.6
wave.inputs["Distortion"].default_value = 0.25
map_ = n.new("ShaderNodeMapping")
map_.inputs["Scale"].default_value = (0.05, 1.0, 1.0)
l.new(tc.outputs["Object"], map_.inputs[0])
l.new(map_.outputs[0], wave.inputs["Vector"])
ramp = n.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.46, 0.25, 0.10, 1)
ramp.color_ramp.elements[0].position = 0.34
ramp.color_ramp.elements[1].color = (0.82, 0.58, 0.32, 1)
ramp.color_ramp.elements[1].position = 0.58
l.new(wave.outputs[0], ramp.inputs[0])
l.new(ramp.outputs[0], b.inputs["Base Color"])
bu = n.new("ShaderNodeBump")
bu.inputs["Strength"].default_value = 0.12
l.new(wave.outputs[0], bu.inputs["Height"])
l.new(bu.outputs[0], b.inputs["Normal"])

# Brett mit leicht gebrochenen Kanten, schräg im Bild
bpy.ops.mesh.primitive_cube_add()
o = bpy.context.object
o.scale = (1.0, 0.17, 0.045)
bpy.ops.object.transform_apply(scale=True)
o.rotation_euler = (0, 0, math.radians(32))
mod = o.modifiers.new("Fase", "BEVEL")
mod.width = 0.012
mod.segments = 2
o.data.materials.append(m)

sc.render.filepath = "G:/Game/Ash/Saved/Icons/T_AshIcon_Component_Plank.png"
bpy.ops.render.render(write_still=True)
