# Hunyuan3D-Form des legendären Bogens spielfertig machen: Sehne abtrennen (eigenes Teil), Längs-UV auf das Holz legen
# (u entlang des Bogens, v = Winkel um den Querschnitt, Naht am Bauch zur Sehne), scharfe Textur aus legend_textur2.py zuweisen,
# glätten, als GLB (Ansicht) und FBX (Unreal) schreiben. Die Hunyuan-Form liegt auf Z (Spitzen bei ±1 m), Sehne auf -X.
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/legend_uv.py -- <ein.glb> <textur.png> <aus_ohne_endung>
import math
import sys

import bmesh
import bpy
from mathutils import Vector

arg = sys.argv[sys.argv.index("--") + 1:]
ein, TEXTUR, aus = arg[0], arg[1], arg[2]
SEHNE_Z = 0.965                     # Sehne bis |z| < 0,965 abtrennen (bis zur Kerbe am Knochen; darüber läuft sie in die Spitze)
SEHNE_DICKE = 0.35                  # Hunyuan macht die Sehne 1,7 cm dick; radial auf diesen Anteil schrumpfen (~6 mm)
SCHEIBE = 0.02                      # Mittellinie je 2 cm

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=ein)
o = [o for o in bpy.data.objects if o.type == "MESH"][0]
o.name = "SM_AshLegendBow"
me = o.data
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()


# Grenze Sehne/Holz je 1-cm-Scheibe: größte Lücke in x (Sehne liegt bei x ≈ -0,19, das Holz rechts davon; an den Spitzen wandert die Lücke)
grenze = {}
for v in bm.verts:
    if abs(v.co.z) < SEHNE_Z:
        grenze.setdefault(int((v.co.z + 2.0) / 0.01), []).append(v.co.x)
for k, xs in grenze.items():
    xs.sort()
    g = max(range(1, len(xs)), key=lambda i: xs[i] - xs[i - 1]) if len(xs) > 1 else 0
    grenze[k] = (xs[g - 1] + xs[g]) / 2 if g and xs[g] - xs[g - 1] > 0.003 and xs[g - 1] < -0.13 else -9.0


def ist_sehne(v):
    return abs(v.co.z) < SEHNE_Z and v.co.x < grenze.get(int((v.co.z + 2.0) / 0.01), -9.0)


sehne_faces = [f for f in bm.faces if all(ist_sehne(v) for v in f.verts)]
print("LEGENDUV Sehnen-Flächen", len(sehne_faces), "von", len(bm.faces))
# Sehne abtrennen: Flächen in ein eigenes Mesh kopieren und hier löschen
bm_s = bmesh.new()
alt_neu = {}
for f in sehne_faces:
    vs = []
    for v in f.verts:
        if v.index not in alt_neu:
            alt_neu[v.index] = bm_s.verts.new(v.co)
        vs.append(alt_neu[v.index])
    try:
        bm_s.faces.new(vs)
    except ValueError:
        pass
# Sehne dünner: je 1-cm-Scheibe um die eigene Mitte schrumpfen
scheiben = {}
for v in bm_s.verts:
    scheiben.setdefault(int((v.co.z + 2.0) / 0.01), []).append(v)
for vs in scheiben.values():
    mx = sum(v.co.x for v in vs) / len(vs)
    my = sum(v.co.y for v in vs) / len(vs)
    for v in vs:
        v.co.x = mx + (v.co.x - mx) * SEHNE_DICKE
        v.co.y = my + (v.co.y - my) * SEHNE_DICKE
bmesh.ops.delete(bm, geom=sehne_faces, context="FACES")
# Löcher am Übergang schließen (Rand der Sehne am Holz)
raender = [e for e in bm.edges if e.is_boundary]
if raender:
    bmesh.ops.holes_fill(bm, edges=raender, sides=0)
bm.verts.ensure_lookup_table()

# ---- Mittellinie je z-Scheibe (ohne Sehne)
zmin = min(v.co.z for v in bm.verts)
zmax = max(v.co.z for v in bm.verts)
n = int((zmax - zmin) / SCHEIBE) + 1
summen = [[0.0, 0.0, 0] for _ in range(n)]
for v in bm.verts:
    i = min(n - 1, int((v.co.z - zmin) / SCHEIBE))
    summen[i][0] += v.co.x
    summen[i][1] += v.co.y
    summen[i][2] += 1
