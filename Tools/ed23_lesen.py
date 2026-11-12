import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
for pfad, ziel in (("/Game/Ash/Core/BP_LobbyPod", "pod"), ("/Game/Ash/Core/Components/BPC_LobbyComponent", "lc"), ("/Game/Ash/Characters/Player/Figur/AC_AshFigur", "ac")):
    b = unreal.load_asset(pfad)
    out = []
    for n, g in bt_dsl.graphs(b).items():
        out.append(";;;; GRAPH " + n)
        out.append(str(BT.read_graph_dsl(g)))
    open(f"H:/ASH/Saved/qa/hm/ed23_{ziel}.txt", "w", encoding="utf-8").write("\n".join(out))
    print("ED23", ziel, len(out))
