import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

P = "/Game/Ash/Core/Save/BFL_AshSicher"
if not unreal.EditorAssetLibrary.does_asset_exist(P):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    tools.create_asset("BFL_AshSicher", "/Game/Ash/Core/Save", unreal.Blueprint, unreal.BlueprintFunctionLibraryFactory())
b = unreal.load_asset(P)
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([b])
g = bt_dsl.ensure_fn(b, "SicherSchreiben", [("Spiel", unreal.SaveGame.static_class()), ("Slot", "string"), ("Ok", "bool", "out")])
print("ED55-A2 fn", g)
g = bt_dsl.graphs(b)["SicherSchreiben"]
for q in ["GetObjectClass", "GetClassDisplayName", "IsValid", "GetGameInstance"]:
    print("ED55-A2", q, str(BT.find_node_types(g, q))[:300])
