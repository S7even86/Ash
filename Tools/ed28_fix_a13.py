# ed28 A13 (12.11.): FigurSpeichern – ohne vorhandenen Spielstand neu anlegen (CreateSaveGameObject), Code setzen, speichern, weiter wie im Ja-Zweig.
import sys, importlib
sys.path.insert(0, "G:/Game/Tools")
import ed28_lib; importlib.reload(ed28_lib)
from ed28_lib import *
b, g, by = load("FigurSpeichern")
K = lambda n: by[n][0]
ifn, slot, cast_ok = K("K2Node_IfThenElse_2"), K("K2Node_CallFunction_16"), K("K2Node_DynamicCast_1")
assert not [c for p in by["K2Node_IfThenElse_2"][1].output_pins if str(p.name) == "else" for c in p.connected_pins]
_, n0 = bt_dsl.compile_errors(b.get_name())
cr = neu(g, "SaveGame|CreateSaveGameObject", 800, 600)
ci = BT.get_node_infos([cr])[0]
print("ED28 create pins", [str(p.name) for p in ci.input_pins], [str(p.name) for p in ci.output_pins])
cls_pin = next(p for p in ci.input_pins if str(p.name) not in ("execute",))
BT.set_pin_value(cls_pin.pin_id, "/Game/Ash/Core/Save/SAV_Customization.SAV_Customization_C")
ct = neu(g, "Utilities|Casting|CastToSAV_Customization", 1100, 600)
gt = neu(g, "Variables|Ash|Figur|GetAshFigurCode", 1100, 800)
st_ = neu(g, "Class|SAVCustomization|SetAshFigurCode", 1400, 600)
sv = neu(g, "SaveGame|SaveGametoSlot", 1700, 600)
BT.connect_pins(pin(ifn, "else", True), pin(cr, "execute"))
BT.connect_pins(pin(cr, "then", True), pin(ct, "execute"))
BT.connect_pins(pin(cr, "ReturnValue", True), pin(ct, "Object"))
BT.connect_pins(pin(ct, "then", True), pin(st_, "execute"))
BT.connect_pins(pin(ct, "AsSAV Customization", True), pin(st_, "self"))
BT.connect_pins(pin(gt, "AshFigurCode", True), pin(st_, "AshFigurCode"))
BT.connect_pins(pin(st_, "then", True), pin(sv, "execute"))
BT.connect_pins(pin(ct, "AsSAV Customization", True), pin(sv, "SaveGameObject"))
BT.connect_pins(pin(slot, "ReturnValue", True), pin(sv, "SlotName"))
BT.connect_pins(pin(sv, "then", True), pin(cast_ok, "execute"))
BT.compile_blueprint(b)
fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
print("ED28 FigurSpeichern Kompilierfehler:", fehler)
print("ED28 DSL", str(BT.read_graph_dsl(g)).replace(chr(10), " | ")[:2500])
