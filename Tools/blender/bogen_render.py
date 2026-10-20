# Blender: zwei Bogen-FBX nebeneinander rendern (Workbench, Texturfarbe), Vorder- und Seitenansicht.
# Aufruf: blender -b -P bogen_render.py -- <aus.png> <fbx1> <albedo1|-> <fbx2> <albedo2|-> [schwarzgriff=0|1] [dicke=1.0]
import sys, math
import bpy
from mathutils import Vector

arg = sys.argv[sys.argv.index("--") + 1:]
aus = arg[0]
paare = [(arg[1], arg[2]), (arg[3], arg[4])]
schwarz = len(arg) > 5 and arg[5] == "1"
dicke = float(arg[6]) if len(arg) > 6 else 1.0
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
objekte = []
for i, (fbx, tex) in enumerate(paare):
    vorher = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=fbx)
    neu = [o for o in bpy.data.objects if o not in vorher and o.type == "MESH" and not o.name.startswith("UCX_")]
    for o in [o for o in bpy.data.objects if o not in vorher and o.name.startswith("UCX_")]:
        bpy.data.objects.remove(o)
    for o in neu:
        o.location.z += i * 0.45   # untereinander (Bogen liegt auf X)
        mat = bpy.data.materials.new(f"m{i}")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        if tex != "-":
            img = bpy.data.images.load(tex)
            tn = mat.node_tree.nodes.new("ShaderNodeTexImage"); tn.image = img
            mat.node_tree.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
        o.data.materials.clear(); o.data.materials.append(mat)
        if dicke != 1.0 and i == 0:
            # Querschnitt um die Bogenachse (x) strecken: y/z um den Mittelpunkt je Punkt-Scheibe
            me = o.data
            for v in me.vertices:
                v.co.y *= dicke; v.co.z *= dicke
        objekte.append(o)
    print("RENDER", fbx.split("/")[-1], [o.name for o in neu])
# Kamera: Vorderansicht (Blick entlang -y) und Seitenansicht (Blick entlang -z, also von oben auf die Schmalseite)
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "TEXTURE"
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.render.film_transparent = False
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.18, 0.18, 0.2)
cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 1.9
co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
mitte = Vector((0, 0, 0.225))
for name, ort, rot in (("vorn", (0, -3, 0.225), (math.radians(90), 0, 0)), ("oben", (0, 0, 3.225), (0, 0, 0))):
    co.location = ort; co.rotation_euler = rot
    sc.render.filepath = aus.replace(".png", f"_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER geschrieben", sc.render.filepath)
