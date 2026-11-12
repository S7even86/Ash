# ed36 (12.11.) Punkt 1: BP_CharacterView.GroomLodEins - Make-Knoten (MakeHairGroupDesc): Override-Haken je Pin aus (Werte kommen aus dem Asset), nur LOD-Bias bleibt gesetzt. Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED36-FIX1"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
print(TAG, "dirty vorher", [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
b = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = BT.get_graph(b, "GroomLodEins")
mk = [k for k in BT.find_nodes(g, "") if "MakeStruct" in k.get_name()]
assert len(mk) == 1, len(mk)
for k in mk:
    sp = list(k.get_editor_property("show_pin_for_properties"))
    for x in sp:
        x.set_editor_property("show_pin", True)
        x.set_editor_property("is_override_enabled", False)
    k.set_editor_property("show_pin_for_properties", sp)
_, n0 = bt_dsl.compile_errors(b.get_name())
BT.compile_blueprint(b)
print(TAG, "Fehler", bt_dsl.compile_errors(b.get_name(), n0)[0])
for k in mk:
    print(TAG, k.get_name(), [(str(x.get_editor_property('property_name')), x.get_editor_property('show_pin'), x.get_editor_property('is_override_enabled')) for x in k.get_editor_property("show_pin_for_properties")])
print(TAG, str(BT.read_graph_dsl(g)).replace(chr(10), " | "))
print(TAG, "status", b.get_editor_property("status"), "ungespeichert")
