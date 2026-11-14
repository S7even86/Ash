import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
o=""
for p in ARGS:
    bp=unreal.load_asset(p); gs=bt_dsl.graphs(bp)
    o += p+"\n"
    for n,g in gs.items():
        o += "  %s %d\n"%(n,len(BT.find_nodes(g,"")))
open(OUT,"w",encoding="utf-8").write(o); print("ok")
