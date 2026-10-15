# Selbstbau-Entwuerfe fuer Rohstoff-Luecken (Blender 5.2, headless). Aufruf:
#   blender -b -P blender_entwuerfe.py -- <Ausgabeordner>
import bpy, bmesh, math, random, sys, os
OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)
random.seed(7)


def clear():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()


def mat(name, color, rough=0.5, metal=0.0, trans=0.0, ior=1.45, noise=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
        b.inputs["IOR"].default_value = ior
    if noise:  # (Farbe2, Skala): zwei Farben ueber Rauschen mischen
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = noise[1]
        n.inputs["Detail"].default_value = 8
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].color = color
        r.color_ramp.elements[1].color = noise[0]
        r.color_ramp.elements[0].position = 0.45
        r.color_ramp.elements[1].position = 0.6
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
        nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = color
    return m


def blob(loc, scale, jit, material, sub=2, flat=True, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, location=loc)
    o = bpy.context.object
    o.scale = scale
    o.rotation_euler = rot
    for v in o.data.vertices:
        v.co *= 1 + random.uniform(-jit, jit)
    o.data.materials.append(material)
    if flat:
        bpy.ops.object.shade_flat()
    else:
        bpy.ops.object.shade_smooth()
    return o


def box(loc, size, rot, material, taper=1.0):
    me = bpy.data.meshes.new("b")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
        if v.co.z > 0:
            v.co.x *= taper
            v.co.y *= taper
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("b", me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(material)
    return o


def ground(color=(0.18, 0.16, 0.14, 1)):
    bpy.ops.mesh.primitive_plane_add(size=6)
    bpy.context.object.data.materials.append(mat("gr", color, 0.9))


def render(name):
    sc = bpy.context.scene
    bpy.ops.object.light_add(type="SUN", location=(3, -3, 5))
    s = bpy.context.object
    s.data.energy = 4
    s.rotation_euler = (math.radians(50), 0, math.radians(35))
    bpy.ops.object.light_add(type="AREA", location=(-3, -2, 2))
    a = bpy.context.object
    a.data.energy = 120
    a.data.size = 4
    bpy.ops.object.camera_add(location=(1.9, -2.3, 1.5))
    c = bpy.context.object
    d = bpy.data.objects.new("t", None)
    bpy.context.collection.objects.link(d)
    d.location = (0, 0, 0.18)
    k = c.constraints.new("TRACK_TO")
    k.target = d
    k.track_axis = "TRACK_NEGATIVE_Z"
    k.up_axis = "UP_Y"
    sc.camera = c
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.render.resolution_x = 640
    sc.render.resolution_y = 480
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.4, 0.5, 1)
    sc.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


def feuerstein():
    ground()
    m = mat("flint", (0.07, 0.065, 0.06, 1), 0.18, noise=((0.32, 0.27, 0.2, 1), 6))
    blob((0, 0, 0.14), (0.55, 0.38, 0.22), 0.22, m, 2, True, (0.2, 0.1, 0.5))
    blob((0.75, 0.2, 0.07), (0.28, 0.18, 0.1), 0.2, m, 1, True, (0, 0.3, 1.2))
    blob((-0.6, 0.35, 0.06), (0.22, 0.15, 0.09), 0.25, m, 1, True, (0.1, 0, 2.1))


def eisenerz():
    ground()
    m = mat("ore", (0.16, 0.15, 0.15, 1), 0.7, 0.2, noise=((0.55, 0.22, 0.08, 1), 9))
    blob((0, 0, 0.3), (0.55, 0.45, 0.38), 0.28, m, 2)
    blob((0.8, 0.1, 0.13), (0.3, 0.25, 0.2), 0.3, m, 1)
    blob((-0.65, -0.3, 0.1), (0.22, 0.2, 0.15), 0.3, m, 1)


def barren():
    ground()
    m = mat("ing", (0.26, 0.27, 0.29, 1), 0.38, 1.0, noise=((0.12, 0.12, 0.13, 1), 14))
    box((0, 0, 0.1), (0.8, 0.28, 0.2), (0, 0, 0.1), m, 0.82)
    box((0.05, -0.02, 0.3), (0.8, 0.28, 0.2), (0, 0, -0.08), m, 0.82)
    box((-0.1, 0.55, 0.1), (0.8, 0.28, 0.2), (0, 0, 0.4), m, 0.82)


