import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/BFL_AshMenuDaten")
g = bt_dsl.graphs(bp)[ARGS[0]]
o=""
alle = BT.find_nodes(g,"")
for k,i in zip(alle, BT.get_node_infos(alle)):
    o += "%s %s\n" % (k.get_name(), str(getattr(i,"type_id",""))[:60])
    for p in list(i.input_pins):
        o += "   in %s = %s <- %s\n" % (p.name, getattr(p,"default_value",""), [str(c)[:50] for c in p.connected_pins][:2])
open(OUT,"w",encoding="utf-8").write(o)
