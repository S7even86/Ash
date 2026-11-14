import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/BFL_AshMenuDaten")
g = bt_dsl.graphs(bp)["NameVonId"]
o=""
for k in BT.find_nodes(g,""):
    if k.get_name()=="K2Node_CallFunction_25":
        o += str(k.export_text() if hasattr(k,"export_text") else k)[:3000]
        try: o += "\n"+str(k.get_editor_property("function_reference"))
        except Exception as e: o += str(e)
open(OUT,"w",encoding="utf-8").write(o)
