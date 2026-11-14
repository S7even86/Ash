import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset(ARGS[0]); g = bt_dsl.graphs(bp)[ARGS[1]]
open(OUT, "w", encoding="utf-8").write(str(BT.read_graph_dsl(g)))
