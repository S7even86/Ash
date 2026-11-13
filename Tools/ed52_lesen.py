# ED52: liest Graphen (DSL) eines Blueprints aus Menus und schreibt sie nach H:/ASH/Saved/qa/hm/ed52_lesen_<bp>.txt. Aufruf: ed52_lesen.py <BP-Pfad ab /Game> [Graph ...]  (ohne Graph: Liste)
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
a = sys.argv[1:]
bp = unreal.load_asset(a[0])
gs = bt_dsl.graphs(bp)
out = []
if len(a) == 1:
    out.append("GRAPHEN " + ", ".join(gs.keys()))
    out.append("VARS " + str(list(BT.list_variables(bp))))
for n in a[1:]:
    out.append(f";;;; {n}\n" + str(BT.read_graph_dsl(gs[n])))
t = "\n".join(out)
open(f"H:/ASH/Saved/qa/hm/ed52_lesen_{a[0].rsplit('/',1)[1]}.txt", "w", encoding="utf-8").write(t)
print("ED52-LESEN", len(t))
