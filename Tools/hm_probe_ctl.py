import unreal
c = unreal.load_class(None, "/Game/Ash/Core/BP_LobbyController.BP_LobbyController_C")
o = unreal.get_default_object(c)
print("HM-PROBE", [x.get_name() for x in o.get_components_by_class(unreal.ActorComponent)])
gm = unreal.EditorAssetLibrary.load_asset("/Game/Ash/Core/BP_LobbyGameMode") if unreal.EditorAssetLibrary.does_asset_exist("/Game/Ash/Core/BP_LobbyGameMode") else None
print("HM-PROBE gm", gm)
