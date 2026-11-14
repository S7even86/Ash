# ed61 Aufgabe 2 (Teil 2): KleidungAnlegen vor UnterhoseSichern am Ende von ApplyArmor einhaengen, Armor vom Funktionseingang.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
g = bt_dsl.graphs(bp)["Apply Armor"]
vor = len(BT.find_nodes(g, ""))
alle = BT.find_nodes(g, "")
infos = BT.get_node_infos(alle)
loop = next(k for k in alle if k.get_name() == "K2Node_MacroInstance_2")
entry = next(k for k in alle if "FunctionEntry" in k.get_name())
li = BT.get_node_infos([loop])[0]
ei = BT.get_node_infos([entry])[0]
comp = next(p for p in li.output_pins if str(p.name) == "Completed")
ziele = list(comp.connected_pins)
assert len(ziele) == 1, len(ziele)
neu = BT.get_node_infos([BT.create_node(g, "CallFunction|KleidungAnlegen", unreal.IntPoint(2400, 200))])[0]
exe = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec"))
then = next(p for p in neu.output_pins if str(p.name) == "then")
BT.break_pins(comp.pin_id, ziele[0])
BT.connect_pins(comp.pin_id, exe.pin_id)
BT.connect_pins(then.pin_id, ziele[0])
arm_in = next(p for p in neu.input_pins if str(p.name) == "Armor")
arm_src = next(p for p in ei.output_pins if str(p.name) == "Armor")
BT.connect_pins(arm_src.pin_id, arm_in.pin_id)
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f, _ = bt_dsl.compile_errors(bp.get_name(), n0)
print("VOR", vor, "NACH", len(BT.find_nodes(g, "")), "FEHLER", f)
d = str(BT.read_graph_dsl(g))
print("im DSL:", "KleidungAnlegen" in d, "UnterhoseSichern" in d)
i = d.find("KleidungAnlegen")
print(d[max(0, i - 100):i + 200])
if not f:
    print("save", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
