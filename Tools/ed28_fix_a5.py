# ed28 A5 (12.11.): FigurAnwenden – Index -1 von FindeBindungIndex: (a) Max(Index,0) vor die aussenliegenden BindGroomAsset-Gets, (b) bei -1 Binding auf None setzen.
import sys, importlib
sys.path.insert(0, "G:/Game/Tools")
import ed28_lib; importlib.reload(ed28_lib)
from ed28_lib import *
b, g, by = load("FigurAnwenden")
K = lambda n: by[n][0]
def outs(n, name):
    return [c for p in by[n][1].output_pins if str(p.name) == name for c in p.connected_pins]
def ins(n, name):
    return [c for p in by[n][1].input_pins if str(p.name) == name for c in p.connected_pins]
_, n0 = bt_dsl.compile_errors(b.get_name())
paare = {"K2Node_CallFunction_44": "K2Node_CallFunction_50", "K2Node_CallFunction_76": "K2Node_CallFunction_82", "K2Node_CallFunction_108": "K2Node_CallFunction_114"}
for fbi, S in paare.items():
    cast = nm(ins(S, "InBinding")[0]); assert by[cast][1].type_id and "CastToGroomBindingAsset" in str(by[cast][1].type_id), cast
    ifn = nm(ins(cast, "execute")[0]); assert "Branch" in str(by[ifn][1].type_id), ifn
    getinner = nm(ins(cast, "Object")[0])
    assert nm(ins(getinner, "Dimension 1")[0]) == fbi, (getinner, fbi)
    aussen = [nm(c) for c in outs(fbi, "Index") if "GetArrayItem" in nm(c) and nm(c) != getinner]
    assert len(aussen) == 1, aussen
    # (a) Max(Index, 0) vor dem aeusseren Get
    mx = neu(g, "Math|Integer|Max(Integer)", 3000, 3000)
    BT.break_pins(pin(K(fbi), "Index", True), pin(K(aussen[0]), "Dimension 1"))
    BT.connect_pins(pin(K(fbi), "Index", True), pin(mx, "A"))
    BT.connect_pins(pin(mx, "ReturnValue", True), pin(K(aussen[0]), "Dimension 1"))
    # (b) else: SetBindingAsset(self, None)
    elsepin = [c for p in by[ifn][1].output_pins if str(p.name) == "else" for c in p.connected_pins]
    assert len(elsepin) == 1, elsepin
    cont = elsepin[0]
    selfsrc = ins(S, "self")[0]
    N = neu(g, "Groom|SetBindingAsset", 3000, 3200)
    BT.break_pins(pin(K(ifn), "else", True), cont)
    BT.connect_pins(pin(K(ifn), "else", True), pin(N, "execute"))
    BT.connect_pins(pin(N, "then", True), cont)
    BT.connect_pins(selfsrc, pin(N, "self"))
    print("ED28 A5", fbi, "Max vor", aussen[0], "else-Binding-None an", ifn)
BT.compile_blueprint(b)
fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
print("ED28 FigurAnwenden Kompilierfehler:", fehler)
d = str(BT.read_graph_dsl(g))
for key in ("(elif", "(else"):
    pass
i = d.index("SetBindingAsset")
print("ED28 DSL", d[i-600:i+900].replace(chr(10), " | "))
