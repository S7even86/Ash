# Testpuppen für Paket 7a (Kampf) auf der Testkarte L_AshTests: zwei ESRPG-Nahkämpfer (BP_Character_Human_Melee) ohne KI
# (auto_possess_ai = DISABLED → stehen still, greifen nicht an) und ein Testpunkt für den Spieler. Freie Fläche am Südrand
# des Testbodens (y −13 m), Spieler schaut am Testpunkt nach +X:
#   Kampf_Testpunkt  (600, −1300)   Kampf_Puppe_A  2 m davor (800, −1300)   Kampf_Puppe_B  ca. 16° seitlich (1300, −1500)
# Ordner „Kampftest“, Tag AshKampfPuppe. Höhe per Linien-Abfrage auf den Boden. Mehrfach ausführbar (vorhandene bleiben).
# Aufruf: Tools/ue_remote.py G:/Game/Tools/place_combat_dummies.py --timeout 120   (Editor offen, kein Play)
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
FOLDER = "Kampftest"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-DUMMY: Play läuft – erst beenden")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"ASH-DUMMY: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)
w = ues.get_editor_world()
MELEE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Characters/Presets/BP_Character_Human_Melee").generated_class()
# Paket 7b: Test-Bandit (ohne KI wie die Puppen; Prüfungen geben ihm bei Bedarf den Controller), Tag AshKampfBandit
def role(r):
    bp = unreal.load_asset(f"/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_{r}")
    return bp.generated_class() if bp else None


BANDIT, ARCHER, LEADER = role("Melee"), role("Archer"), role("Leader")


def ground(x, y):
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 2000.0), unreal.Vector(x, y, -2000.0),
                                                unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z if hit else 0.0   # ImpactPoint


existing = {a.get_actor_label(): a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == FOLDER}
# Test-Banditen in falscher Klasse (vor Task 4b: Grundfigur) ersetzen
for label, cls in (("Kampf_Bandit_A", BANDIT), ("Kampf_Bandit_B", BANDIT)):
    if cls and label in existing and existing[label].get_class() != cls:
        eas.destroy_actor(existing.pop(label))
        print("ASH-DUMMY ersetzt (Klasse)", label)
PLAN = [("Kampf_Testpunkt", unreal.TargetPoint, 600.0, -1300.0, 0.0),
        ("Kampf_Puppe_A", MELEE, 800.0, -1300.0, 180.0),
        ("Kampf_Puppe_B", MELEE, 1300.0, -1500.0, 180.0)] + ([("Kampf_Bandit_A", BANDIT, 600.0, -900.0, -90.0), ("Kampf_Bandit_B", BANDIT, 900.0, -900.0, -90.0), ("Kampf_Bandit_C", BANDIT, 1800.0, -900.0, -90.0),
           ("Kampf_Bandit_Bogen", ARCHER, 1200.0, -900.0, -90.0), ("Kampf_Bandit_Chef", LEADER, 1500.0, -900.0, -90.0)] if BANDIT else [])
for label, cls, x, y, yaw in PLAN:
    if label in existing:
        print("ASH-DUMMY vorhanden", label)
        continue
    z = ground(x, y) + (100.0 if cls in (MELEE, BANDIT, ARCHER, LEADER) else 0.0)   # Kapsel-Mitte über dem Boden
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    if cls in (MELEE, BANDIT, ARCHER, LEADER):
        a.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.DISABLED)
        a.set_editor_property("tags", ["AshKampfPuppe" if cls is MELEE else "AshKampfBandit"])
    print("ASH-DUMMY gesetzt", label, round(x), round(y), round(z))
dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
print(f"ASH-DUMMY gespeichert ({len(dirty)} Pakete):", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False))
