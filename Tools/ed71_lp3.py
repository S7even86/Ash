import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
code='''(fn UnterhoseSichern ()
  (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName (Components|SkinnedMesh|GetSkinnedAsset (Variables|Default|GetBottom))) "None")
    (Components|SkinnedMesh|SetSkinnedAssetAndUpdate (Variables|Default|GetBottom) "/Game/Ash/Characters/Player/Kleidung/SK_AshBruche_Knie_MH.SK_AshBruche_Knie_MH")))'''
d=bt_dsl.write_fn(bp,"UnterhoseSichern",[],code,muss=["SK_AshBruche_Knie_MH"])
print(unreal.EditorAssetLibrary.save_loaded_asset(bp,False)); open(OUT,"w").write(d)
