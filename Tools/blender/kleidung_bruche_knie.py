# Kleidung 25.10. abends: Standard-Unterhose = Cultist-Stoffhose (SK_ma_meta_tal_nrw_caster_pants_02, MetaHuman-Maß, Mannequin-Skelett)
# auf Knielänge geschnitten (S7even: keine lange Hose, keine Risse, Leinen). Eingabe: FBX-Export aus dem Lager (Tools/blender/out/kleidung/
# cultist_caster_02.fbx), Ausgabe: SK_AshBruche_Knie.fbx (nur Punkte oberhalb des Schnitts, Gewichte bleiben, Saum offen – Stoff ist zweiseitig).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/kleidung_bruche_knie.py -- <ein.fbx> <aus.fbx> [schnitt_cm=47] [koerper.fbx]
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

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
# Bund (oberste 6 cm) 4 cm höher und dann auf die Haut gelegt: jeder Bundpunkt wird auf den nächsten Hautpunkt des Rumpfs gesetzt,
# vorn/seitlich 3 mm, hinten 12 mm davor (hinten stieß der Rücken in der Spielhaltung über den Bund; Maske Knee endet bei z 109,5).
# Ein reines Anheben ließ den Bund vorn vom Bauch abstehen, weil der Bauch über der Hüfte nach innen geht (S7even 26.10.: „sitzt generell
# zu weit vorne“). Hinten = +Y (der MetaHuman schaut im Modellraum nach -Y, an den Zehen gemessen). Körper-FBX = 4. Argument.
from mathutils.bvhtree import BVHTree
KOERPER = args[3] if len(args) > 3 else "G:/Game/Tools/blender/out/kleidung/MH_Ash_M_Body_voll.fbx"
bpy.ops.import_scene.fbx(filepath=KOERPER)
koerper = max((o for o in bpy.data.objects if o.type == "MESH" and o is not hose), key=lambda o: len(o.data.vertices))
vg = {g.index: g.name for g in koerper.vertex_groups}
def rumpf(v):
    b = max(v.groups, key=lambda g: g.weight, default=None); n = vg.get(b.group, "") if b else ""
    return n == "pelvis" or n.startswith("spine") or n.startswith("thigh")
kme = koerper.data
ok = [rumpf(v) for v in kme.vertices]
polys = [list(p.vertices) for p in kme.polygons if all(ok[i] for i in p.vertices)]   # nur Rumpf/Becken/Oberschenkel, keine Hände
bvh = BVHTree.FromPolygons([v.co.copy() for v in kme.vertices], polys)
print("KNIE Haut-Flächen für den Bund", len(polys))
mx = sum(v.co.x for v in bm.verts) / len(bm.verts); my = sum(v.co.y for v in bm.verts) / len(bm.verts)
z_top = max(v.co.z for v in bm.verts)
hinten = Vector((0.0, 1.0, 0.0))
for v in bm.verts:
    if v.co.z > z_top - 6.0 * einheit:
        t = min(1.0, (v.co.z - (z_top - 6.0 * einheit)) / (4.0 * einheit))
        v.co.z += 4.0 * einheit * t          # 4 cm (27.10.: mit 2 cm wölbte sich der Bauch in Bewegung gezackt über die Maskenkante)
        ort, nrm, idx, dist = bvh.find_nearest(v.co)
        if ort is None:
            continue
        r = Vector((v.co.x - mx, v.co.y - my, 0.0))
        rn = r.normalized() if r.length > 1e-6 else Vector((0.0, 0.0, 0.0))
        anteil = max(0.0, rn.dot(hinten))
        seite = abs(rn.x)                               # Hüften: 4 mm mehr Luft (27.10.: Haut wölbte sich seitlich über den Bund)
        ziel = ort + nrm * ((0.3 + 0.9 * anteil + 0.4 * seite) * einheit)
        v.co = v.co.lerp(ziel, t)                       # unten weich, oben ganz auf der Haut
# Hose an das MetaHuman-Skelett binden (S7even 27.10.: Hose steht vorn ab und sitzt hinten im Rücken – in Ruhelage passt sie, in der
# Spielhaltung wandert sie, weil sie am Skelett des Pakets hängt und dessen Bindepose nicht die des MetaHuman ist). Alle Knochengruppen der
# Hose gibt es im MetaHuman-Skelett; das Skelett des Pakets fliegt raus, der Import nimmt dann metahuman_base_skel.
# Skin-Gewichte von der Haut übernehmen (nächster Hautpunkt je Hosenpunkt): mit den Paket-Gewichten rutschte der Bund in Bewegung
# ~2 cm gegen die Haut (Bauch wölbte sich gezackt über die Maskenkante, 27.10.). So verformt sich die Hose exakt wie die Haut darunter.
from mathutils.kdtree import KDTree
kd = KDTree(len(kme.vertices))
for i, v in enumerate(kme.vertices):
    kd.insert(v.co, i)
kd.balance()
bm.to_mesh(hose.data); bm.free(); hose.data.update()
gruppen = {g.name: g for g in hose.vertex_groups}
for g in list(hose.vertex_groups):
    hose.vertex_groups.remove(g)
for v in hose.data.vertices:
    co, idx, dist = kd.find(v.co)
    for ge in kme.vertices[idx].groups:
        name = vg[ge.group]
        if name not in gruppen or gruppen[name].name not in hose.vertex_groups:
            gruppen[name] = hose.vertex_groups.new(name=name)
        gruppen[name].add([v.index], ge.weight, "REPLACE")
print("KNIE Gewichte von der Haut übernommen:", len(hose.vertex_groups), "Gruppen")
bm = bmesh.new(); bm.from_mesh(hose.data)
mh_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o is not arm)
for m in list(hose.modifiers):
    if m.type == "ARMATURE":
        hose.modifiers.remove(m)
hose.parent = None
hose.matrix_world = Matrix.Identity(4) if hose.matrix_world.to_scale().x > 0.5 else hose.matrix_world
mod = hose.modifiers.new("Armature", "ARMATURE"); mod.object = mh_arm
hose.parent = mh_arm; hose.matrix_parent_inverse = mh_arm.matrix_world.inverted()
fehlt = sorted({g.name for g in hose.vertex_groups} - {b.name for b in mh_arm.data.bones})
print("KNIE Bindung an", mh_arm.name, len(mh_arm.data.bones), "Knochen; Gruppen ohne Knochen:", fehlt or "keine")
for o in list(bpy.data.objects):
    if o is koerper or o is arm:
        bpy.data.objects.remove(o, do_unlink=True)
arm = mh_arm
arm.name = arm.data.name = "root"   # UE macht den Skelett-Objektnamen zum Wurzelknochen
bm.to_mesh(hose.data); bm.free(); hose.data.update()
hose.name = hose.data.name = "SK_AshBruche_Knie"
for o in bpy.data.objects:
    o.select_set(o in (hose, arm))
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=aus, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False,
                         apply_unit_scale=True, mesh_smooth_type="FACE", use_armature_deform_only=False)
print("KNIE geschrieben", aus, "Punkte", len(hose.data.vertices), "Skelett", arm.name, "Knochen", len(arm.data.bones))
