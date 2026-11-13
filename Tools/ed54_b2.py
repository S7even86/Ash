# ED54 Punkt 1b2: HmVerborgen hat Exec-Pins -> in den Ausfuehrungsweg vor den Branch
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED54-B2"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshCoop"); eg = bt_dsl.graphs(b)["EventGraph"]
ns = BT.find_nodes(eg, ""); inf = dict(zip([n.get_name() for n in ns], BT.get_node_infos(ns)))
hv = [i for k, i in inf.items() if str(i.type_id).endswith("|HmVerborgen")][0]
lp = inf["K2Node_MacroInstance_11"]
br = [i for k, i in inf.items() if "Branch" in str(i.type_id) and k not in ("K2Node_IfThenElse_4", "K2Node_IfThenElse_5") and any(str(p.name) == "else" and len(p.connected_pins) for p in i.output_pins)]
print(TAG, "Branch gefunden", len(br))
br = br[0]
P = lambda i, name, outp=False: next(p for p in (i.output_pins if outp else i.input_pins) if str(p.name) == name)
lbody = P(lp, "LoopBody", True); bex = P(br, "execute")
print(TAG, "LoopBody ->", len(lbody.connected_pins))
BT.break_pins(lbody.pin_id, bex.pin_id)
BT.connect_pins(lbody.pin_id, P(hv, "execute").pin_id)
BT.connect_pins(P(hv, "then", True).pin_id, bex.pin_id)
BT.compile_blueprint(b, True)
print(TAG, str(b.get_editor_property("status")))
print(TAG, "Warnungen/Fehler:", bt_dsl.compile_errors("WBP_AshCoop")[0][-3:])
