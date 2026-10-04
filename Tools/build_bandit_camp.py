# Banditenlager im Tal (02.10.2026, mit S7even): setzt das Grundgerüst auf Platz 3 (Anhöhe x 136 m / y 256 m, Platzsuche
# Tools/find_camp_spots.py). S7even verschiebt, ergänzt und schmückt danach von Hand.
#   - Palisadenring (ESRPG SM_Spike_Wall_01) Ø ca. 35 m, folgt dem Gelände; Tor (SM_Spike_Gateframe_01) Richtung Dorf,
#     Schleichlücke gegenüber.
#   - Feuerstelle in der Mitte (SM_Campfire_001 + MGE NS_Fire), 3 Stämme als Sitze.
#   - 2 Wachtürme (SM_Tower_001) links/rechts hinter dem Tor, 4 Zelte (SM_Tent_001) im hinteren Halbkreis,
#     Anführer-Ecke gegenüber dem Tor (Truhe, Waffenständer), Gefangenenkäfig, Fässer und Kisten.
#   - 6 Banditen-Markierungen (Target Point): Bandit_Nah_1..3, Bandit_Bogen_1..2 (oben auf den Türmen), Bandit_Anfuehrer
#     (werden in Paket 7 Task 7 zu BP_AshSpawnPoint).
# Alles im Outliner-Ordner "Banditenlager", Namen "Lager_…", eine einzige Rückgängig-Aktion (Strg+Z). Speichert die neuen
# Actors nur, wenn vorher keine anderen Karten-Änderungen offen waren. Bricht ab, wenn es den Ordner schon gibt.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/build_bandit_camp.py --timeout 60   (L_AshValley offen, kein Play)
import math
import unreal

CENTER = (13600.0, 25600.0)     # cm (Platz 3)
VILLAGE = (500.0, 2200.0)       # cm (Dorfmitte)
RADIUS = 1750.0                 # Palisade
SEGMENTS = 26                   # 4,3-m-Stücke auf dem Ring (leichte Überlappung)
FOLDER = "Banditenlager"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-CAMP: Play läuft")
if not world.get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshValley_Alt"):
    raise RuntimeError("ASH-CAMP: L_AshValley ist nicht geladen")
actors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
if any(str(a.get_folder_path()) == FOLDER for a in actors):
    raise RuntimeError("ASH-CAMP: Ordner Banditenlager gibt es schon – nichts gesetzt")
existing_tp = [a.get_actor_label() for a in actors if a.get_actor_label().startswith("Bandit_")]
dirty_before = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]


def mesh(path):
    m = unreal.load_asset(path)
    if not m:
        raise RuntimeError(f"ASH-CAMP: {path} fehlt")
    return m


ESRPG = "/Game/EasySurvivalRPG/Meshes/"
WALL = mesh(ESRPG + "Structures/Placeable/SM_Spike_Wall_01")
GATE = mesh(ESRPG + "Structures/Placeable/SM_Spike_Gateframe_01")
TOWER = mesh(ESRPG + "Props/Common/SM_Tower_001")
TENT = mesh(ESRPG + "Props/Common/SM_Tent_001")
FIRE = mesh(ESRPG + "Structures/Placeable/SM_Campfire_001")
FLAMES = mesh("/Game/Vendor/MedievalGameEnvironment/Effects/Flames/NS_Fire")
CHEST = mesh(ESRPG + "Structures/Placeable/SM_Chest_003")
RACK = mesh("/Game/Vendor/Weapon_Pack/Mesh/Props/Interior/SM_Weapon_Rack2")
LOG = mesh("/Game/Vendor/MAEOakForest/Meshes/Environments/Logs/SM_Oak_Log_c")
CAGE = mesh("/Game/Vendor/ModularLostRuinKit/Models/Structure/SM_Wood_Cage_2X2")
BARREL = mesh(ESRPG + "Props/Common/SM_Barrel_001")
CRATE = mesh(ESRPG + "Props/Common/SM_Crate_001")


def ground(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 60000), unreal.Vector(x, y, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True)
    loc = next((v for v in hit.to_tuple() if isinstance(v, unreal.Vector)), None) if hit else None
    return loc.z if loc else 0.0


def polar(angle_deg, r):
    a = math.radians(angle_deg)
    return CENTER[0] + math.cos(a) * r, CENTER[1] + math.sin(a) * r


placed = []


