import sys, importlib
sys.path.insert(0, "G:/Game/Tools")
import ed28_lib; importlib.reload(ed28_lib)
from ed28_lib import *
b, g, by = load("FigurAnwenden")
K = lambda n: by[n][0]
s1 = K("K2Node_VariableSet_1")
entry = [k for n, (k, i) in by.items() if "FunctionEntry" in n][0]
nxt_pins = [c for p in by["K2Node_VariableSet_1"][1].output_pins if str(p.name) == "then" for c in p.connected_pins]
assert len(nxt_pins) == 1, nxt_pins
nxt = nxt_pins[0]
ent_then = [c for p in by[entry.get_name()][1].output_pins if str(p.name) == "then" for c in p.connected_pins]
assert len(ent_then) == 1 and nm(ent_then[0]) == "K2Node_VariableSet_1", ent_then
_, n0 = bt_dsl.compile_errors(b.get_name())
vor = neu(g, "Variables|Ash|Figur|Intern|SetInonRep", 300, 0)
nach = neu(g, "Variables|Ash|Figur|Intern|SetInonRep", 900, 0)
iv, in_ = BT.get_node_infos([vor])[0], BT.get_node_infos([nach])[0]
print("ED28 pins", [str(p.name) for p in iv.input_pins], [str(p.name) for p in iv.output_pins])
pv = next(p for p in iv.input_pins if str(p.name) not in ("execute",))
pn = next(p for p in in_.input_pins if str(p.name) not in ("execute",))
BT.set_pin_value(pv.pin_id, "true")
BT.set_pin_value(pn.pin_id, "false")
# Entry.then -> vor -> Set_1 ; Set_1.then -> nach -> altes Ziel
BT.break_pins(pin(entry, "then", True), pin(s1, "execute"))
BT.connect_pins(pin(entry, "then", True), pin(vor, "execute"))
BT.connect_pins(pin(vor, "then", True), pin(s1, "execute"))
BT.break_pins(pin(s1, "then", True), nxt)
BT.connect_pins(pin(s1, "then", True), pin(nach, "execute"))
BT.connect_pins(pin(nach, "then", True), nxt)
BT.compile_blueprint(b)
fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
print("ED28 FigurAnwenden Kompilierfehler:", fehler)
d = str(BT.read_graph_dsl(g))
i = d.index("SetInonRep")
print("ED28 DSL", d[i-300:i+700].replace(chr(10), " | "))
