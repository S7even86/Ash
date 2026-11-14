import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
b2 = unreal.load_asset("/Game/Ash/Core/Components/BPC_ServerSaveSystem")
g = bt_dsl.graphs(b2)["Load Save"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
by = {k.get_name(): i for k, i in zip(alle, infos)}
b1, sd = by["K2Node_IfThenElse_0"], by["K2Node_CallFunction_13"]
th = next(p for p in b1.output_pins if str(p.name) == "then"); ex = next(p for p in sd.input_pins if str(p.name) == "execute")
BT.connect_pins(th.pin_id, ex.pin_id)
_, n0 = bt_dsl.compile_errors(b2.get_name()); BT.compile_blueprint(b2); f, _ = bt_dsl.compile_errors(b2.get_name(), n0); print("KOMPILIERFEHLER", f)
print(BT.read_graph_dsl(g))
open(OUT, "w").write("ok")
