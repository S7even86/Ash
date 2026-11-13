import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
for p in sys.argv[1:]:
    n = p.split("/")[-1]; bp = unreal.load_asset(p); out = ""
    for k, g in bt_dsl.graphs(bp).items():
        try: out += "\n#### " + k + "\n" + str(BT.read_graph_dsl(g)) + "\n"
        except Exception as e: out += "ERR %s %s\n" % (k, e)
    open("H:/ASH/Saved/qa/hm/ed55_n_%s.txt" % n, "w", encoding="utf-8").write(out)
print("ED55-L4")
