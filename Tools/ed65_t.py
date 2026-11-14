import sys, unreal, inspect
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/BFL_AshMenuDaten")
g = bt_dsl.graphs(bp)["Links"]
o = ""
try:
    BT.remove_function_param(g, "Text", False)
    o += "\nentfernt"
except Exception as e: o += "\nERR %s" % e
BT.compile_blueprint(bp)
o += "\n" + str(BT.read_graph_dsl(g))
open(OUT,"w",encoding="utf-8").write(o)
