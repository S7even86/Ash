# Kleidung Aufgabe 4b (Plan docs/superpowers/plans/2026-10-25-kleidung.md): Bruche als Lumpen (S7even 25.10.: „das sollen wirklich Lumpen als
# Unterhose sein … muss auch nicht so genau geschneidert sein“).
# Eingabe: FBX-Export des Standardstücks MH_Ash_M_Outfits (Hemd + kurze Hose, MetaHuman-Skelett). Ausgabe: nur die Hose, umgebaut:
#   - Hemd weg; Bund bleibt (normaler Stoff), aber der Saum wird schief und ungleich lang (Rauschen je Bein, rechts länger als links),
#   - Beine um ca. 6–10 cm verlängert (Saum-Ring nach unten gezogen, Gewichte bleiben Oberschenkel),
#   - Oberfläche leicht verbeult (kleines Rauschen auf allen Punkten außer dem Bund), damit nichts wie frisch gebügelt wirkt,
#   - keine Punktfarben (das Epic-Material verrechnet sie; Risse kämen über eine eigene Maske im Material).
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/blender/kleidung_bruche.py -- <ein.fbx> <aus.fbx> [laenge_cm=8] [staerke=1.0]
import math
import random
import sys

import bmesh
import bpy
from mathutils import Vector, noise

args = sys.argv[sys.argv.index("--") + 1:]
ein, aus = args[0], args[1]
LAENGE = float(args[2]) / 100.0 if len(args) > 2 else 0.08     # m; wird unten auf die Einheit der Datei (cm) umgerechnet
STAERKE = float(args[3]) if len(args) > 3 else 1.0
random.seed(25)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=ein)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
print("BRUCHE Objekte", [(o.name, len(o.data.vertices)) for o in meshes])
hose = next((o for o in meshes if "short" in o.name.lower() or "hose" in o.name.lower()), None)
if hose is None:
    # Hemd und Hose sind oft ein Objekt mit zwei Materialien: nach Material trennen und das untere behalten
    o = max(meshes, key=lambda m: len(m.data.vertices))
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="MATERIAL")
    bpy.ops.object.mode_set(mode="OBJECT")
    teile = [m for m in bpy.data.objects if m.type == "MESH"]
    hose = min(teile, key=lambda m: sum((m.matrix_world @ v.co).z for v in m.data.vertices) / max(len(m.data.vertices), 1))
    print("BRUCHE getrennt, Hose =", hose.name, "Materialien", [m.name for m in hose.data.materials])
for o in list(bpy.data.objects):
    if o.type == "MESH" and o is not hose:
        bpy.data.objects.remove(o, do_unlink=True)
arm = next(m.object for m in hose.modifiers if m.type == "ARMATURE" and m.object)

bm = bmesh.new()
bm.from_mesh(hose.data)
bm.verts.ensure_lookup_table()
# Bund bleibt: der graue Rand war nicht der Bund, sondern die auf die MetaHuman-Haut gemalte Unterwäsche (Becken-Maske in AC_AshKleidung);
# der dunkle Bund kam aus der AO-Textur des Epic-Stücks (kleidung_setup.py bruche_ao), die Normalen waren in Ordnung.
zs = [v.co.z for v in bm.verts]
z_min, z_max = min(zs), max(zs)
hoehe = z_max - z_min
# UE-FBX kommt in Zentimetern (Hose ~31 hoch): Längen entsprechend skalieren
einheit = 100.0 if hoehe > 3.0 else 1.0
LAENGE = LAENGE * einheit
mitte_x = sum(v.co.x for v in bm.verts) / len(bm.verts)
mitte_y = sum(v.co.y for v in bm.verts) / len(bm.verts)
# Saum = offene Kanten im unteren Drittel; Bund = offene Kanten im oberen Drittel
saum = [v for v in bm.verts if v.is_boundary and v.co.z < z_min + hoehe * 0.35]
bund = {v.index for v in bm.verts if v.is_boundary and v.co.z > z_max - hoehe * 0.3}
print("BRUCHE Höhe", round(hoehe, 3), "Saumpunkte", len(saum), "Bundpunkte", len(bund))