mitten = []
for i, (sx, sy, k) in enumerate(summen):
    mitten.append((sx / k, sy / k) if k else mitten[-1] if mitten else (0.0, 0.0))


def mitte(z):
    t = (z - zmin) / SCHEIBE - 0.5
    i = max(0, min(n - 2, int(t)))
    f = max(0.0, min(1.0, t - i))
    return (mitten[i][0] + (mitten[i + 1][0] - mitten[i][0]) * f, mitten[i][1] + (mitten[i + 1][1] - mitten[i][1]) * f)


# ---- UV: u längs, v Winkel (Naht am Bauch, -x)
uv = bm.loops.layers.uv.verify()
for f in bm.faces:
    vs = []
    for loop in f.loops:
        p = loop.vert.co
        mx, my = mitte(p.z)
        u = (p.z - zmin) / (zmax - zmin)
        v = math.atan2(p.y - my, p.x - mx) / (2 * math.pi) + 0.5
        vs.append(v)
    # Naht: wenn v innerhalb einer Fläche um mehr als 0,5 springt, die kleinen Werte um 1 anheben
    if max(vs) - min(vs) > 0.5:
        vs = [v + 1.0 if v < 0.5 else v for v in vs]
    for loop, v in zip(f.loops, vs):
        p = loop.vert.co
        loop[uv].uv = ((p.z - zmin) / (zmax - zmin), v)
bm.to_mesh(me)
bm.free()

# ---- Sehne als eigenes Objekt
me_s = bpy.data.meshes.new("Sehne")
bm_s.to_mesh(me_s)
bm_s.free()
sehne = bpy.data.objects.new("Sehne", me_s)
bpy.context.scene.collection.objects.link(sehne)
print("LEGENDUV Sehne Punkte", len(me_s.vertices), "Holz Punkte", len(me.vertices), "z", round(zmin, 3), round(zmax, 3))


def material(name, farbe, rauh, textur=None, metall=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*farbe, 1.0)
    b.inputs["Roughness"].default_value = rauh
    b.inputs["Metallic"].default_value = metall
    if textur:
        tn = m.node_tree.nodes.new("ShaderNodeTexImage")
        tn.image = bpy.data.images.load(textur)
        m.node_tree.links.new(tn.outputs["Color"], b.inputs["Base Color"])
    return m


me.materials.clear()
me.materials.append(material("M_AshLegend_Holz", (0.2, 0.14, 0.1), 0.55, TEXTUR))
me_s.materials.append(material("M_AshLegend_Sehne", (0.09, 0.075, 0.06), 0.85))
for m in (me, me_s):
    for p in m.polygons:
        p.use_smooth = True
bpy.ops.object.select_all(action="DESELECT")
o.select_set(True)
sehne.select_set(True)
bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.gltf(filepath=aus + ".glb", use_selection=True, export_format="GLB")
# FBX für Unreal: Bogen auf X, Sehne +Y (Blender; in Unreal -Y), Mitte im Ursprung – wie legend_bauen.py. Drehung (x,y,z) -> (z, -x, -y)
dz = (zmin + zmax) / 2
for ob in (o, sehne):
    for v in ob.data.vertices:
        x, y, z = v.co
        v.co = Vector((z - dz, -x, -y))
# Sehne ins Holz-Objekt (ein Mesh, zwei Material-Slots; bogen_rig.py erkennt die Sehne als eigene Insel)
bpy.ops.object.join()
o.name = "SM_AshLegendBow"
print("LEGENDUV Maße cm", [round(d * 100, 1) for d in o.dimensions], "Materialien", [m.name for m in o.data.materials])
bpy.ops.export_scene.fbx(filepath=aus + ".fbx", use_selection=True, object_types={"MESH"}, apply_unit_scale=True, mesh_smooth_type="FACE", bake_anim=False, path_mode="COPY", embed_textures=False)
print("LEGENDUV geschrieben", aus + ".glb", aus + ".fbx")
