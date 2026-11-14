import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_AshCharakterServer"); g = bt_dsl.graphs(bp)["SicherungAnlegen"]
ns = BT.find_nodes(g, ""); infs = BT.get_node_infos(ns)
for n, i in zip(ns, infs):
    t = str(i.type_id)
    if "Branch" in t or "Not" in t or "DateiAn" in t or "IfThenElse" in t or "Switch" in t:
        print("N", n.get_name(), t, [(str(p.name), [str(c)[-50:] for c in p.connected_pins], str(getattr(p,'value',''))) for p in i.input_pins])
print("count", len(ns))
