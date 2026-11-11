import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
import sys; sys.path.insert(0, "G:/Game/Tools/speicher_umbau"); import karten_sperre; karten_sperre.lade(les, "/Game/Ash/Dev/SpeicherProbe/L_SpeicherProbe")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
gmc = unreal.load_class(None, "/Game/Ash/Dev/SpeicherProbe/BP_SpeicherProbeGM.BP_SpeicherProbeGM_C")
world.get_world_settings().set_editor_property("default_game_mode", gmc)
print("PROBE world gm", world.get_world_settings().get_editor_property("default_game_mode").get_name())
print("PROBE level saved", les.save_current_level())
