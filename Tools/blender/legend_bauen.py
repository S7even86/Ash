# Neuer legendärer Bogen nach dem Konzeptbild (S7even 21.10.: „K1 = Konzeptbild in Blender neu bauen“): dunkles Holz mit rundem Querschnitt,
# schwarzer Ledergriff, Bronzebeschläge, Knochen-/Geweihspitzen, Runen (Textur), Sehne. Prozedural, damit Maße als Stellknöpfe bleiben.
# Lage wie die bisherigen Bogen-FBX (bogen_rig.py): Bogen auf X, Mitte im Ursprung, Spitzen zur Sehne bei +Y, Griff bei -Y, Sehne gerade auf +Y;
# in Unreal liegt die Sehne dann auf -Y (FBX-Rundweg spiegelt Y). Maße in Metern.
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/legend_bauen.py -- <aus.fbx> <holz_textur.png> [laenge=1.52]
import math
import sys

import bmesh
import bpy
from mathutils import Vector

arg = sys.argv[sys.argv.index("--") + 1:]
aus, TEXTUR = arg[0], arg[1]
LAENGE = float(arg[2]) if len(arg) > 2 else 1.52
L = LAENGE / 2 - 0.055   # Holz; die Knochenspitzen (~5,5 cm je Seite) füllen auf die Gesamtlänge auf
# ---- Stellknöpfe (Radius in m)
R_GRIFF, R_ARM, R_SPITZE = 0.019, 0.015, 0.008     # Holz: Griff / Wurfarm / vor der Spitze (Stufe 3 ≈ Cool Bow)
FLACH = 1.3                                        # Wurfarm quer (z) breiter als dick (y): D-Querschnitt
BIEGUNG, RECURVE = 0.115, 0.075                    # Durchbiegung zur Sehne hin, zusätzlicher Rückschwung der Spitzen (Konzept: deutlicher Recurve)
GRIFF_Y = -0.035                                   # Griffmitte liegt so weit hinter der Bogenmitte (wie das alte Modell)
SEHNE_R = 0.0022
LEDER_BREITE, LEDER_WINDUNGEN = 0.10, 11           # Griffwicklung
RINGE, SEG = 160, 20                               # Auflösung Holz


def profil(t):
    """Mittellinie und Radius bei t in [-1, 1] (t = x / L)."""
    a = abs(t)
    y = BIEGUNG * a ** 2 + RECURVE * max(0.0, (a - 0.72) / 0.28) ** 2 + GRIFF_Y
    if a < 0.07:
        r = R_GRIFF
    elif a < 0.2:
        r = R_GRIFF + (R_ARM - R_GRIFF) * (a - 0.07) / 0.13
    elif a < 0.85:
        r = R_ARM
    else:
        r = R_ARM + (R_SPITZE - R_ARM) * (a - 0.85) / 0.15
    return Vector((t * L, y, 0.0)), r


def material(name, farbe, rauh=0.6, metall=0.0, textur=None, leucht=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*farbe, 1.0)
    b.inputs["Roughness"].default_value = rauh
    b.inputs["Metallic"].default_value = metall
    if leucht:
        b.inputs["Emission Color"].default_value = (*farbe, 1.0)
        b.inputs["Emission Strength"].default_value = leucht
    if textur:
        tn = m.node_tree.nodes.new("ShaderNodeTexImage")
        tn.image = bpy.data.images.load(textur)
        m.node_tree.links.new(tn.outputs["Color"], b.inputs["Base Color"])
    return m


bpy.ops.wm.read_factory_settings(use_empty=True)
M_HOLZ = material("M_AshLegend_Holz", (0.22, 0.14, 0.09), 0.55, textur=TEXTUR)
M_LEDER = material("M_AshLegend_Leder", (0.03, 0.025, 0.022), 0.75)
M_BRONZE = material("M_AshLegend_Bronze", (0.62, 0.42, 0.18), 0.35, metall=1.0)
M_KNOCHEN = material("M_AshLegend_Knochen", (0.86, 0.8, 0.68), 0.5, leucht=0.15)
M_SEHNE = material("M_AshLegend_Sehne", (0.35, 0.3, 0.24), 0.8)

# ---- Holz als Rohr entlang der Mittellinie mit UV (u längs, v Winkel)
bm = bmesh.new()
uv_layer = bm.loops.layers.uv.new("UVMap")
ringe = []
for i in range(RINGE + 1):
    t = -1.0 + 2.0 * i / RINGE
    c, r = profil(t)
    # Tangente für die Ringebene
    c2, _ = profil(min(1.0, t + 0.01))
    c1, _ = profil(max(-1.0, t - 0.01))
    tang = (c2 - c1).normalized()
    n1 = Vector((0, 0, 1))
    n2 = tang.cross(n1).normalized()   # in der Bogenebene, quer zur Tangente
    ring = []
    for k in range(SEG):
        w = 2 * math.pi * k / SEG
        p = c + n2 * (math.cos(w) * r) + n1 * (math.sin(w) * r * FLACH)
        ring.append(bm.verts.new(p))
    ringe.append(ring)
