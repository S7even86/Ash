import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset("/Game/Ash/Core/Components/BPC_AshEinstellungen")
g=bt_dsl.graphs(bp)[ARGS[0]]
al=BT.find_nodes(g,""); inf=BT.get_node_infos(al)
idn={}
for k,i in zip(al,inf): idn[str(i.node_id) if hasattr(i,"node_id") else str(k)]=i
o=""
for k,i in zip(al,inf):
    t=str(getattr(i,"type_id",""))
    if any(s in t for s in ("Branch","IfThenElse","ExecuteConsole","SetUiLetzte","Set")) or "Variable" in t:
        o+="%s | %s\n"%(k,t[:90])
        for p in i.output_pins:
            if True:
                o+="   out %s -> %s\n"%(p.name,[str(c) for c in p.connected_pins])
open(OUT,"w",encoding="utf-8").write(o)
