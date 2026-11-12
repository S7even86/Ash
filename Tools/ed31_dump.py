import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Core/Components/BPC_PlayerInventoryComponent")
for n, g in bt_dsl.graphs(b).items():
    t = str(BT.read_graph_dsl(g))
    if "Rucksack" in t:
        print("ED31 GRAPH", n)
        for l in t.split(chr(10)):
            if "Rucksack" in l: print("ED31", l[:300])
