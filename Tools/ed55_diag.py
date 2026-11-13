# Diagnose: konvertierte Knoten je Graph mit Lage und Verbindungen (nach dem Umstellen).
import sys, unreal, re
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
out = []
for P in sys.argv[2:]:
    b = unreal.load_asset(P)
    for gn, g in bt_dsl.graphs(b).items():
        ns = BT.find_nodes(g, ""); infs = BT.get_node_infos(ns)
        for n, i in zip(ns, infs):
            t = str(i.type_id)
            if t.endswith(("|SicherSpeichern", "|SicherLaden", "|SicherLoeschen")):
                ip = {str(p.name): p for p in i.input_pins}; op = {str(p.name): p for p in i.output_pins}
                pos = getattr(i, "position", None)
                def cn(p): return len(list(p.connected_pins))
                out.append(f"{P.split('/')[-1]}|{gn}|{n.get_name()}|{t.split('|')[-1]}|pos=({pos.x},{pos.y})|exec_in={cn(ip['execute'])}|then={cn(op['then'])}|" + "|".join(f"{k}={cn(v)}" for k, v in ip.items() if k not in ("execute", "WorldContextObject")) + "|" + "|".join(f"{k}={cn(v)}" for k, v in op.items() if k != "then"))
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(out)); print("ED55-DIAG", len(out))
