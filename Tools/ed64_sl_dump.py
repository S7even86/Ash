import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Save/BFL_AshSicher"); g = bt_dsl.graphs(bp)[ARGS[0]]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle); o = ""
for k, i in zip(alle, infos):
    ex = [(str(p.name), [c.node.get_name() for c in p.connected_pins]) for p in list(i.input_pins) + list(i.output_pins) if str(p.name) in ("execute", "then", "else", "ReturnValue", "Condition") ]
    o += "%s %s %s\n" % (k.get_name(), str(i.type_id)[-34:], ex)
open(OUT, "w", encoding="utf-8").write(o); print(o)
