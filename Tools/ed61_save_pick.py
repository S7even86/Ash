import unreal
bp = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
print("save", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
