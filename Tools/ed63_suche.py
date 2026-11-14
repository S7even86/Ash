import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp=unreal.load_asset(ARGS[0]); o=""
for n,g in bt_dsl.graphs(bp).items():
    ks=BT.find_nodes(g,"")
    if len(ks)>int(ARGS[2]): o+="uebersprungen %s %d\n"%(n,len(ks)); continue
    for k in ks:
        s=str(BT.get_node_infos([k])[0])
        if ARGS[1] in s: o+="%s: %s\n"%(n,k.get_name())
open(OUT,"w",encoding="utf-8").write(o); print("ok",len(o))
