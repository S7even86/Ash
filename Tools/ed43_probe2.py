import unreal, sys
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b=unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
g=bt_dsl.graphs(b)["FensterKleidung"]
for t in ["SetMaterial","SetMaterialbyName"]:
    print("ED43",t,[str(getattr(x,'type_id',x)) for x in BT.find_node_types(g,t) if "Constraint" not in str(getattr(x,'type_id',x))][:30])
