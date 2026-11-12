# ed28 A6 (12.11.): FigurAugenBegrenzen – FigurLaden fuer ALLE Figuren, sobald deren Gesichts-Komponente da ist (statt nur fuer die lokale Figur).
import sys, importlib
sys.path.insert(0, "G:/Game/Tools")
import ed28_lib; importlib.reload(ed28_lib)
from ed28_lib import *
b, g, by = load("FigurAugenBegrenzen")
K = lambda n: by[n][0]
cast, loc, andn = K("K2Node_DynamicCast_28"), K("K2Node_CallFunction_253"), K("K2Node_CommutativeAssociativeBinaryOperator_27")
_, n0 = bt_dsl.compile_errors(b.get_name())
gf = neu(g, "Class|ThirdPersonCharacter|GetFaceComponent", 600, 1500)
on = neu(g, "Utilities|GetObjectName", 900, 1500)
ne = neu(g, "Utilities|String|NotEqualExactly(String)", 1200, 1500)
for k in (gf, on, ne):
    i = BT.get_node_infos([k])[0]
    print("ED28 pins", k.get_name(), [str(p.name) for p in i.input_pins], [str(p.name) for p in i.output_pins])
BT.connect_pins(pin(cast, "AsThird Person Character", True), pin(gf, "self"))
BT.connect_pins(pin(gf, "Face Component", True), pin(on, "Object"))
BT.connect_pins(pin(on, "ReturnValue", True), pin(ne, "A"))
BT.set_pin_value(pin(ne, "B"), "None")
trenne_alle(andn, "B")
BT.connect_pins(pin(ne, "ReturnValue", True), pin(andn, "B"))
BT.delete_node(loc)
BT.compile_blueprint(b)
fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
print("ED28 FigurAugenBegrenzen Kompilierfehler:", fehler)
d = str(BT.read_graph_dsl(g))
print("ED28 DSL", d[:900].replace(chr(10), " | "))
