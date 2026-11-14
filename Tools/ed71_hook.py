import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
o=""
for k,i in zip(alle,infos):
    if any(x in str(i.type_id) for x in ("Delay","LoadCustomization","EventBeginPlay","IsValid","BindEvent")) or "Delay" in k.get_name():
        o+="%s %s in=%s out=%s\n"%(k.get_name(),i.type_id,[(str(p.name),len(p.connected_pins)) for p in i.input_pins if str(p.name) in("execute","exec")],[(str(p.name),len(p.connected_pins)) for p in i.output_pins if str(p.name) in("then","Completed")])
open(OUT,"w").write(o)
