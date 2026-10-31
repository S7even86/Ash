# Tier-Kapitel 31.10. (S7even: Stall aus der Demokarte zum Modell machen, dazu derselbe Stall aus den House-Forge-Holzteilen): verschmilzt beide Ställe im Ash-Editor zu je einem Modell.
# Türen und Fensterläden bleiben einzeln (Tools/stall_beweglich.json: Lage, Zu-Winkel, Weg zum Öffnen). Baut in einer ungespeicherten Karte, Nanite an.
# Teile: demo (aus AshLager/Saved/windmills_akteure.json) -> /Game/Ash/Systems/Farming/Stall/SM_AshStall_Demo | holz -> SM_AshStall_Holz
# Aufruf: ue_remote.py "G:/Game/Tools/stall_verschmelzen.py <Teil>" --project Ash --timeout 180
import json
import math
import os
import sys
import unreal

TAG = "ASH-VERSCHMELZ"
TEIL = sys.argv[1]
O = "/Game/Ash/Systems/Farming/Stall/SM_"
HF = "/Game/Vendor/HouseForge_01/Meshes/Wood/SM_Wood_"
J = "G:/Game/Tools/stall_beweglich.json"
WEG = ("Fence", "Haystack", "HayBale", "GardenBench", "Pitchfork", "SkySphere", "Apple", "Table", "Basket")
# Zu-Winkel und Öffnungsweg je Teil: Lage im Stall, von der Bauart des Teils abhängig (Herleitung: Scharnier liegt im Ursprung des Modells)
DEMO_BEWEG = {"SM_DoorBig_Left": (0, 100), "SM_DoorBig_Right": (0, -100), "SM_DoorSmall_Left": (0, 100), "SM_DoorSmall_Right": (0, -100)}
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
U = unreal.EditorLoadingAndSavingUtils
offen = [p.get_name() for p in U.get_dirty_map_packages()] + [p.get_name() for p in U.get_dirty_content_packages()]
offen = [o for o in offen if not o.startswith(("/Temp/", "/Game/Ash/Systems/Farming/"))]
if les.is_in_play_in_editor() or offen:
    raise RuntimeError(f"{TAG} Abbruch: Play oder ungespeichert {offen[:8]}")
VORHER = "/Game/Ash/Dev/Maps/L_AshTests_V2"


def tf(x):
    return unreal.Transform(unreal.Vector(*x["ort"]), unreal.Rotator(roll=x["dreh"][0], pitch=x["dreh"][1], yaw=x["dreh"][2]), unreal.Vector(*x["gr"]))


def fensterladen(n, ort):
    # Läden: Paare Mitte zu Mitte. Hinten öffnen nach -y (Modell läuft nach +x), vorn nach +y (Modell läuft nach -x)
    if "BackWindowDoor" in n:
        links = ort[0] in (-110, 50) or round(ort[0]) in (-110, 50)
        return (0, -70) if links else (180, 70)
    return (0, -90) if ort[0] > 0 else (180, 90)


koerper, beweglich = [], []
if TEIL == "demo":
    alle = json.load(open("G:/AshLager/AshLager/Saved/windmills_akteure.json"))
    b = next(x for x in alle if x["netz"].endswith("/SM_BarnBase01"))
    bt = tf(b)
    for x in alle:
        n = x["netz"].split("/")[-1]
        if math.dist(x["ort"][:2], b["ort"][:2]) >= 1100 or abs(x["ort"][2] - b["ort"][2]) >= 1500 or any(w in n for w in WEG):
            continue
        rel = unreal.MathLibrary.make_relative_transform(tf(x), bt)
        r = rel.rotation.rotator()
        ort = [round(rel.translation.x), round(rel.translation.y), round(rel.translation.z)]
        if n in DEMO_BEWEG or "WindowDoor" in n or "Window_Door" in n:
            zu, weg = DEMO_BEWEG.get(n) or fensterladen(n, ort)
            beweglich.append({"netz": x["netz"], "ort": ort, "zu": zu, "weg": weg})
        else:
            koerper.append({"netz": x["netz"], "ort": ort, "dreh": [r.roll, r.pitch, r.yaw], "gr": [rel.scale3d.x, rel.scale3d.y, rel.scale3d.z]})
