# Blender (Hintergrund): Siegelkette nach S7evens Vorbild (07.10.): länglich-sechseckige Bronzeplatte mit dem Siegel-Zeichen A
# (Gravur über Textur/Normalkarte aus Tools/blender/out/siegel/T_Siegel_Maske.png), Öse + Ring oben, geflochtene Lederschnur
# (3 Stränge) als flach liegende Schlaufe mit Metallhülse. Liegt flach (+Z oben), Pivot Plattenmitte.
# Materialslots: Metall (Platte/Öse/Ring/Hülse; Vorderseite trägt das Zeichen, sonst schlichte Ecke der Textur), Leder.
# Export: Tools/blender/out/siegel/SM_AshSiegelkette_001.fbx
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_siegelkette.py
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "siegel")
OUT = os.path.join(D, "SM_AshSiegelkette_001.fbx")
bpy.ops.wm.read_factory_settings(use_empty=True)
CM = 0.01
OUTLINE = [(-1.7, 4.6), (1.7, 4.6), (3.1, 2.3), (3.1, -1.9), (0.0, -5.4), (-3.1, -1.9), (-3.1, 2.3)]   # cm, Platte
THICK = 2.5   # S7even 07.10.: 2,5 cm, es ist eine Siegel-Rune (vorher 0,6 / 1,4)
SIGIL_W, SIGIL_CY = 6.9, 0.5   # Texturbreite in cm auf der Platte (Zeichen ~5,3 × 6,1 cm), Mitte des Zeichens (S7even 07.10.: mittig, nicht unten an der Spitze); UVs auf 0..1 begrenzt
metal, leather = bpy.data.materials.new("M_Metall"), bpy.data.materials.new("M_Leder")


def finish(ob, mat):
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def plain_uv(me):
    """Nicht-Vorderseiten: kleine schlichte Ecke der Metalltextur (ohne Zeichen)"""
    uv = me.uv_layers.new(name="UVMap") if not me.uv_layers else me.uv_layers[0]
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (0.02 + (co.x / CM % 6) / 100, 0.02 + ((co.y + co.z) / CM % 6) / 100)
    return uv


# --- Platte: Umriss extrudieren, Kanten abrunden, Vorderseite planar auf das Zeichen
bm = bmesh.new()
vs = [bm.verts.new((x * CM, y * CM, THICK / 2 * CM)) for x, y in OUTLINE]
top = bm.faces.new(vs)
ext = bmesh.ops.extrude_face_region(bm, geom=[top])
for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
    v.co.z = -THICK / 2 * CM
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("Platte")
bm.to_mesh(me)
bm.free()
plate = bpy.data.objects.new("Platte", me)
bpy.context.collection.objects.link(plate)
bev = plate.modifiers.new("Fase", "BEVEL")
bev.width = 0.4 * CM
bev.segments = 4
bpy.context.view_layer.objects.active = plate
bpy.ops.object.modifier_apply(modifier="Fase")
me = plate.data
uv = plain_uv(me)
for poly in me.polygons:
    if poly.normal.z > 0.7:   # Vorderseite: Zeichen
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (min(0.985, max(0.015, co.x / CM / SIGIL_W + 0.5)), min(0.985, max(0.015, (co.y / CM - SIGIL_CY) / SIGIL_W + 0.5)))
finish(plate, metal)

# --- Öse (abgerundeter Steg) und Ring
bpy.ops.mesh.primitive_cube_add(size=1)
bail = bpy.context.active_object
bail.scale = (1.8 * CM, 1.4 * CM, 1.6 * CM)
bail.location = (0, 5.1 * CM, 0)
bpy.ops.object.transform_apply(scale=True, location=True)
m = bail.modifiers.new("Fase", "BEVEL"); m.width = 0.2 * CM; m.segments = 2
bpy.ops.object.modifier_apply(modifier="Fase")
plain_uv(bail.data); finish(bail, metal)
bpy.ops.mesh.primitive_torus_add(major_radius=0.95 * CM, minor_radius=0.26 * CM, major_segments=20, minor_segments=8)
ring = bpy.context.active_object
ring.rotation_euler = (0, math.radians(90), 0)
ring.location = (0, 6.45 * CM, 0)
bpy.ops.object.transform_apply(rotation=True, location=True)
plain_uv(ring.data); finish(ring, metal)

# --- Lederschnur: 3 verdrehte Stränge entlang einer flach liegenden Schlaufe (Enden laufen durch den Ring)
def path(t):
    """t 0..1: vom Ring nach oben links, Bogen, zurück rechts zum Ring; Schlaufe ca. 36 cm lang, 13 cm breit"""
    a = 2 * math.pi * t
    y = 7.2 + 18 * (1 - math.cos(a))
    x = -6.5 * math.sin(a) * min(1.0, max(0.12, (y - 7.6) / 5.0))   # unten laufen beide Enden zusammen (durch die Hülse)
    return Vector((x * CM, y * CM, 0.25 * CM * math.sin(3 * a)))


SAMPLES, STRAND_R, TWIST = 420, 0.17, 26
for s in range(3):
    pts = []
    for i in range(SAMPLES + 1):
        t = i / SAMPLES
        p, q = path(t), path(min(t + 1e-3, 1))
        tan = (q - p).normalized() if (q - p).length > 0 else Vector((1, 0, 0))
        nrm = tan.cross(Vector((0, 0, 1))).normalized()
        bin_ = tan.cross(nrm)
        ph = 2 * math.pi * (TWIST * t + s / 3)
        pts.append(p + (nrm * math.cos(ph) + bin_ * math.sin(ph)) * 0.2 * CM)
    cu = bpy.data.curves.new(f"Strang{s}", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = STRAND_R * CM
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p.x, p.y, p.z, 1)
    ob = bpy.data.objects.new(f"Strang{s}", cu)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.active_object
    me = ob.data
    uvl = me.uv_layers.new(name="UVMap") if not me.uv_layers else me.uv_layers[0]
    for poly in me.polygons:   # Leder-UV: entlang der Schnur gekachelt
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = ((co.x + co.z) / CM / 4, co.y / CM / 4)
    finish(ob, leather)
    ob.select_set(False)

# --- Metallhülse um beide Schnurenden über dem Ring
bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.75 * CM, depth=1.6 * CM)
sleeve = bpy.context.active_object
sleeve.scale = (1.0, 1.0, 1.0)
sleeve.rotation_euler = (math.radians(90), 0, 0)
sleeve.location = (0, 8.6 * CM, 0)
bpy.ops.object.transform_apply(rotation=True, location=True)
m = sleeve.modifiers.new("Fase", "BEVEL"); m.width = 0.12 * CM; m.segments = 2
bpy.ops.object.modifier_apply(modifier="Fase")
plain_uv(sleeve.data); finish(sleeve, metal)

# --- zusammenfügen, zwei Slots
bpy.ops.object.select_all(action="SELECT")
bpy.context.view_layer.objects.active = plate
bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
ob.name = "SM_AshSiegelkette_001"
names = [s.material.name.split(".")[0] for s in ob.material_slots]
keep = [0 if names[p.material_index] == "M_Metall" else 1 for p in ob.data.polygons]
ob.data.materials.clear()
ob.data.materials.append(metal)
ob.data.materials.append(leather)
for p, k in zip(ob.data.polygons, keep):
    p.material_index = k
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                         mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
d = ob.dimensions
print(f"ASH-SIEGEL exportiert {OUT}: {d.x / CM:.1f} x {d.y / CM:.1f} x {d.z / CM:.1f} cm, {len(ob.data.polygons)} Flächen")
