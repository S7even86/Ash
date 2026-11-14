# ed63 Punkt 2: AshSwapOk lehnt ab (Rueckgabe false), wenn FromInv oder ToInv leer ist (vorher Accessed None an AshIDAt).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib as L
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp, g, by = L.load("/Game/Ash/Core/Components/BPC_PlayerInventoryComponent", "AshSwapOk")
ent, c2 = by["K2Node_FunctionEntry_0"][0], by["K2Node_CallFunction_2"][0]
iv1 = L.neu(g, "Utilities|IsValid", 160, -300)
iv2 = L.neu(g, "Utilities|IsValid", 400, -300)
ret = L.neu(g, "|AddReturnNode...", 640, -300)
try:
    BT.break_pins(L.pin(ent,"then",True), L.pin(c2,"execute"))
    BT.connect_pins(L.pin(ent,"then",True), L.pin(iv1,"exec"))
    BT.connect_pins(L.pin(ent,"FromInv",True), L.pin(iv1,"InputObject"))
    BT.connect_pins(L.pin(iv1,"Is Valid",True), L.pin(iv2,"exec"))
    BT.connect_pins(L.pin(ent,"ToInv",True), L.pin(iv2,"InputObject"))
    BT.connect_pins(L.pin(iv2,"Is Valid",True), L.pin(c2,"execute"))
    BT.connect_pins(L.pin(iv1,"Is Not Valid",True), L.pin(ret,"execute"))
    BT.connect_pins(L.pin(iv2,"Is Not Valid",True), L.pin(ret,"execute"))
    BT.set_pin_value(L.pin(ret,"Ok"), "false")
except Exception:
    print("FEHLER Knoten", iv1.get_name(), iv2.get_name(), ret.get_name()); raise
_, n0 = L.bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f,_ = L.bt_dsl.compile_errors(bp.get_name(), n0)
print("KOMPILIERFEHLER", f)