bm.verts.ensure_lookup_table()
for i in range(RINGE):
    for k in range(SEG):
        a, b = ringe[i][k], ringe[i][(k + 1) % SEG]
        c, d = ringe[i + 1][(k + 1) % SEG], ringe[i + 1][k]
        f = bm.faces.new((a, b, c, d))
        u0, u1 = i / RINGE, (i + 1) / RINGE
        v0, v1 = k / SEG, (k + 1) / SEG
        for loop, (u, v) in zip(f.loops, ((u0, v0), (u0, v1), (u1, v1), (u1, v0))):
            loop[uv_layer].uv = (u, v)
# Enden schließen
for ring in (ringe[0], ringe[-1]):
    bm.faces.new(ring if ring is ringe[-1] else list(reversed(ring)))
bm.normal_update()
me = bpy.data.meshes.new("Holz")
bm.to_mesh(me)
bm.free()
holz = bpy.data.objects.new("SM_AshLegendBow", me)
bpy.context.scene.collection.objects.link(holz)
me.materials.append(M_HOLZ)
for p in me.polygons:
    p.use_smooth = True


def zylinder(name, p0, p1, r, mat, seg=16):
    d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=d.length, location=(p0 + p1) / 2)
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def torus(name, c, tang, r_gross, r_klein, mat):
    bpy.ops.mesh.primitive_torus_add(major_radius=r_gross, minor_radius=r_klein, major_segments=28, minor_segments=10, location=c)
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = tang.to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


teile = []
# ---- Ledergriff: Windungen als leicht schräge Tori
for i in range(LEDER_WINDUNGEN):
    t = (-LEDER_BREITE / 2 + LEDER_BREITE * (i + 0.5) / LEDER_WINDUNGEN) / L
    c, r = profil(t)
    teile.append(torus(f"Leder_{i}", c + Vector((0, 0.002 * (i % 2), 0)), Vector((1, 0.12, 0)), r + 0.0025, 0.0045, M_LEDER))
# ---- Bronzebeschläge an den Griffenden und kurz vor den Spitzen
for t in (-(LEDER_BREITE / 2 + 0.012) / L, (LEDER_BREITE / 2 + 0.012) / L, -0.86, 0.86):
    c, r = profil(t)
    c2, _ = profil(t + 0.02)
    tang = (c2 - c).normalized()
    teile.append(zylinder(f"Bronze_{t:+.2f}", c - tang * 0.009, c + tang * 0.009, r * (1.0 if abs(t) > 0.5 else 1.0) + 0.004, M_BRONZE, 20))
# ---- Knochenspitzen: gebogene Klaue aus Kegeln, zur Sehne hin
for s in (-1, 1):
    c, r = profil(s * 1.0)
    c2, _ = profil(s * 0.97)
    tang = (c - c2).normalized()
    hoch = Vector((0, 1, 0))
    p0 = c
    p1 = c + tang * 0.045 + hoch * 0.02
    p2 = p1 + tang * 0.025 + hoch * 0.035
    teile.append(zylinder(f"Knochen_{s}_a", p0, p1, r + 0.003, M_KNOCHEN, 14))
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=r + 0.002, radius2=0.0015, depth=(p2 - p1).length, location=(p1 + p2) / 2)
    k = bpy.context.active_object
    k.name = f"Knochen_{s}_b"
    k.rotation_euler = (p2 - p1).to_track_quat("Z", "Y").to_euler()
    k.data.materials.append(M_KNOCHEN)
    teile.append(k)
    # Sehnen-Ende merken
    if s < 0:
        sehne_a = p1 + hoch * 0.008
    else:
        sehne_b = p1 + hoch * 0.008
# ---- Sehne: gerade Verbindung der beiden Spitzen (eigenes dünnes Teil, bogen_rig.py erkennt es als Sehne)
y_sehne = max(sehne_a.y, sehne_b.y)
sehne = zylinder("Sehne", Vector((sehne_a.x, y_sehne, 0)), Vector((sehne_b.x, y_sehne, 0)), SEHNE_R, M_SEHNE, 8)
print("LEGEND Sehne y", round(y_sehne, 3), "Länge", round(sehne_b.x - sehne_a.x, 3))
# ---- Zierteile mit dem Holz verbinden (ein Mesh, mehrere Material-Slots), Sehne bleibt eigenes Objekt im selben Mesh? -> alles ein Objekt
bpy.ops.object.select_all(action="DESELECT")
holz.select_set(True)
for o in teile:
    o.select_set(True)
sehne.select_set(True)
bpy.context.view_layer.objects.active = holz
bpy.ops.object.join()
bpy.ops.object.shade_smooth()
holz.name = "SM_AshLegendBow"
print("LEGEND Teile", len(teile) + 2, "Punkte", len(holz.data.vertices), "Materialien", [m.name for m in holz.data.materials],
      "Maße cm", [round(d * 100, 1) for d in holz.dimensions])
bpy.ops.object.select_all(action="DESELECT")
holz.select_set(True)
bpy.ops.export_scene.fbx(filepath=aus, use_selection=True, object_types={"MESH"}, apply_unit_scale=True, mesh_smooth_type="FACE", bake_anim=False, path_mode="COPY", embed_textures=False)
print("LEGEND geschrieben", aus)
