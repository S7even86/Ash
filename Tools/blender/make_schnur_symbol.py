# Symbole ohne passendes Modell in den Paketen (01.11.): Schnurrolle (Pflanzenschnur, Sehne) und Feder. Schreibt freigestellte PNGs 256 px nach Ash/Saved/Icons,
# Import danach mit Tools/symbole_esrpg.py png. Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/make_schnur_symbol.py
import math

import bpy

OUT = "G:/Game/Ash/Saved/Icons/T_AshIcon_"


def leer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 96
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


def material(farbe, rauh=0.8, streifen=0.0):
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = rauh
    t = n.new("ShaderNodeTexNoise")
    t.inputs["Scale"].default_value = 90
    t.inputs["Detail"].default_value = 6
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*[c * 0.45 for c in farbe], 1)
    r.color_ramp.elements[1].color = (*[min(1, c * 1.35) for c in farbe], 1)
    l.new(t.outputs[0], r.inputs[0])
    l.new(r.outputs[0], b.inputs["Base Color"])
    bu = n.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.8
    l.new(t.outputs[0], bu.inputs["Height"])
    l.new(bu.outputs[0], b.inputs["Normal"])
    return m


def rolle(zeile, farbe, dicke):
    sc = leer()
    c = bpy.data.curves.new("c", "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = dicke
    c.bevel_resolution = 4
    s = c.splines.new("NURBS")
    pkt = []
    for lage in range(3):       # drei Lagen Wicklung, von außen nach innen unruhig
        rad = 0.72 - lage * 0.11
        for i in range(int(8 * 48)):
            a = i / 48 * 2 * math.pi
            h = (i / (8 * 48) - 0.5) * 0.85 if lage % 2 == 0 else (0.5 - i / (8 * 48)) * 0.85
            pkt.append((rad * math.cos(a), rad * math.sin(a), h + 0.012 * math.sin(a * 3 + lage)))
    s.points.add(len(pkt) - 1)
    for p, q in zip(s.points, pkt):
        p.co = (*q, 1)
    s.use_endpoint_u = True
    o = bpy.data.objects.new("o", c)
    sc.collection.objects.link(o)
    c.materials.append(material(farbe))
    o.rotation_euler = (math.radians(14), math.radians(-10), 0)
    sc.render.filepath = OUT + zeile + ".png"
    bpy.ops.render.render(write_still=True)


def feder():
    sc = leer()
    verts, faces = [], []
    N = 60
    for i in range(N + 1):
        t = i / N
        y = -1.15 + 2.3 * t
        bogen = 0.16 * math.sin(t * math.pi)              # leicht gekrümmter Kiel
        breite = 0.0 if t < 0.2 else 0.34 * math.sin((t - 0.2) / 0.8 * math.pi) ** 0.55
        schlitz = 0.82 if int(t * 60) % 11 == 0 and t > 0.25 else 1.0
        verts += [(bogen - breite * schlitz, y + 0.09 * (breite > 0), 0), (bogen, y, 0.012), (bogen + breite * 0.8 * schlitz, y + 0.09 * (breite > 0), 0)]
        if i:
            a = (i - 1) * 3
            faces += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    me = bpy.data.meshes.new("f")
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("f", me)
    sc.collection.objects.link(o)
    me.materials.append(material((0.62, 0.58, 0.50), 0.65))
    k = bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.012, depth=2.3)
    kiel = bpy.context.object
    kiel.rotation_euler = (math.radians(90), 0, 0)
    kiel.data.materials.append(material((0.75, 0.70, 0.58), 0.5))
    o.rotation_euler = (math.radians(35), 0, math.radians(35))
    kiel.rotation_euler = (math.radians(90 + 35), 0, math.radians(35))
    sc.render.filepath = OUT + "Ash_Feather.png"
    bpy.ops.render.render(write_still=True)


rolle("Ash_PlantString", (0.42, 0.34, 0.16), 0.03)
rolle("Ash_Sinew", (0.62, 0.50, 0.34), 0.022)
feder()
