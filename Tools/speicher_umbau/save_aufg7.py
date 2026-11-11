import unreal
for p in ["/Game/Ash/Core/Components/AC_AshCharakterClient","/Game/Ash/Characters/Player/Figur/AC_AshFigur","/Game/Ash/Core/Components/BPC_LobbyComponent"]:
    a = unreal.load_asset(p)
    print("PROBE save", p, unreal.EditorAssetLibrary.save_loaded_asset(a, False))
