import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ok = unreal.EditorLoadingAndSavingUtils  # noqa
r = les.new_level("/Game/Ash/Dev/SpeicherProbe/L_SpeicherProbe")
print("PROBE new_level", r)
gm = unreal.load_asset("/Game/Ash/Dev/SpeicherProbe/BP_SpeicherProbeGM")
cdo = unreal.get_default_object(gm.generated_class())
cdo.set_editor_property("player_controller_class", unreal.load_class(None, "/Game/Ash/Dev/SpeicherProbe/BP_SpeicherProbeController.BP_SpeicherProbeController_C"))
print("PROBE gm pc", cdo.get_editor_property("player_controller_class"))
