# ed63 Punkt 1: ABP_SPFP_Manny_FirstPerson holt PlayerComponent in jedem Update neu vom Character (vorher nur im BeginPlay -> alte Komponente nach Reise/Neuspawn).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib as L
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp, g, by = L.load("/Game/Ash/Shared/BaseAssets/Animations/UE5_Manny/ABP_SPFP_Manny_FirstPerson", "EventGraph")
br, seq, gc = by["K2Node_IfThenElse_4"][0], by["K2Node_ExecutionSequence_0"][0], by["K2Node_VariableGet_2"][0]
st = L.neu(g, "Variables|Default|SetPlayerComponent", -500, 120)
fn = L.neu(g, "Class|BFLShortcuts|GetPlayerComponent", -740, 420)
try:
    BT.break_pins(L.pin(br,"then",True), L.pin(seq,"execute"))
    BT.connect_pins(L.pin(br,"then",True), L.pin(st,"execute"))
    BT.connect_pins(L.pin(st,"then",True), L.pin(seq,"execute"))
    BT.connect_pins(L.pin(gc,"Character",True), L.pin(fn,"Character"))
    BT.connect_pins(L.pin(fn,"ReturnValue",True), L.pin(st,"Player Component"))
except Exception:
    print("FEHLER beim Verdrahten, Knoten", st.get_name(), fn.get_name()); raise
_, n0 = L.bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f,_ = L.bt_dsl.compile_errors(bp.get_name(), n0)
print("KOMPILIERFEHLER", f)
