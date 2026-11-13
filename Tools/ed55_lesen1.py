import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
for n, p in [("lc","/Game/Ash/Core/BP_LobbyController"),("ss","/Game/Ash/Core/Components/BPC_ServerSaveSystem"),("wd","/Game/Ash/Core/Components/BPC_AshWeltDaten"),("cl","/Game/Ash/Core/Components/AC_AshCharakterClient"),("lob","/Game/Ash/Core/Components/BPC_LobbyComponent"),("md","/Game/Ash/UI/Menus/BFL_AshMenuDaten")]:
    bp = unreal.load_asset(p); gs = bt_dsl.graphs(bp)
    out = "GRAPHS: " + ", ".join(gs.keys()) + "\n"
    for k, g in gs.items():
        try: out += "\n#### " + k + "\n" + str(BT.read_graph_dsl(g)) + "\n"
        except Exception as e: out += "ERR %s %s\n" % (k, e)
    open("H:/ASH/Saved/qa/hm/ed55_%s.txt" % n, "w", encoding="utf-8").write(out)
print("ED55-L1")
