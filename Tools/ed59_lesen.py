"""ed59: Funktionen/Ereignisgraphen von Blueprints als DSL lesen (nur lesen)."""
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
for pfad, namen in ARGS:
    bp = unreal.load_asset(pfad)
    g = bt_dsl.graphs(bp)
    print("##", pfad, list(g.keys()))
    for n in namen:
        if n in g:
            print("--", n); print(str(BT.read_graph_dsl(g[n]))[:3500])
