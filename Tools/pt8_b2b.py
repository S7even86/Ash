# pt8 Aufgabe 2 (Teil b): Craft Item: Platzpruefung hinter die Zutaten-Entnahme, direkt vor AddItem; passt nichts mehr hinein -> AshCraftFull statt Meldung "Herstellen nicht moeglich" (Zutaten bleiben verbraucht, Ergebnis liegt am Boden)
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent"
bp = unreal.load_asset(P)
if "AshCraftPut" in bt_dsl.graphs(bp):
    print("AshCraftPut weg:", BT.remove_function_graph(bp, "AshCraftPut"))
g = bt_dsl.graphs(bp)["Craft Item"]
def N():
    ks = BT.find_nodes(g, ""); return {k.get_name(): (k, i) for k, i in zip(ks, BT.get_node_infos(ks))}
def pin(nodes, n, name, out=False):
    i = nodes[n][1]
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
nd = N()
if any("AshCraftFull" in str(i.type_id) for k, i in nd.values()):
    raise RuntimeError("schon umgebaut")
ie1_else = pin(nd, "K2Node_IfThenElse_1", "else", True)
f52_exec = pin(nd, "K2Node_CallFunction_0", "execute")
ie2_then = pin(nd, "K2Node_IfThenElse_2", "then", True)
ie2_else = pin(nd, "K2Node_IfThenElse_2", "else", True)
mi2_exec = pin(nd, "K2Node_MacroInstance_2", "Exec")
add_exec = pin(nd, "K2Node_CallFunction_14", "execute")
ntf_exec = pin(nd, "K2Node_CallFunction_11", "execute")
upd_exec = pin(nd, "K2Node_CallFunction_20", "execute")
mi2_done = next(p for p in nd["K2Node_MacroInstance_2"][1].output_pins if any(c.node.get_name() == "K2Node_CallFunction_14" for c in p.connected_pins))
src_id = next(p for p in nd["K2Node_VariableGet_9"][1].output_pins if "CraftedItemID" in str(p.name))
src_amt = pin(nd, "K2Node_CommutativeAssociativeBinaryOperator_2", "ReturnValue", True)
neu = BT.get_node_infos([BT.create_node(g, "CallFunction|AshCraftFull", unreal.IntPoint(2208, 1120))])[0]
n_exec = next(p for p in neu.input_pins if str(p.name) == "execute"); n_then = next(p for p in neu.output_pins if str(p.name) == "then")
n_cid = next(p for p in neu.input_pins if str(p.name) == "CID"); n_amt = next(p for p in neu.input_pins if str(p.name) == "CAmt")
BT.break_pins(ie2_then.pin_id, mi2_exec.pin_id)
BT.break_pins(ie1_else.pin_id, f52_exec.pin_id)
BT.break_pins(mi2_done.pin_id, add_exec.pin_id)
BT.break_pins(ie2_else.pin_id, ntf_exec.pin_id)
BT.connect_pins(ie1_else.pin_id, mi2_exec.pin_id)
BT.connect_pins(mi2_done.pin_id, f52_exec.pin_id)
BT.connect_pins(ie2_then.pin_id, add_exec.pin_id)
BT.connect_pins(ie2_else.pin_id, n_exec.pin_id)
BT.connect_pins(n_then.pin_id, upd_exec.pin_id)
BT.connect_pins(src_id.pin_id, n_cid.pin_id)
BT.connect_pins(src_amt.pin_id, n_amt.pin_id)
for n in ("K2Node_CallFunction_11", "K2Node_CallFunction_9", "K2Node_CallFunction_8", "K2Node_FunctionResult_1"):
    BT.delete_node(nd[n][0])
fehler0 = bt_dsl.compile_errors(bp.get_name())[1]
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), fehler0)
print("Fehler", fehler[-3:])
dsl = str(BT.read_graph_dsl(g))
print(dsl[dsl.find("(if (Variables|Default|GetLDoesNotHaveOneItem)"):][:3500])
