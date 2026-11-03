# Entwürfe für die Auswahlseite Beeren und Harz (01.11.): Früchte, Harztropfen, Moospolster. Schreibt freigestellte PNGs 256 px in einen Ordner, nichts ins Spiel.
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/symbole_entwuerfe.py -- <ordner>
import math
import random
import sys

import bpy

OUT = sys.argv[sys.argv.index("--") + 1] + "/"


def leer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 64
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = 256
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    sc.world = w
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(35)))
    bpy.context.object.data.energy = 3.2
    bpy.ops.object.camera_add(location=(0, -3.4, 2.5), rotation=(math.radians(53.6), 0, 0))
    sc.camera = bpy.context.object
    sc.camera.data.lens = 70
    return sc


def material(farbe, rauh=0.35, durchlicht=0.0):
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = rauh
    b.inputs["Transmission Weight"].default_value = durchlicht
    t = n.new("ShaderNodeTexNoise")
    t.inputs["Scale"].default_value = 40
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*[c * 0.6 for c in farbe], 1)
    r.color_ramp.elements[1].color = (*[min(1, c * 1.3) for c in farbe], 1)
    l.new(t.outputs[0], r.inputs[0])
    l.new(r.outputs[0], b.inputs["Base Color"])
    return m


def kugel(ort, rad, mat, form=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rad, location=ort)
    o = bpy.context.object
    o.scale = form
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    return o


def speichern(sc, name):
    sc.render.filepath = OUT + name + ".png"
    bpy.ops.render.render(write_still=True)


def sammelfrucht(mitte, farbe, form=1.0):
    # Brombeere und Himbeere: viele kleine Perlen auf einer Eiform
    mat = material(farbe)
    kugel(mitte, 0.40 * form, material([c * 0.4 for c in farbe]), (1, 1, 1.15))
    for ring in range(9):
        h = -0.42 + ring * 0.105
        rad = 0.40 * math.sqrt(max(0.05, 1 - (h / 0.5) ** 2)) * form
        anzahl = max(3, int(rad * 26))
        for i in range(anzahl):
            a = (i + ring * 0.5) / anzahl * 2 * math.pi
            kugel((mitte[0] + rad * math.cos(a), mitte[1] + rad * math.sin(a), mitte[2] + h * 1.1), 0.085, mat)


def brombeere(name, farbe):
    sc = leer()
    sammelfrucht((-0.34, 0, 0.0), farbe)
    sammelfrucht((0.42, -0.1, -0.12), farbe)
    speichern(sc, name)


def heidelbeere(name, farbe):
    sc = leer()
    mat, dunkel = material(farbe, 0.45), material((0.03, 0.03, 0.08), 0.7)
    for x, y, z in ((-0.42, 0, 0.0), (0.42, -0.05, -0.05), (0.0, -0.32, 0.42)):
        kugel((x, y, z), 0.42, mat)
        for i in range(6):   # kleine Krone oben auf der Beere
            a = i / 6 * 2 * math.pi
            kugel((x + 0.11 * math.cos(a), y - 0.28 + 0.11 * math.sin(a), z + 0.28), 0.04, dunkel)
    speichern(sc, name)


def tropfen(name):
    sc = leer()
    verts, faces = [], []
    S, R = 32, 40
    for r in range(R + 1):
        t = r / R
        h = 1.15 - 2.0 * t
        rad = 0.62 * (math.sin(t * math.pi) ** 1.4) * (0.35 + 0.65 * t)
        verts += [(rad * math.cos(s / S * 2 * math.pi), rad * math.sin(s / S * 2 * math.pi), h) for s in range(S)]
    for r in range(R):
        faces += [(r * S + s, r * S + (s + 1) % S, (r + 1) * S + (s + 1) % S, (r + 1) * S + s) for s in range(S)]
    me = bpy.data.meshes.new("t")
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("t", me)
    sc.collection.objects.link(o)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(material((0.95, 0.40, 0.02), 0.08))
    o.rotation_euler = (math.radians(12), 0, math.radians(-14))
    speichern(sc, name)


def moos(name):
    random.seed(9)
    sc = leer()
    kugel((0, 0, -0.25), 0.95, material((0.10, 0.22, 0.05), 0.9), (1.15, 0.95, 0.42))
    gruen = [material((0.09, 0.20, 0.03), 0.8), material((0.15, 0.26, 0.04), 0.8), material((0.05, 0.14, 0.03), 0.8)]
    for _ in range(420):  # viele kleine Büschel auf dem Polster
        a, r = random.random() * 2 * math.pi, math.sqrt(random.random())
        x, y = 1.02 * r * math.cos(a), 0.84 * r * math.sin(a)
        z = -0.25 + 0.42 * math.sqrt(max(0.0, 1 - r * r)) * 0.95
        kugel((x, y, z + 0.02), 0.04 + random.random() * 0.03, random.choice(gruen), (1, 1, 1.5))
    speichern(sc, name)


brombeere("Ash_Berries", (0.05, 0.015, 0.06))
brombeere("Ash_Berries_Raspberry", (0.62, 0.05, 0.13))
heidelbeere("Ash_Berries_Blueberry", (0.07, 0.11, 0.32))
brombeere("Ash_Berries_Spoiled", (0.09, 0.07, 0.04))
tropfen("Ash_Resin")
moos("Ash_Herb_Moss")
