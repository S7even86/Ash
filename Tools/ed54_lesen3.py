import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
fn = sys.argv[1]; out = []
for p in sys.argv[2:]:
    bp = unreal.load_asset(p)
    for k, g in bt_dsl.graphs(bp).items():
        d = str(BT.read_graph_dsl(g))
        if fn in d:
            for z in d.splitlines():
                if fn in z:
                    out.append(f"{p.rsplit('/',1)[1]}.{k}: {z.strip()[:260]}")
open("H:/ASH/Saved/qa/hm/ed54_lesen3.txt", "w", encoding="utf-8").write("\n".join(out)); print("ED54-L3", len(out))
