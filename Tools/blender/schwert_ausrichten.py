# Schwert-Kapitel Teil 1, Aufgabe 2 (Plan docs/superpowers/plans/2026-10-21-schwert.md). Quellen: Fab-Downloads wooden-sword.zip
# (source/SwordCollection.fbx) und sword_08.zip (Sword_08.fbx) aus dem Download-Ordner, Texturen umbenannt in Ash/Saved/SchwertQuellen/.
# Aufruf: blender -b --factory-startup -P Tools/blender/schwert_ausrichten.py -- <fbx> <aus.fbx> <name> <laenge_cm>
#   Sword_08.fbx -> Tools/blender/out/SM_AshSteelSword.fbx 112.5;  SwordCollection.fbx -> Tools/blender/out/SM_AshWoodSword.fbx 113.6
# Danach: ue_remote.py "G:/Game/Tools/archiv-altes-ash/import_schwerter.py"
# Richtet ein Schwert aus wie das heutige Ash-Schwert (Weapon_Pack SM_Sword): Klinge nach -Z, Griff nach +Z, Parierstange entlang X,
# flache Seite zeigt nach Y; Drehpunkt in der Griffmitte (zwischen Parierstange und Knauf-Ende); Gesamtlänge = <laenge_cm>.
import bpy, sys, numpy as np
from mathutils import Matrix, Vector

fbx, aus, name, laenge = sys.argv[sys.argv.index("--") + 1:]
laenge = float(laenge) / 100.0          # Blender in Metern
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
netze = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in netze:
    o.select_set(True)
bpy.context.view_layer.objects.active = netze[0]
if len(netze) > 1:
    bpy.ops.object.join()
o = bpy.context.view_layer.objects.active
for p in list(bpy.context.scene.objects):          # Leere/Knochen weg, nur das Netz bleibt
    if p is not o:
        bpy.data.objects.remove(p)
o.parent = None
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = o.data
P = np.array([v.co[:] for v in me.vertices])
c = P.mean(axis=0)
w, V = np.linalg.eigh(np.cov((P - c).T))
lang, breit, duenn = V[:, 2], V[:, 1], V[:, 0]
R = np.array([breit, duenn, lang])                    # Zeilen: neue X (Parierstange), Y (flach), Z (Klinge)
if np.linalg.det(R) < 0:
    R[1] = -R[1]
Q = (P - c) @ R.T
z = Q[:, 2]
# Parierstange = Querschnitt mit der groessten Breite entlang Z; Griff liegt auf der kuerzeren Seite
bins = np.linspace(z.min(), z.max(), 101)
idx = np.clip(np.digitize(z, bins) - 1, 0, 99)
breite = np.array([np.ptp(Q[idx == i, 0]) if np.any(idx == i) else 0 for i in range(100)])
g = (bins[breite.argmax()] + bins[breite.argmax() + 1]) / 2
if g - z.min() < z.max() - g:                         # Griff unten -> umdrehen, Griff soll nach +Z
    Q[:, 2] *= -1; Q[:, 0] *= -1; z = Q[:, 2]; g = -g
mitte = (g + z.max()) / 2                              # Griffmitte
Q[:, 2] -= mitte
s = laenge / np.ptp(Q[:, 2])
Q *= s
for v, q in zip(me.vertices, Q):
    v.co = Vector(q)
me.update()
o.name = me.name = name
bpy.ops.export_scene.fbx(filepath=aus, use_selection=False, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                         bake_space_transform=True, object_types={"MESH"}, mesh_smooth_type="FACE", add_leaf_bones=False)
ext = Q.max(axis=0) - Q.min(axis=0)
print("ASHBL", name, "cm", [round(x * 100, 1) for x in ext], "Griff bis", round((Q[:, 2].max()) * 100, 1), "Klinge bis", round(Q[:, 2].min() * 100, 1),
      "Parierstange bei", round((g - mitte) * s * 100, 1), "Dreiecke", sum(len(f.vertices) - 2 for f in me.polygons))
