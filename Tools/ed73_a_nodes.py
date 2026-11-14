import unreal, sys
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset(ARGS[0])
g = bt_dsl.graphs(bp)[ARGS[1]]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
o=""
for k,i in zip(alle,infos):
    ins=[]
    for p in i.input_pins:
        c=[str(x) for x in p.connected_pins]
        ins.append("%s%s"%(str(p.name), ("<"+",".join(x.split(":")[-1][:30] for x in c)+">") if c else ("="+str(p.default_value)[:20] if getattr(p,'default_value',None) not in (None,"") else "")))
    outs=[str(p.name)+(">"+str(len(p.connected_pins)) if len(p.connected_pins) else "") for p in i.output_pins]
    o+="%s | %s | %s | %s\n"%(k.get_name(), str(i.type_id)[:70], " ".join(ins), " ".join(outs))
open(OUT,"w",encoding="utf-8").write(o)