else:
    # Grundriss wie der Demo-Stall in 3-m-Teilen: 6 m breit (x -300..300), 9 m lang (y -450..450), Wandhöhe 3 m, First in Längsrichtung bei x = 0
    def teil(n, x, y, z, gier):
        koerper.append({"netz": HF + n, "ort": [x, y, z], "dreh": [0, 0, gier], "gr": [1, 1, 1]})

    for x in (-150, 150):   # Boden
        for y in (-300, 0, 300):
            teil("Foundation", x + 150, y + 150, 0, 0)
    # Längswände: Teil läuft bei Gier 0 von y bis y-300
    teil("Wall", -300, 150, 0, 0); teil("WallWindow", -300, -150, 0, 0); teil("Wall", -300, 450, 0, 0)   # linke Seite mit Fenster
    teil("Wall", 300, -450, 0, 180); teil("Doorway", 300, -150, 0, 180); teil("Doorway", 300, 150, 0, 180)   # rechte Seite mit Doppeltür
    # Stirnseiten: Gier 90 läuft von x nach x+300, Gier 270 nach x-300
    teil("Doorway", -300, 450, 0, 90); teil("Doorway", 0, 450, 0, 90)   # vorn Doppeltür
    teil("WallWindow", 300, -450, 0, 270); teil("WallWindow", 0, -450, 0, 270)   # hinten zwei Fenster
    # Giebel: Schrägwand ist am Ursprung hoch, R läuft bei Gier 0 nach -y, L nach +y; beide setzen in der Mitte an
    teil("Wall_Tri_R", 0, 450, 300, 90); teil("Wall_Tri_L", 0, 450, 300, 90)
    teil("Wall_Tri_R", 0, -450, 300, 270); teil("Wall_Tri_L", 0, -450, 300, 270)
    # Dach: das Teil ist bei Gier 0 am kleinen x hoch. Rechte Schräge bei x = 300, linke gedreht bei x = -300
    for y in (450, 150, -150):
        teil("Roof", 300, y, 300, 0)
        teil("Roof", -300, y - 300, 300, 180)

    def tuer(n, x, y, z, zu, weg):
        beweglich.append({"netz": HF + n, "ort": [x, y, z], "zu": zu, "weg": weg})

    # Türmodell: Scharnier im Ursprung, läuft nach -y, 2,14 m hoch, unten 114 cm unter dem Ursprung; Öffnung in der Rahmenmitte (95 cm vom Rand)
    H = 114
    tuer("Door", -205, 450, H, 90, 100); tuer("Door", 95, 450, H, 90, 100)   # vorn
    tuer("Door", 300, -55, H, 180, -100); tuer("Door", 300, 245, H, 180, -100)   # Seite
    # Fensterläden: L läuft nach -y, R nach +y, Paar in der Wandmitte, öffnen nach außen
    W = 150
    tuer("Window_L", -300, -250, W, 0, -90); tuer("Window_R", -300, -350, W, 0, 90)
    for x0 in (300, 0):
        tuer("Window_L", x0 - 100, -450, W, 270, -90); tuer("Window_R", x0 - 200, -450, W, 270, 90)
ZIEL = O + ("AshStall_Demo" if TEIL == "demo" else "AshStall_Holz")
unreal.EditorAssetLibrary.delete_asset(ZIEL)
U.new_blank_map(False)
ak = []
for x in koerper:
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*x["ort"]), unreal.Rotator(roll=x["dreh"][0], pitch=x["dreh"][1], yaw=x["dreh"][2]))
    a.set_actor_scale3d(unreal.Vector(*x["gr"]))
    a.static_mesh_component.set_static_mesh(unreal.load_asset(x["netz"]))
    ak.append(a)
s = unreal.MeshMergingSettings()
s.set_editor_property("merge_physics_data", True)
s.set_editor_property("merge_materials", False)
typ = type(s.get_editor_property("pivot_type"))
s.set_editor_property("pivot_type", typ.WORLD_ORIGIN if hasattr(typ, "WORLD_ORIGIN") else [getattr(typ, n) for n in dir(typ) if "ORIGIN" in n or "ZERO" in n][0])
o = unreal.MergeStaticMeshActorsOptions()
o.set_editor_property("base_package_name", ZIEL.replace("/SM_AshStall", "/AshStall"))   # die Engine setzt SM_ davor
o.set_editor_property("destroy_source_actors", False)
o.set_editor_property("spawn_merged_actor", False)
o.set_editor_property("mesh_merging_settings", s)
print(TAG, "verschmolzen", sme.merge_static_mesh_actors(ak, o))
m = unreal.load_asset(ZIEL)
n = m.get_editor_property("nanite_settings")
n.set_editor_property("enabled", True)
m.set_editor_property("nanite_settings", n)
b = m.get_editor_property("body_setup")
if b:
    b.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)   # Türöffnungen bleiben begehbar
bb = m.get_bounding_box()
print(TAG, "Maße cm", [round(v) for v in (bb.min.x, bb.max.x, bb.min.y, bb.max.y, bb.min.z, bb.max.z)], "Dreiecke", m.get_num_triangles(0), "Materialien", len(m.static_materials), "Teile", len(ak))
print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(m, only_if_is_dirty=False))
daten = json.load(open(J, encoding="utf-8")) if os.path.exists(J) else {}
daten[TEIL] = beweglich
json.dump(daten, open(J, "w", encoding="utf-8"), indent=0)
print(TAG, "beweglich", [(x["netz"].split("/")[-1], x["ort"], x["zu"], x["weg"]) for x in beweglich])
# Nanite setzt ein Merkmal an den Material-Instanzen des Pakets
for q in U.get_dirty_content_packages():
    if "/Vendor/" in q.get_name() and "/Materials/" in q.get_name():
        unreal.EditorAssetLibrary.save_asset(q.get_name(), only_if_is_dirty=False)
les.load_level(VORHER)
