import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = bt_dsl.graphs(b)["FigurZufall"]
V = ["""(fn FigurZufall ()
  (bind _a 1)
  (return (Utilities|Array|MakeArray _a)))""",
"""(fn FigurZufall ()
  (bind _a 1)
  (bind _b 2)
  (return (Utilities|Array|MakeArray _a _b)))""",
"""(fn FigurZufall ()
  (bind _a 1)
  (return (Utilities|Array|MakeArray _a (+ _a 1))))"""]
for i, c in enumerate(V):
    for k in BT.find_nodes(g, ""):
        if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name():
            BT.delete_node(k)
    BT.write_graph_dsl(g, c)
    print("ED39-T", i, str(BT.read_graph_dsl(g)))
