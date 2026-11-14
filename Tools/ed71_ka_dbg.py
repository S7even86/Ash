import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
g = bt_dsl.graphs(bp)["KleidungAnlegen"]
orig = str(BT.read_graph_dsl(g))
open("H:/ASH/Saved/qa/ui71/ka_orig.txt","w",encoding="utf-8").write(orig)
marker="  (if (>= _returnvalue_1 0)"
assert marker in orig
dbg='  (Development|PrintString _returnvalue_2)\n  (Development|PrintString _returnvalue)\n'
code=orig.replace(marker, dbg+marker,1)
d=bt_dsl.write_fn(bp,"KleidungAnlegen",[],code,muss=["PrintString"])
unreal.EditorAssetLibrary.save_loaded_asset(bp,False)
open(OUT,"w").write(d[:300])
