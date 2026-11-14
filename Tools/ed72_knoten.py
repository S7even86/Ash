import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset(ARGS[0]); g=bt_dsl.graphs(bp)[ARGS[1]]
al=BT.find_nodes(g,""); inf=BT.get_node_infos(al)
o=""
for k,i in zip(al,inf):
    t=str(getattr(i,"type_id",""))
    if any(s in t for s in ARGS[2:]):
        o+="%s | %s\n"%(k.get_name(),t)
        for p in i.input_pins:
            cp=[str(c.node).split(".")[-1] if hasattr(c,"node") else str(c) for c in p.connected_pins]
            o+="   in %s default=%s conn=%s\n"%(p.name,getattr(p,"default_value",None),cp)
        for p in i.output_pins:
            if str(p.name)=="then": o+="   then->%s\n"%[str(c.node).split(".")[-1] for c in p.connected_pins]
open(OUT,"w",encoding="utf-8").write(o)
