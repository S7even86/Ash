# ed36: Graphen eines BP als DSL nach H:/ASH/Saved/qa/hm/ed36_<name>.txt. Aufruf: hm_ue.sh "ed36_dump.py <pfad> <name>"
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset(sys.argv[1])
out = []
for n, g in bt_dsl.graphs(b).items():
    out.append(";;;; GRAPH " + n)
    out.append(str(BT.read_graph_dsl(g)))
open(f"H:/ASH/Saved/qa/hm/ed36_{sys.argv[2]}.txt", "w", encoding="utf-8").write("\n".join(out))
print("ED36 dump", sys.argv[2], len(out))
