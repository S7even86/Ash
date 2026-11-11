import unreal
bp = unreal.load_asset("/Game/Ash/Dev/SpeicherProbe/BP_SpeicherProbe")
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bp])
print("PROBE opened")
