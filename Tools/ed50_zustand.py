# ED50: Editorzustand lesen (Karte, ungespeicherte Pakete, Play). Nur lesen.
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("ED50 play", les.is_in_play_in_editor())
print("ED50 karte", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
print("ED50 dirty maps", [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print("ED50 dirty content", [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
