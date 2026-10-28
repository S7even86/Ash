# 28.10. Essen-Umzug A3: Beete aus dem Ultimate-Farming-Pflanzkasten SM_Planter_D_02 (290 cm, Holzrahmen) auf die drei ESRPG-Größen.
# Rahmen-Grundfläche wie die ESRPG-Beete (klein 94×94, mittel 94×178, groß 182×182 cm), Rahmen 27 cm hoch. Die Erde innerhalb des Rahmens
# wird so angehoben, dass ihre Mitte bei 19 cm liegt (ESRPG-Pflanzsockel z 10–20); der Erdrand außerhalb bleibt am Boden.
# Je Größe zwei Modelle: Beet (Erde + Rahmen) und *_Fertilized (nur die Erde im Rahmen, 0,8 cm höher; ESRPG blendet dort den Dünger ein).
# Aufruf: blender.exe -b --python G:/Game/Tools/blender_beete.py -- <SM_Planter_D_02.fbx> <Ausgabe-Ordner>
import sys
import bmesh
import bpy

ein, aus = sys.argv[sys.argv.index("--") + 1:][:2]
GROESSEN = {"Small": (94.0, 94.0), "Medium": (94.0, 178.0), "Large": (182.0, 182.0)}
RAHMEN = 129.0          # halbe Rahmenbreite im Original (cm)
RAHMEN_Z = (-0.66, 30.05)
ERDE_MITTE, HOEHE, HEBEN = 6.9, 27.0, 12.0


def laden():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.fbx_import(filepath=ein)
    for x in [x for x in bpy.context.scene.objects if x.type != "MESH" or x.name.startswith("UCX_")]:
        bpy.data.objects.remove(x)
    o = next(x for x in bpy.context.scene.objects if x.type == "MESH")
    o.data.transform(o.matrix_basis)          # Objekt-Maßstab 0,01 einrechnen: ab hier Meter
    o.matrix_basis.identity()
    return o


def gewicht(x, y):    # 1 im Rahmen, 0 ab 11 cm außerhalb (Erdrand bleibt liegen)
    d = max(abs(x), abs(y)) - (RAHMEN - 4.0)
    return 1.0 if d <= 0 else max(0.0, 1.0 - d / 15.0)


kz = HOEHE / (RAHMEN_Z[1] - RAHMEN_Z[0])
for name, (bx, by) in GROESSEN.items():
    o = laden()
    me = o.data
    kx, ky = bx / (2 * RAHMEN), by / (2 * RAHMEN)
    erde = {v for p in me.polygons if p.material_index == 0 for v in p.vertices}
    for v in me.vertices:
        x, y, z = (c * 100.0 for c in v.co)
        if v.index in erde:
            z = (z - RAHMEN_Z[0]) * kz + HEBEN * gewicht(x, y)
        else:
            z = (z - RAHMEN_Z[0]) * kz
        v.co = (x * kx / 100.0, y * ky / 100.0, z / 100.0)
    o.name = o.data.name = f"SM_AshCropPlot_{name}"
    bpy.ops.export_scene.fbx(filepath=f"{aus}/SM_AshCropPlot_{name}.fbx", use_selection=False, apply_scale_options="FBX_SCALE_UNITS",
                             mesh_smooth_type="FACE", path_mode="STRIP")
    zs = sorted(me.vertices[i].co.z * 100 for i in erde if gewicht(me.vertices[i].co.x * 100 / kx, me.vertices[i].co.y * 100 / ky) == 1.0)
    print("ASH-BEET", name, tuple(round(d * 100, 1) for d in o.dimensions), "Erde im Rahmen z", round(zs[0], 1), round(zs[len(zs) // 2], 1), round(zs[-1], 1))
    # Dünger-Schicht: nur Erdflächen ganz im Rahmen, leicht angehoben
    bm = bmesh.new()
    bm.from_mesh(me)
    weg = [f for f in bm.faces if f.material_index != 0 or any(abs(v.co.x * 100 / kx) > RAHMEN - 4 or abs(v.co.y * 100 / ky) > RAHMEN - 4 for v in f.verts)]
    bmesh.ops.delete(bm, geom=weg, context="FACES")
    for v in bm.verts:
        v.co.z += 0.008
    bm.to_mesh(me)
    bm.free()
    while len(me.materials) > 1:
        me.materials.pop()
    o.name = o.data.name = f"SM_AshCropPlot_{name}_Fertilized"
    bpy.ops.export_scene.fbx(filepath=f"{aus}/SM_AshCropPlot_{name}_Fertilized.fbx", use_selection=False, apply_scale_options="FBX_SCALE_UNITS",
                             mesh_smooth_type="FACE", path_mode="STRIP")
    print("ASH-BEET", name + "_Fertilized", tuple(round(d * 100, 1) for d in o.dimensions), len(me.polygons), "Flächen")
