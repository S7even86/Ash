# Blender (Hintergrund): Regenhaut des Wasserspeichers für Ash (Kapitel 16, S7even 29.10.: Stationen bekommen eigene Modelle).
# Eine Lederhaut, an vier Pfosten gespannt (Ecken in Ash-Koordinaten: hinten ±80/+70 auf 198 cm, vorn ±80/−50 auf 158 cm), hängt zur
# Ablaufstelle über dem Fass (0/−8, etwa 118 cm) durch; leichte Falten, 0,6 cm dick. Das Gestell setzt Tools/archiv-altes-ash/build_wasserspeicher.py
# in Ash. Die Punkte stehen hier in Ash-Koordinaten; beim Anlegen wird y gespiegelt, weil Blender −Y in Ash auf +Y landet.
# Pivot = Ursprung (Fuß der Station). Materialslot: M_Leder (UV: x/y in Metern). Export: Tools/blender/out/SM_AshWaterStorage_Haut.fbx
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python Tools/blender/make_wasserspeicher.py
import math
import os

import bmesh
import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "SM_AshWaterStorage_Haut.fbx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
CM = 0.01
X0, X1, Y0, Y1 = -80.0, 80.0, -50.0, 70.0            # Ash: vorn y = −50, hinten y = +70
Z_VORN, Z_HINTEN = 158.0, 198.0
AX, AY, AZ = 0.0, -8.0, 118.0                        # Ablaufstelle über der Fassmitte
NU, NV = 32, 24


def hoehe(x, y):
    v = (y - Y0) / (Y1 - Y0)
    eben = Z_VORN + (Z_HINTEN - Z_VORN) * v
    dx = (x - AX) / (80.0)
    dy = (y - AY) / ((Y1 - AY) if y > AY else (AY - Y0))
    beule = max(0.0, 1 - dx * dx) * max(0.0, 1 - dy * dy)
    sag = (Z_VORN + (Z_HINTEN - Z_VORN) * (AY - Y0) / (Y1 - Y0)) - AZ
    return eben - sag * beule ** 1.3 + noise.noise(Vector((x * 0.05, y * 0.05, 0.3))) * 1.8 * beule


bm = bmesh.new()
uvl = bm.loops.layers.uv.new("UVMap")
gitter = []
for j in range(NV + 1):
    zeile = []
    for i in range(NU + 1):
        x = X0 + (X1 - X0) * i / NU
        y = Y0 + (Y1 - Y0) * j / NV
        zeile.append(bm.verts.new((x * CM, -y * CM, hoehe(x, y) * CM)))
    gitter.append(zeile)
for j in range(NV):
    for i in range(NU):
        f = bm.faces.new((gitter[j][i], gitter[j][i + 1], gitter[j + 1][i + 1], gitter[j + 1][i]))
        for lp in f.loops:
            lp[uvl].uv = (lp.vert.co.x, lp.vert.co.y)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
if bm.faces[0].normal.z < 0:                          # Oberseite nach oben
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
ex = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))           # Dicke 0,6 cm nach unten
bmesh.ops.translate(bm, vec=Vector((0, 0, -0.6 * CM)), verts=[v for v in ex["geom"] if isinstance(v, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("Haut")
bm.to_mesh(me)
ob = bpy.data.objects.new("SM_AshWaterStorage_Haut", me)
bpy.context.collection.objects.link(ob)
ob.data.materials.append(bpy.data.materials.new("M_Leder"))
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(60))
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                         mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
d = ob.dimensions
print(f"ASH-WASSERSPEICHER exportiert {OUT}: {d.x / CM:.0f} x {d.y / CM:.0f} x {d.z / CM:.0f} cm, tiefster Punkt {min(v.co.z for v in me.vertices) / CM:.0f} cm")

