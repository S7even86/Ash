import unreal
P = "/Game/Ash/World/Maps/L_AshLobby_sharedassets/RemoveProcedural_LayerInfo"
print("HM-KARTE shared vorhanden", unreal.EditorAssetLibrary.does_asset_exist(P))
print("HM-KARTE shared gespeichert", unreal.EditorAssetLibrary.save_asset(P, False))
print("HM-KARTE dirty Inhalt", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()), "Karten", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
