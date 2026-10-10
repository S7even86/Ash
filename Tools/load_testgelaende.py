# Lädt L_AshTests im Editor, wenn keine Karte ungespeichert ist (speichert nie). Für Tools/pruefrunde.sh.
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-LOAD Play läuft")
dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if dirty:
    print("ASH-LOAD ungespeichert:", dirty, "– nicht geladen")
elif unreal.EditorLevelLibrary.get_editor_world().get_name() != "L_AshTests":
    print("ASH-LOAD ungespeichert: [] geladen:", les.load_level("/Game/Ash/Dev/Maps/L_AshTests"))
else:
    print("ASH-LOAD ungespeichert: [] schon offen")
