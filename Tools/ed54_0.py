# ED54 Punkt 0: Karte pruefen, L_AshTests speichern und oeffnen.
import unreal
TAG = "ED54-0"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
w = unreal.EditorLevelLibrary.get_editor_world()
print(TAG, "Karte jetzt:", w.get_path_name())
d = [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
print(TAG, "dirty Karten:", d)
print(TAG, "dirty Inhalt:", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
