import sys, unreal
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset("/Game/Ash/UI/W_ArmorPanel")
g=bt_dsl.graphs(bp)["EventGraph"]
for n in BT.find_nodes(g, title="Visibility"):
    for p in n.list_input_pins():
        if str(p.get_pin_name())=="InVisibility" and p.get_pin_value()=="HitTestInvisible":
            print("ED17 set",p.set_pin_value("Collapsed"))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print("ED17 fehler",bt_dsl.compile_errors("W_ArmorPanel"))
print("ED17 saved",unreal.EditorAssetLibrary.save_asset("/Game/Ash/UI/W_ArmorPanel",only_if_is_dirty=False))
