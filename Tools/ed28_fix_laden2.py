import sys, importlib
sys.path.insert(0, "G:/Game/Tools")
import ed28_lib; importlib.reload(ed28_lib)
from ed28_lib import *
b, g, by = load("FigurLaden")
K = lambda n: by[n][0]
n_if, n_get, n_len, n_call = K("K2Node_IfThenElse_0"), K("K2Node_VariableGet_49"), K("K2Node_CallArrayFunction_7"), K("K2Node_CallFunction_55")
if1 = K("K2Node_IfThenElse_1")
_, n0 = bt_dsl.compile_errors(b.get_name())
n_gt = neu(g, "Utilities|Operators|Greater(>)", 2150, 1000)
print("ED28 gt", n_gt.get_name() if n_gt else None)
BT.connect_pins(pin(n_len, "ReturnValue", True), pin(n_gt, "A"))
BT.connect_pins(pin(n_gt, "ReturnValue", True), pin(n_if, "Condition"))
BT.connect_pins(pin(n_if, "then", True), pin(n_call, "execute"))
BT.connect_pins(pin(n_get, "AshFigurCode", True), pin(n_call, "Code"))
BT.connect_pins(pin(if1, "else", True), pin(n_if, "execute"))
BT.compile_blueprint(b)
fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
print("ED28 FigurLaden Kompilierfehler:", fehler)
alle = BT.find_nodes(g, ""); by2 = {k.get_name(): (k, i) for k, i in zip(alle, BT.get_node_infos(alle))}
dump(by2, "H:/ASH/Saved/qa/hm/ed28_g_FigurLaden_neu.txt")
print("ED28 DSL", str(BT.read_graph_dsl(g)).replace(chr(10), " | ")[:2500])
