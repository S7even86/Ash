# ed63 Punkt 4: AttachComponentToComponent(AshEyes) am Ich-Sicht-Boom nur, wenn BodyMesh ein Skelett-Mesh hat; sonst gleicher Anhang ohne Sockel (vorher: Warnung GetSocketInfoByName, Anhang am Ursprung).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib as L
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp, g, by = L.load("/Game/Ash/Core/ThirdPersonCharacter", "EventGraph")
n135, n151, g22, g152, v28 = (by[x][0] for x in ("K2Node_CallFunction_135","K2Node_CallFunction_151","K2Node_VariableGet_22","K2Node_VariableGet_152","K2Node_VariableSet_28"))
# Wiederaufnahme: Knoten aus dem ersten Lauf (Pinnamen erst beim Anlegen bekannt) wiederverwenden, Wegwerf-Knoten loeschen
BT.delete_node(by["K2Node_MacroInstance_29"][0])
gm, iv, na = by["K2Node_VariableGet_226"][0], by["K2Node_MacroInstance_30"][0], by["K2Node_CallFunction_424"][0]
# Verdrahtung
BT.connect_pins(L.pin(n135,"then",True), L.pin(iv,"exec"))
BT.connect_pins(L.pin(g22,"BodyMesh",True), L.pin(gm,"self"))
i_gm = BT.get_node_infos([gm])[0]; out_gm = list(i_gm.output_pins)[0]
BT.connect_pins(out_gm.pin_id, L.pin(iv,"InputObject"))
BT.connect_pins(L.pin(iv,"Is Valid",True), L.pin(n151,"execute"))
BT.connect_pins(L.pin(iv,"Is Not Valid",True), L.pin(na,"execute"))
BT.connect_pins(L.pin(g152,"CameraBoom",True), L.pin(na,"self"))
BT.connect_pins(L.pin(g22,"BodyMesh",True), L.pin(na,"Parent"))
BT.set_pin_value(L.pin(na,"SocketName"), "None")
BT.set_pin_value(L.pin(na,"LocationRule"), "SnapToTarget")
BT.set_pin_value(L.pin(na,"RotationRule"), "KeepRelative")
BT.set_pin_value(L.pin(na,"ScaleRule"), "KeepRelative")
BT.set_pin_value(L.pin(na,"bWeldSimulatedBodies"), "true")
BT.connect_pins(L.pin(na,"then",True), L.pin(v28,"execute"))
_, n0 = L.bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f,_ = L.bt_dsl.compile_errors(bp.get_name(), n0)
print("KOMPILIERFEHLER", f)
open(OUT,"w").write(str(f))
