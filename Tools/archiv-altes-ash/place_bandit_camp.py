"""Banditenlager-Verwalter ins neue Tal (Paket 7b Task 7, Tools/add_bandit_camp.mjs): Standardwerte am Blueprint, ein
BP_AshBanditCamp in der Lagermitte (Ordner Ash/Banditenlager/Verwalter), Plätze aus den TargetPoints Bandit_Nah_1..3,
Bandit_Bogen_1..2, Bandit_Anfuehrer (populate_new_valley.py banditenlager). Feste negative SaveID (gehört zur Karte),
nicht räumlich geladen (Server braucht ihn ab Spielstart). Mehrfach ausführbar.
Aufruf: ue_remote.py "G:/Game/Tools/place_bandit_camp.py" --project Ash   (L_AshValley offen, kein Play)"""
import math
import unreal

TAG = "ASH-CAMP"
import sys
MAP = sys.argv[1] if len(sys.argv) > 1 else "/Game/Ash/Dev/Maps/L_AshValley_Alt"   # neues Tal: /Game/Ash/World/Maps/L_AshValley (05.10.)
LABEL = "Ash_Banditenlager_Verwalter"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen")
bp = unreal.load_asset("/Game/Ash/Systems/Combat/BP_AshBanditCamp")
cdo = unreal.get_default_object(bp.generated_class())
# Nähe-Aktivierung (05.10., S7even: KI nur in Spielernähe): besetzen unter 150 m, schlafen über 250 m, Prüfung alle 3 s
for k, v in {"RespawnDays": 5, "CampRadius": 12000.0, "SpawnDelay": 4.0, "CheckInterval": 3.0, "EmptySinceDay": -1,
             "ActivateRadius": 15000.0, "DeactivateRadius": 25000.0, "DormantAlive": -1, "Active": False}.items():
    cdo.set_editor_property(k, v)
unreal.EditorAssetLibrary.save_loaded_asset(bp, False)

points = {a.get_actor_label(): a for a in eas.get_all_level_actors() if isinstance(a, unreal.TargetPoint) and a.get_actor_label().startswith("Bandit_")}
# alle Plätze nach Namensanfang (05.10.: Banditendorf hat Bandit_Nah_4..7, Bandit_Bogen_3..4 dazu)
spots = {"MeleeSpots": sorted(n for n in points if n.startswith("Bandit_Nah_")), "ArcherSpots": sorted(n for n in points if n.startswith("Bandit_Bogen_")),
         "LeaderSpots": sorted(n for n in points if n.startswith("Bandit_Anfuehrer"))}
if not all(spots.values()):
    raise RuntimeError(f"{TAG}: TargetPoints fehlen {spots}")
missing = [n for ns in spots.values() for n in ns if n not in points]
if missing:
    raise RuntimeError(f"{TAG}: TargetPoints fehlen {missing}")
old_pk = []
for a in eas.get_all_level_actors():
    if a.get_actor_label() == LABEL:
        old_pk.append(a.get_package())                 # Löschung mitspeichern, sonst bleibt der alte Verwalter auf der Platte
        eas.destroy_actor(a)
locs = [points[n].get_actor_location() for ns in spots.values() for n in ns]
center = unreal.Vector(sum(l.x for l in locs) / len(locs), sum(l.y for l in locs) / len(locs), sum(l.z for l in locs) / len(locs))
camp = eas.spawn_actor_from_class(bp.generated_class(), center)
camp.set_actor_label(LABEL)
camp.set_folder_path("Ash/Banditenlager/Verwalter")
camp.set_editor_property("is_spatially_loaded", False)
for var, names in spots.items():
    ts = []
    for n in names:
        p = points[n]
        ts.append(unreal.Transform(p.get_actor_location() + unreal.Vector(0, 0, 100), p.get_actor_rotation(), unreal.Vector(1, 1, 1)))
    camp.set_editor_property(var, ts)
camp.set_editor_property("SaveID", -910001)
# Umkreis: alle Plätze plus 15 m (Banditendorf reicht ~110 m vom Lagerkern)
reach = max(math.hypot(t.x - center.x, t.y - center.y) for t in locs) + 1500.0
camp.set_editor_property("CampRadius", max(12000.0, reach))
# nur den eigenen Verwalter speichern (offene Änderungen von S7even bleiben unangetastet)
print(f"{TAG} Verwalter bei {center}, Plätze {[len(v) for v in spots.values()]}, Umkreis {camp.get_editor_property('CampRadius') / 100:.0f} m, "
      f"aktiv unter {camp.get_editor_property('ActivateRadius') / 100:.0f} m, schläft über {camp.get_editor_property('DeactivateRadius') / 100:.0f} m, gespeichert "
      f"{unreal.EditorLoadingAndSavingUtils.save_packages([camp.get_package()] + old_pk, False)}")
