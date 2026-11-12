import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Core/Components/BPC_LobbyComponent")
print("ED23", str(BT.read_graph_dsl(BT.get_graph(b, "FigurEigene"))))
