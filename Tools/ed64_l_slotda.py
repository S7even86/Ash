# ed64 Befund 25: BPC_ServerSaveSystem.LoadSave prueft DoesSaveGameExist(Hauptdatei) VOR SicherLaden -> der _neu-Fallback wurde nie erreicht.
# Neu BFL_AshSicher.SlotDa(Slot)->Da (Hauptdatei ODER _neu); der Knoten in LoadSave wird dagegen getauscht.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/Save/BFL_AshSicher")
CODE = '''(fn SlotDa (Slot)
  (if (SaveGame|DoesSaveGameExist Slot)
    (return true))
  (return (SaveGame|DoesSaveGameExist (Utilities|String|Append Slot "_neu"))))'''
print(bt_dsl.write_fn(bp, "SlotDa", (("Slot", "string", "in"), ("Da", "bool", "out")), CODE, muss=("_neu",)))
_, n0 = bt_dsl.compile_errors(bp.get_name()); BT.compile_blueprint(bp); f, _ = bt_dsl.compile_errors(bp.get_name(), n0); print("BFL KOMPILIERFEHLER", f)
b2 = unreal.load_asset("/Game/Ash/Core/Components/BPC_ServerSaveSystem")
g = bt_dsl.graphs(b2)["Load Save"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
kn = [(k, i) for k, i in zip(alle, infos) if "DoesSaveGameExist" in str(i.type_id)]
print("Treffer", len(kn)); assert len(kn) == 1
alt, ai = kn[0]
neu_n = BT.create_node(g, "Class|BFLAshSicher|SlotDa", unreal.IntPoint(int(ai.position.x), int(ai.position.y)))
ni = BT.get_node_infos([neu_n])[0]
print([str(p.name) for p in ni.input_pins], [str(p.name) for p in ni.output_pins])
ein_a = next(p for p in ai.input_pins if str(p.name) == "SlotName"); ein_n = next(p for p in ni.input_pins if str(p.name) == "Slot")
aus_a = next(p for p in ai.output_pins if str(p.name) == "ReturnValue"); aus_n = next(p for p in ni.output_pins if str(p.name) == "Da")
for c in list(ein_a.connected_pins): BT.break_pins(ein_a.pin_id, c); BT.connect_pins(c, ein_n.pin_id)
for c in list(aus_a.connected_pins): BT.break_pins(aus_a.pin_id, c); BT.connect_pins(aus_n.pin_id, c)
BT.delete_node(alt)
_, n0 = bt_dsl.compile_errors(b2.get_name()); BT.compile_blueprint(b2); f, _ = bt_dsl.compile_errors(b2.get_name(), n0); print("SSS KOMPILIERFEHLER", f)
open(OUT, "w").write("ok")
