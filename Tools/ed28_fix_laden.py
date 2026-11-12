# ed28 A6 (12.11.): FigurLaden – FigurVerbinden fuer alle Figuren, Fremdfiguren mit Code bekommen FigurAnwenden(AshFigurCode). Pin-Chirurgie, kein Speichern.
import sys, importlib
sys.path.insert(0, "G:/Game/Tools")
import ed28_lib; importlib.reload(ed28_lib)
from ed28_lib import *
b, g, by = load("FigurLaden")
K = lambda n: by[n][0]
if "K2Node_IfThenElse_9" in by or any("A6" in str(by[n][1].type_id) for n in by):
    raise RuntimeError("schon umgebaut?")
cast1, if1, cast2, verb, std = K("K2Node_DynamicCast_1"), K("K2Node_IfThenElse_1"), K("K2Node_DynamicCast_2"), K("K2Node_CallFunction_5"), K("K2Node_CallFunction_22")
_, n0 = bt_dsl.compile_errors(b.get_name())
# 1. Cast_1.then -> Cast_2.exec   (statt If_1)
trenne_alle(cast1, "then", True); trenne_alle(if1, "then", True); trenne_alle(verb, "then", True)
BT.connect_pins(pin(cast1, "then", True), pin(cast2, "execute"))
# 2. FigurVerbinden.then -> If_1.exec ; If_1.then -> FigurStandard
BT.connect_pins(pin(verb, "then", True), pin(if1, "execute"))
BT.connect_pins(pin(if1, "then", True), pin(std, "execute"))
# 3. If_1.else -> Branch(Laenge > 0) -> FigurAnwenden(AshFigurCode)
n_if = neu(g, "Utilities|FlowControl|Branch", 2400, 900)
n_get = neu(g, "Variables|Ash|Figur|GetAshFigurCode", 1700, 1000)
n_len = neu(g, "Utilities|Array|Length", 1950, 1000)
n_gt = neu(g, "Math|Integer|integer>integer", 2150, 1000)
n_call = neu(g, "CallFunction|FigurAnwenden", 2700, 900)
BT.connect_pins(pin(if1, "else", True), pin(n_if, "execute"))
BT.connect_pins(pin(n_get, "AshFigurCode", True), pin(n_len, "TargetArray"))
BT.connect_pins(pin(n_len, "ReturnValue", True), pin(n_gt, "A"))
BT.connect_pins(pin(n_gt, "ReturnValue", True), pin(n_if, "Condition"))
BT.connect_pins(pin(n_if, "then", True), pin(n_call, "execute"))
BT.connect_pins(pin(n_get, "AshFigurCode", True), pin(n_call, "Code"))
BT.compile_blueprint(b)
fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
print("ED28 FigurLaden Kompilierfehler:", fehler)
by2 = {k.get_name(): (k, i) for k, i in zip(BT.find_nodes(g, ""), BT.get_node_infos(BT.find_nodes(g, "")))}
dump(by2, "H:/ASH/Saved/qa/hm/ed28_g_FigurLaden_neu.txt")
print("ED28 DSL", str(BT.read_graph_dsl(g)).replace(chr(10), " | ")[:1800])
