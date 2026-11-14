import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import glob
for p in glob.glob("H:/ASH/Content/Ash/UI/**/WBP_AshLanding.uasset", recursive=True): print("PFAD", p)
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLanding")
g = bt_dsl.graphs(bp)
print("GR", list(g))
for n, gr in g.items():
    d = str(BT.read_graph_dsl(gr))
    if len(d) > 20: print("-----", n); print(d[:2500])
