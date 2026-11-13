import sys, unreal, time
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
gs = bt_dsl.graphs(b)
print("ED41-LESEN", len(gs), list(gs))
out = open("H:/ASH/Saved/qa/hm/ed41_tpc_alle.txt", "w", encoding="utf-8")
for n, g in gs.items():
    t = time.time()
    try:
        d = str(BT.read_graph_dsl(g))
    except Exception as e:
        d = "FEHLER " + str(e)[:100]
    out.write(f"\n##### {n} ({time.time()-t:.1f}s)\n{d}\n")
    out.flush()
print("ED41-LESEN fertig")