def put(obj, x, y, yaw, label, dz=0.0):
    z = ground(x, y) + dz
    a = eas.spawn_actor_from_object(obj, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    placed.append(label)
    return a


def mark(label, x, y, yaw, dz=0.0):
    z = ground(x, y) + dz
    a = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    placed.append(label)


gate = math.degrees(math.atan2(VILLAGE[1] - CENTER[1], VILLAGE[0] - CENTER[0]))   # Richtung Dorf
step = 360.0 / SEGMENTS
with unreal.ScopedEditorTransaction("Banditenlager Grundgerüst"):
    for i in range(SEGMENTS):
        ang = gate + i * step
        x, y = polar(ang, RADIUS)
        if i == 0:
            put(GATE, x, y, ang + 90.0, "Lager_Tor", dz=-20.0)
        elif i == SEGMENTS // 2:
            continue   # Schleichlücke gegenüber dem Tor
        else:
            put(WALL, x, y, ang + 90.0, f"Lager_Palisade_{i:02d}", dz=-30.0)
    # Feuerstelle und Sitze
    put(FIRE, CENTER[0], CENTER[1], 0.0, "Lager_Feuerstelle")
    put(FLAMES, CENTER[0], CENTER[1], 0.0, "Lager_Feuer", dz=15.0)
    for k, off in enumerate((30.0, 150.0, 270.0)):
        x, y = polar(gate + off, 350.0)
        put(LOG, x, y, gate + off + 90.0, f"Lager_Sitzstamm_{k + 1}")
    # Wachtürme links und rechts hinter dem Tor
    towers = []
    for k, off in enumerate((-40.0, 40.0)):
        x, y = polar(gate + off, 1350.0)
        put(TOWER, x, y, gate + off + 180.0, f"Lager_Turm_{k + 1}")
        towers.append((x, y))
    # Zelte im hinteren Halbkreis
    for k, off in enumerate((110.0, 145.0, 215.0, 250.0)):
        x, y = polar(gate + off, 1050.0)
        put(TENT, x, y, gate + off + 180.0, f"Lager_Zelt_{k + 1}")
    # Anführer-Ecke gegenüber dem Tor
    ax, ay = polar(gate + 180.0, 1150.0)
    put(CHEST, ax, ay, gate, "Lager_Anfuehrer_Truhe")
    x, y = polar(gate + 172.0, 1350.0)
    put(RACK, x, y, gate, "Lager_Anfuehrer_Waffenstaender")
    # Käfig, Fässer, Kisten
    x, y = polar(gate + 75.0, 1200.0)
    put(CAGE, x, y, gate + 75.0, "Lager_Kaefig")
    for k, (off, r) in enumerate(((-75.0, 1250.0), (-80.0, 1150.0), (-70.0, 1150.0), (285.0, 900.0))):
        x, y = polar(gate + off, r)
        put(BARREL, x, y, off * 7.0, f"Lager_Fass_{k + 1}")
    for k, (off, r) in enumerate(((-90.0, 1250.0), (-60.0, 1300.0), (290.0, 1000.0))):
        x, y = polar(gate + off, r)
        put(CRATE, x, y, off * 3.0, f"Lager_Kiste_{k + 1}")
    # Banditen-Markierungen (nur, wenn es sie noch nicht gibt)
    if existing_tp:
        print("ASH-CAMP Markierungen nicht gesetzt – es gibt schon:", existing_tp)
    else:
        x, y = polar(gate, 1350.0)
        mark("Bandit_Nah_1", x, y, gate, dz=100.0)
        x, y = polar(gate + 60.0, 420.0)
        mark("Bandit_Nah_2", x, y, gate + 240.0, dz=100.0)
        x, y = polar(gate + 200.0, 750.0)
        mark("Bandit_Nah_3", x, y, gate, dz=100.0)
        for k, (x, y) in enumerate(towers):
            mark(f"Bandit_Bogen_{k + 1}", x, y, gate, dz=1250.0)   # Plattform oben (Turm 15 m) – von Hand nachjustieren
        x, y = polar(gate + 180.0, 950.0)
        mark("Bandit_Anfuehrer", x, y, gate, dz=100.0)

print(f"ASH-CAMP gesetzt: {len(placed)} Actors im Ordner {FOLDER} (Tor Richtung {gate:.0f}°)")
if dirty_before:
    print("ASH-CAMP NICHT gespeichert – vorher schon offene Karten-Änderungen:", dirty_before)
else:
    print("ASH-CAMP gespeichert:", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False))
# Kamera schräg über das Lager
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(
    unreal.Vector(CENTER[0] - 2600.0, CENTER[1] - 2600.0, ground(*CENTER) + 2800.0), unreal.Rotator(roll=0, pitch=-38, yaw=45))
