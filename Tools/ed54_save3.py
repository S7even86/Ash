import unreal
for p in ["/Game/Ash/Core/BP_AshGameInstance", "/Game/Ash/UI/Lobby/W_LobbyMenu"]:
    print("ED54-SAVE3", p, unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False))
