import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
g = bt_dsl.graphs(bp)["Apply Armor"]
vor = len(BT.find_nodes(g, ""))
alle = BT.find_nodes(g, "")
loop = [k for k in alle if k.get_name()=="K2Node_MacroInstance_2"][0]
li = BT.get_node_infos([loop])[0]
comp = next(p for p in li.output_pins if str(p.name)=="Completed")
assert len(list(comp.connected_pins))==0
neu = BT.get_node_infos([BT.create_node(g, "CallFunction|UnterhoseSichern", unreal.IntPoint(2600, 200))])[0]
exe = next(p for p in neu.input_pins if str(p.name) in ("execute","exec"))
BT.connect_pins(comp.pin_id, exe.pin_id)
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f,_ = bt_dsl.compile_errors(bp.get_name(), n0)
print("VOR", vor, "NACH", len(BT.find_nodes(g, "")), "FEHLER", f)
d=str(BT.read_graph_dsl(g)); print("Unterhose im DSL:", "UnterhoseSichern" in d)
if not f: print("save", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
