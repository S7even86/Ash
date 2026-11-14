# ed70: falschen Aufruf (BPHolsterArrowQuiver.InventoryUpdated) hinter dem Delay durch LoadCustomization dieses Blueprints ersetzen
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
bad = [(k, i) for k, i in zip(alle, infos) if "BPHolsterArrowQuiver" in str(i.type_id) or "HolsterArrowQuiver" in k.get_name() or str(i.type_id).strip("|") == "InventoryUpdated"]
o = "bad %d %s\n" % (len(bad), [str(i.type_id) for k, i in bad])
assert len(bad) == 1
k, i = bad[0]
exe = next(p for p in i.input_pins if str(p.name) in ("execute", "exec"))
vor = list(exe.connected_pins)
then = next(p for p in i.output_pins if str(p.name) == "then")
nach = list(then.connected_pins)
assert len(vor) == 1 and len(nach) == 1
BT.delete_node(k)
n = BT.get_node_infos([BT.create_node(g, "CallFunction|LoadCustomization", unreal.IntPoint(3400, 0))])[0]
o += "neu %s\n" % n.type_id
BT.connect_pins(vor[0], next(p for p in n.input_pins if str(p.name) in ("execute", "exec")).pin_id)
BT.connect_pins(next(p for p in n.output_pins if str(p.name) == "then").pin_id, nach[0])
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f, _ = bt_dsl.compile_errors(bp.get_name(), n0)
t = str(BT.read_graph_dsl(g))
o += "FEHLER %s\n%s" % (f, t[:700])
if not f: o += " save %s" % unreal.EditorAssetLibrary.save_loaded_asset(bp, False)
print(o); open(OUT, "w", encoding="utf-8").write(o)
