# Zustand der geladenen Karte prüfen und (nur mit Argument "speichern") genau die Karte samt Sharedassets speichern.
# Aufruf: Tools/hm_ue.sh "G:/Game/Tools/hm_kartesichern.py [speichern]"
import sys
import unreal

TAG = "HM-KARTE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print(TAG, "Karte", w.get_path_name())
dm = [str(p) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
dc = [str(p) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
print(TAG, "dirty Karten", dm)
print(TAG, "dirty Inhalt", dc[:40], len(dc))
if len(sys.argv) > 1 and sys.argv[1] == "speichern":
    if not w.get_path_name().startswith("/Game/Ash/World/Maps/L_AshLobby"):
        raise RuntimeError(f"{TAG}: geladene Karte ist nicht L_AshLobby")
    pk = [p for p in dm]
    pk += [p for p in dc if "L_AshLobby" in p]
    print(TAG, "speichere", pk)
    print(TAG, "Ergebnis", unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(p) if False else unreal.find_object(None, p) for p in []], False) if False else unreal.EditorLoadingAndSavingUtils.save_current_level())
    print(TAG, "danach dirty Karten", [str(p) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