# 0) Bund nach außen: in der Ruhelage liegt der Bund nur 2–6 mm vor der Haut; in der Play-Haltung schob sich die Haut darüber und der
#    Bund verschwand hinter der (maskierten) Haut (25.10., „Was soll der graue Rand?“). Oberes Viertel radial nach außen, oben 1,2 cm, auslaufend (2 cm stand sichtbar ab).
#    Dazu der Bund 2,5 cm höher (oben voll, am Bundansatz 0), damit er die gemalte Unterwäsche der Haut ganz bedeckt und der ausgeblendete
#    Hautstreifen (Maske Waist, kleidung_masken.py) ganz hinter dem Bund liegt.
BUND_AUSSEN, BUND_HOCH = 0.012 * einheit, 0.025 * einheit
z0 = z_max - hoehe * 0.25
z_bund = z_max - hoehe * 0.12
for v in bm.verts:
    if v.co.z > z0:
        r = Vector((v.co.x - mitte_x, v.co.y - mitte_y, 0.0))
        if r.length > 1e-6:
            v.co += r.normalized() * (BUND_AUSSEN * min(1.0, 1.5 * (v.co.z - z0) / (hoehe * 0.25)))
    if v.co.z > z_bund:
        v.co.z += BUND_HOCH * (v.co.z - z_bund) / (z_max - z_bund)
# 1) Verlängern + schiefer Saum: jedes Bein für sich (links/rechts über x), Rauschen entlang des Umfangs
for v in saum:
    seite = 1.0 if v.co.x > mitte_x else -1.0
    winkel = math.atan2(v.co.y, v.co.x - mitte_x - seite * 0.08)
    welle = 0.5 + 0.5 * math.sin(winkel * 3.0 + seite * 1.7)                   # grobe Zacken
    fein = noise.noise(Vector((v.co.x * 40.0, v.co.y * 40.0, seite)))         # feiner Fransen-Anteil
    laenger = LAENGE * (0.6 + 0.8 * welle + 0.3 * fein) * (1.15 if seite > 0 else 0.85)
    v.co.z -= laenger * STAERKE
# 2) Saum-Nachbarn mitziehen, damit keine Spitzen entstehen (ein Ring nach oben, halbe Strecke)
for v in saum:
    for e in v.link_edges:
        n = e.other_vert(v)
        if not n.is_boundary and n.co.z < z_min + hoehe * 0.5:
            n.co.z -= (LAENGE * 0.35) * STAERKE
# 3) Beulen überall außer am Bund
for v in bm.verts:
    if v.index in bund:
        continue
    d = noise.noise(Vector((v.co.x * 25.0, v.co.y * 25.0, v.co.z * 25.0)))
    v.co += v.normal * (0.004 * einheit * d * STAERKE)
# 4) Punktfarben neutral lassen: das Epic-Kleidungsmaterial verrechnet die Punktfarbe (rote Riss-Markierung erschien als Blutflecken, 25.10.)
for layer in list(bm.loops.layers.color.keys()):
    bm.loops.layers.color.remove(bm.loops.layers.color[layer])
bm.to_mesh(hose.data)
bm.free()
hose.data.update()
hose.name = "SK_AshBruche"
hose.data.name = "SK_AshBruche"
arm.name = "root"   # UE macht den Skelett-Objektnamen zum Wurzelknochen
arm.data.name = "root"
if hose.data.materials:
    hose.data.materials[0].name = "Bruche"
    while len(hose.data.materials) > 1:
        hose.data.materials.pop()

for o in bpy.data.objects:
    o.select_set(o in (hose, arm))
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=aus, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False,
                         apply_unit_scale=True, mesh_smooth_type="FACE", use_armature_deform_only=False, colors_type="NONE")
print("BRUCHE geschrieben", aus, "Punkte", len(hose.data.vertices), "Skelett", arm.name, "Knochen", len(arm.data.bones))
