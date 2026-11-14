import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
P="/Game/Ash/UI/Menus/WBP_AshSettingRow"
b=unreal.load_asset(P)
for g in list(BT.list_graphs(b)):
    if g.get_name().startswith("ProbeX"):
        unreal.BlueprintEditorLibrary.remove_function_graph(b, g.get_name()); print("entfernt", g.get_name())
unreal.BlueprintEditorLibrary.compile_blueprint(b)
print(str(b.get_editor_property("status")), [g.get_name() for g in BT.list_graphs(b)])
print("gespeichert", unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
