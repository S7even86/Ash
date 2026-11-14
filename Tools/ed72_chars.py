import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshCharacters")
g=bt_dsl.graphs(bp)["HmDetail"]
d=str(BT.read_graph_dsl(g))
open(OUT,"w",encoding="utf-8").write(repr(sorted(set(c for c in d if ord(c)>127)))+"\n"+str(len(BT.find_nodes(g,"")))+"\n")
