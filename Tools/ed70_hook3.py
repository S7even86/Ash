# ed70: Beim ersten Oeffnen blieb die Vorschau schwarz (Koerper-Shorts); jedes spaetere InventoryUpdated stimmte. Darum nach BeginPlay 0,5 s warten und InventoryUpdated (= LoadCustomization) einmal nachziehen.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
kn = [i for k, i in zip(alle, infos) if "BindEventtoOnInventoryUpdated" in str(getattr(i, "type_id", "")) or "BindEventtoOnInventoryUpdated" in k.get_name()]
assert len(kn) == 1, len(kn)
i = kn[0]
then = next(p for p in i.output_pins if str(p.name) == "then")
ziele = list(then.connected_pins); assert len(ziele) == 1, len(ziele)
d = BT.get_node_infos([BT.create_node(g, "Utilities|FlowControl|Delay", unreal.IntPoint(3000, 0))])[0]
c = BT.get_node_infos([BT.create_node(g, "CallFunction|InventoryUpdated", unreal.IntPoint(3400, 0))])[0]
BT.set_pin_value(next(p for p in d.input_pins if "uration" in str(p.name)).pin_id, "0.5")
BT.break_pins(then.pin_id, ziele[0])
BT.connect_pins(then.pin_id, next(p for p in d.input_pins if str(p.name) in ("execute", "exec")).pin_id)
BT.connect_pins(next(p for p in d.output_pins if str(p.name) in ("Completed", "then")).pin_id, next(p for p in c.input_pins if str(p.name) in ("execute", "exec")).pin_id)
BT.connect_pins(next(p for p in c.output_pins if str(p.name) == "then").pin_id, ziele[0])
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f, _ = bt_dsl.compile_errors(bp.get_name(), n0)
t = str(BT.read_graph_dsl(g))
o = "FEHLER %s\n%s" % (f, t[:1500])
if not f: o += " save %s" % unreal.EditorAssetLibrary.save_loaded_asset(bp, False)
print(o); open(OUT, "w", encoding="utf-8").write(o)
