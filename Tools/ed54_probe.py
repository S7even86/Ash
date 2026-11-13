import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshCoop"); g = bt_dsl.graphs(bp)["EventGraph"]
ns = BT.find_nodes(g, ""); out = []
for n, i in zip(ns, BT.get_node_infos(ns)):
    t = str(i.type_id)
    if any(k in t for k in ("ForEach", "Loop", "CreateWidget", "Setzen", "AddChild", "FindSessionsAdvanced", "Suchen", "IfThenElse", "Branch", "GetSessionPropertyString", "GetExtraSettings")):
        out.append(f"{n.get_name()} {t} pos={getattr(i,'position',None)}")
        for p in list(i.input_pins) + list(i.output_pins):
            out.append(f"    {p.name} id={p.pin_id} -> {[str(c) for c in p.connected_pins]}")
open("H:/ASH/Saved/qa/hm/ed54_probe.txt", "w", encoding="utf-8").write("\n".join(out)); print("ED54-PROBE")