def kohle():
    ground()
    m = mat("coal", (0.015, 0.015, 0.017, 1), 0.28, noise=((0.06, 0.06, 0.07, 1), 12))
    for loc, sc_, rot in [((0, 0, 0.14), (0.38, 0.3, 0.22), (0.2, 0.1, 0.4)), ((0.45, 0.1, 0.12), (0.3, 0.26, 0.2), (0, 0.2, 1)),
                          ((-0.4, 0.2, 0.1), (0.26, 0.22, 0.16), (0.3, 0, 2)), ((0.1, -0.4, 0.09), (0.22, 0.2, 0.14), (0, 0, 0.7)),
                          ((-0.15, 0.5, 0.08), (0.2, 0.17, 0.12), (0, 0, 1.5))]:
        blob(loc, sc_, 0.25, m, 2, True, rot)


def harz():
    ground((0.2, 0.14, 0.09, 1))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=1.5, location=(0, 0.1, 0.28), rotation=(0, math.radians(90), math.radians(15)))
    t = bpy.context.object
    t.data.materials.append(mat("bark", (0.14, 0.09, 0.055, 1), 0.95, noise=((0.05, 0.03, 0.02, 1), 18)))
    bpy.ops.object.shade_smooth()
    am = mat("amber", (0.9, 0.45, 0.06, 1), 0.1, trans=1.0, ior=1.55)
    for loc, sc_ in [((0.1, -0.12, 0.3), (0.2, 0.12, 0.14)), ((-0.35, -0.05, 0.36), (0.12, 0.09, 0.1)),
                     ((0.5, -0.1, 0.22), (0.1, 0.08, 0.07)), ((0.25, -0.2, 0.12), (0.16, 0.14, 0.12))]:
        blob(loc, sc_, 0.06, am, 3, False)


def salz():
    ground((0.22, 0.2, 0.18, 1))
    m = mat("salt", (0.93, 0.92, 0.9, 1), 0.2, trans=0.6, ior=1.54)
    for x, y, h, r in [(0, 0, 0.55, 0.12), (0.2, 0.05, 0.4, -0.2), (-0.18, 0.08, 0.34, 0.3), (0.05, -0.2, 0.28, 0.9), (-0.3, -0.12, 0.2, 0.1)]:
        o = box((x, y, h / 2 - 0.04), (0.16, 0.14, h), (random.uniform(-.25, .25), random.uniform(-.25, .25), r), m, 0.75)


def sand():
    ground((0.3, 0.26, 0.2, 1))
    m = mat("sand", (0.78, 0.66, 0.46, 1), 0.95, noise=((0.65, 0.54, 0.36, 1), 40))
    o = blob((0, 0, 0.05), (0.85, 0.85, 0.3), 0.04, m, 4, False)
    for v in o.data.vertices:
        v.co.z = max(v.co.z, -0.02) + random.uniform(-0.004, 0.004)


def feder():
    ground((0.25, 0.22, 0.2, 1))
    me = bpy.data.meshes.new("f")
    bm = bmesh.new()
    N = 24
    rows = []
    for i in range(N + 1):
        t = i / N
        w = math.sin(math.pi * min(1, t * 1.05) ** 0.8) * 0.22 * (1 - 0.3 * t)
        y = t * 1.5 - 0.75
        zc = 0.04 + 0.12 * math.sin(t * math.pi) - 0.08 * t * t
        rows.append([bm.verts.new((x * w + 0.08 * t * t, y, zc + 0.03 * abs(x))) for x in [-1, -.5, 0, .5, 1]])
    for i in range(N):
        for j in range(4):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("f", me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat("fe", (0.22, 0.13, 0.07, 1), 0.7, noise=((0.78, 0.62, 0.4, 1), 14)))
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=1.7, location=(0.0, 0.03, 0.115), rotation=(math.radians(90), 0, 0))
    bpy.context.object.data.materials.append(mat("ki", (0.85, 0.78, 0.6, 1), 0.5))


for fn in (feuerstein, eisenerz, barren, kohle, harz, salz, sand, feder):
    clear()
    fn()
    render(fn.__name__)
print("ENTWURF fertig")
