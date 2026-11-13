import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
print("ED50", [n for n in dir(unreal.BlueprintEditorLibrary) if "remove" in n or "delete" in n or "variable" in n])
print("ED50", [n for n in dir(BT) if not n.startswith("_")])
b = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
print("ED50", BT.list_variables(b))
