import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
code='''(fn UnterhoseSichern ()
  (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName (Components|SkinnedMesh|GetSkinnedAsset (Variables|Default|GetBottom))) "None")
    (Components|SkinnedMesh|SetSkinnedAssetAndUpdate (Variables|Default|GetBottom) "/Game/Ash/Characters/Player/Kleidung/SK_AshBruche_Knie_MH.SK_AshBruche_Knie_MH")
    (Rendering|Material|SetMaterial (Variables|Default|GetBottom) 0 "/Game/Ash/Characters/Player/Kleidung/MI_AshBruche_Leinen.MI_AshBruche_Leinen")))'''
d=bt_dsl.write_fn(bp,"UnterhoseSichern",[],code,muss=["MI_AshBruche_Leinen"])
open(OUT,"w",encoding="utf-8").write(d)
