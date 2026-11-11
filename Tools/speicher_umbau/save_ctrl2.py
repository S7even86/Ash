import unreal
bp = unreal.load_asset("/Game/Ash/Dev/SpeicherProbe/BP_SpeicherProbeController")
print("PROBE saved", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
s = unreal.get_default_object(unreal.LevelEditorPlaySettings)
print("PROBE clients before", s.get_editor_property("play_number_of_clients"), s.get_editor_property("play_net_mode"))
s.set_editor_property("play_number_of_clients", 2)
s.set_editor_property("play_net_mode", unreal.PlayNetMode.PIE_LISTEN_SERVER if hasattr(unreal.PlayNetMode,'PIE_LISTEN_SERVER') else s.get_editor_property("play_net_mode"))
print("PROBE clients after", s.get_editor_property("play_number_of_clients"), s.get_editor_property("play_net_mode"))
