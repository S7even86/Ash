import unreal
gmc = unreal.load_class(None, "/Game/Ash/Dev/SpeicherProbe/BP_SpeicherProbeGM.BP_SpeicherProbeGM_C")
cdo = unreal.get_default_object(gmc)
print("PROBE gm pc class", cdo.get_editor_property("player_controller_class"))
print("PROBE gm pawn class", cdo.get_editor_property("default_pawn_class"))
