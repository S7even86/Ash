# ed63 Punkt 3: W_PlayerStats.AshVitalsCore setzt den Namen des Hotbar-Gegenstands nur, wenn Inventory einen Eintrag hat (vorher Inventory[0] bei leerem Inventar -> Script Msg index 0 length 0).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib as L
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp, g, by = L.load("/Game/Ash/UI/W_PlayerStats", "AshVitalsCore")
br, iv = by["K2Node_IfThenElse_0"][0], by["K2Node_CallArrayFunction_0"][0]
glow, st, nxt, inv = by["K2Node_CallFunction_111"][0], by["K2Node_CallFunction_119"][0], by["K2Node_CallFunction_120"][0], by["K2Node_VariableGet_58"][0]
BT.break_pins(L.pin(glow,"then",True), L.pin(st,"execute"))
BT.connect_pins(L.pin(glow,"then",True), L.pin(br,"execute"))
BT.connect_pins(L.pin(inv,"Inventory",True), L.pin(iv,"TargetArray"))
BT.set_pin_value(L.pin(iv,"IndexToTest"), "0")
BT.connect_pins(L.pin(iv,"ReturnValue",True), L.pin(br,"Condition"))
BT.connect_pins(L.pin(br,"then",True), L.pin(st,"execute"))
BT.connect_pins(L.pin(br,"else",True), L.pin(nxt,"execute"))
_, n0 = L.bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f,_ = L.bt_dsl.compile_errors(bp.get_name(), n0)
print("KOMPILIERFEHLER", f)
