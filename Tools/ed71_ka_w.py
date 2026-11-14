import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
code=open("G:/Game/Tools/_ed61_kleid_code.txt",encoding="utf-8").read()
if ARGS[0]=="dbg":
    code=code.replace("  (bind _i1","  (Development|PrintString (Utilities|String|ToString(Name) Legs))\n  (bind _i1",1)
d=bt_dsl.write_fn(bp,"KleidungAnlegen",[],code,muss=("SetSkinnedAssetAndUpdate","GetKleidPfade"))
open(OUT,"w",encoding="utf-8").write(d[:200])
unreal.EditorAssetLibrary.save_loaded_asset(bp,False)
