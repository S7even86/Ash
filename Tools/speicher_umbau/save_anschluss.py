import unreal
for p in ["/Game/Ash/Core/BP_LobbyController","/Game/Ash/Core/Components/AC_AshCharakterClient","/Game/Ash/Characters/Player/Figur/AC_AshFigur","/Game/Ash/Core/Save/SAV_ServerData","/Game/Ash/Core/Save/SAV_AshCharacter","/Game/Ash/Core/Libraries/BFL_AshReise","/Game/Ash/Core/Components/BPC_AshCharakterServer"]:
    print("PROBE save", p, unreal.EditorAssetLibrary.save_loaded_asset(unreal.load_asset(p), False))
