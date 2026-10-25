# Kleidung 25.10. abends: Standard-Unterhose = Cultist-Stoffhose (SK_ma_meta_tal_nrw_caster_pants_02, MetaHuman-Maß, Mannequin-Skelett)
# auf Knielänge geschnitten (S7even: keine lange Hose, keine Risse, Leinen). Eingabe: FBX-Export aus dem Lager (Tools/blender/out/kleidung/
# cultist_caster_02.fbx), Ausgabe: SK_AshBruche_Knie.fbx (nur Punkte oberhalb des Schnitts, Gewichte bleiben, Saum offen – Stoff ist zweiseitig).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/kleidung_bruche_knie.py -- <ein.fbx> <aus.fbx> [schnitt_cm=47]
import sys

import bmesh
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
ein, aus = args[0], args[1]
SCHNITT = float(args[2]) if len(args) > 2 else 47.0   # cm, knapp unter dem Knie (MetaHuman-Mann: Knie ≈ 50 cm)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=ein)
hose = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
arm = next(m.object for m in hose.modifiers if m.type == "ARMATURE" and m.object)
bm = bmesh.new(); bm.from_mesh(hose.data)
zs = [v.co.z for v in bm.verts]
einheit = 1.0 if max(zs) > 3.0 else 0.01      # UE-FBX in cm; sonst Meter
schnitt = SCHNITT * einheit
weg = [f for f in bm.faces if all(v.co.z < schnitt for v in f.verts)]
print("KNIE Höhe", round(min(zs), 1), round(max(zs), 1), "Schnitt", schnitt, "Flächen weg", len(weg), "von", len(bm.faces))
bmesh.ops.delete(bm, geom=weg, context="FACES")
# Saum glätten: Randpunkte unterhalb des Schnitts auf Schnitthöhe ziehen, damit die Kante gerade wird
for v in bm.verts:
    if v.is_boundary and v.co.z < schnitt + 1.5 * einheit:
        v.co.z = schnitt
# Bund (oberste 6 cm) 2 cm höher und nur HINTEN bis 1,2 cm nach außen (vorn 1 mm): hinten stieß der Rücken in der Spielhaltung über den
# Bund (Maske Knee endet bei z 109,5), vorn stand der Bund mit 1,2 cm rundum zu weit vom Bauch ab (S7even 25.10. abends: „sitzt zu weit vorne“).
# Vorn/hinten: der MetaHuman-Körper schaut im Modellraum nach -Y (gemessen: Zehen minus Fußwurzel = (0, -1, 0)), hinten ist also +Y.
mx = sum(v.co.x for v in bm.verts) / len(bm.verts); my = sum(v.co.y for v in bm.verts) / len(bm.verts)
z_top = max(v.co.z for v in bm.verts)
hinten = Vector((0.0, 1.0, 0.0))
for v in bm.verts:
    if v.co.z > z_top - 6.0 * einheit:
        t = min(1.0, (v.co.z - (z_top - 6.0 * einheit)) / (4.0 * einheit))
        r = Vector((v.co.x - mx, v.co.y - my, 0.0))
        if r.length > 1e-6:
            rn = r.normalized()
            anteil = max(0.0, rn.dot(hinten))          # 1 = genau hinten, 0 = Seite/vorn
            v.co += rn * ((0.1 + 1.1 * anteil) * einheit * t)
        v.co.z += 2.0 * einheit * t
bm.to_mesh(hose.data); bm.free(); hose.data.update()
hose.name = hose.data.name = "SK_AshBruche_Knie"
for o in bpy.data.objects:
    o.select_set(o in (hose, arm))
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=aus, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False,
                         apply_unit_scale=True, mesh_smooth_type="FACE", use_armature_deform_only=False)
print("KNIE geschrieben", aus, "Punkte", len(hose.data.vertices), "Skelett", arm.name, "Knochen", len(arm.data.bones))
