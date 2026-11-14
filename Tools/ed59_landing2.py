"""ed59: WBP_AshLanding: Puls-Deckkraft von 0,10-1,00 auf 0,55-1,00 (0,775 + 0,225*sin). Speichert nur dieses Widget."""
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLanding")
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, "")
inf = BT.get_node_infos(alle)
by = {k.get_name(): i for k, i in zip(alle, inf)}
def pin(n):
    p = [p for p in by[n].input_pins if str(p.name) == "Value"][0]
    return p
for n, soll in (("K2Node_CallFunction_4", "0.225"), ("K2Node_CallFunction_5", "0.775")):
    p = pin(n)
    print("VORHER", n, BT.get_pin_value(p.pin_id))
    BT.set_pin_value(p.pin_id, soll)
    print("NACHHER", n, BT.get_pin_value(p.pin_id))
BT.compile_blueprint(bp)
print("DSL", str(BT.read_graph_dsl(g))[:900])
print("gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
