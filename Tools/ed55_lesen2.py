import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
L = ["Characters/Player/Figur/AC_AshFigur","Core/BP_AshGameInstance","Core/Components/BPC_AshCharakterServer","Core/Components/BPC_PlayerComponent","UI/Lobby/WBP_AshCharacterPick","UI/Menus/WBP_AshBackups","UI/Menus/WBP_AshCharacters","UI/Menus/WBP_AshMainMenu","UI/Menus/WBP_AshNewWorld","UI/Menus/WBP_AshSaveRow","UI/Menus/WBP_AshSaveWindow","UI/Menus/WBP_AshWorlds","UI/W_SaveSelector"]
for p in L:
    n = p.split("/")[-1]
    try:
        bp = unreal.load_asset("/Game/Ash/" + p); gs = bt_dsl.graphs(bp)
        out = ""
        for k, g in gs.items():
            if k.startswith("BPI_") and False: continue
            try: out += "\n#### " + k + "\n" + str(BT.read_graph_dsl(g)) + "\n"
            except Exception as e: out += "ERR %s %s\n" % (k, e)
        open("H:/ASH/Saved/qa/hm/ed55_x_%s.txt" % n, "w", encoding="utf-8").write(out)
    except Exception as e: print("FEHLER", p, e)
print("ED55-L2")
