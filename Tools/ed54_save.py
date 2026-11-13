import unreal
for p in ["/Game/Ash/UI/Menus/WBP_AshCoop", "/Game/Ash/UI/Menus/WBP_AshNewWorld"]:
    print("ED54-SAVE", p, unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False))
