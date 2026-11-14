import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
code='''(fn UnterhoseSichern ()
  (Development|PrintString (Utilities|GetObjectName (Components|SkinnedMesh|GetSkinnedAsset (Variables|Default|GetBottom))))
  (Development|PrintString (Utilities|GetObjectName (Rendering|Material|GetMaterial (Variables|Default|GetBottom) 0)))
  (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName (Components|SkinnedMesh|GetSkinnedAsset (Variables|Default|GetBottom))) "None")
    (Components|SkinnedMesh|SetSkinnedAssetAndUpdate (Variables|Default|GetBottom) "/Game/Ash/Characters/Player/Kleidung/SK_AshBruche_Knie_MH.SK_AshBruche_Knie_MH")))'''
d=bt_dsl.write_fn(bp,"UnterhoseSichern",[],code,muss=["PrintString"])
unreal.EditorAssetLibrary.save_loaded_asset(bp,False)
open(OUT,"w",encoding="utf-8").write(d)
