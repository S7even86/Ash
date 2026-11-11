import unreal
bp = unreal.load_asset("/Game/Ash/Dev/SpeicherProbe/BP_SpeicherProbeController")
print("PROBE saved", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
