# U4b Schritt 1: Menü-Blueprints nur lesen und als DSL-Text nach H:/ASH/Saved/u4b_dsl/ schreiben.
# Speichert nichts. read_graph_dsl markiert Pakete als ungespeichert, beim Beenden "Don't Save".
# Aufruf: ue_remote.py "G:/Game/Tools/u4b_ablesen.py" --project Ash --timeout 600   (kein Play, Oberfläche Englisch)
import os
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

ZIEL = "H:/ASH/Saved/u4b_dsl"
BPS = [
    "/Game/Ash/Core/BP_LobbyController",
    "/Game/Ash/Core/Components/BPC_LobbyComponent",
    "/Game/Ash/Core/BP_AshGameInstance",
    "/Game/Ash/Core/BP_PlayerController",
    "/Game/Ash/Core/Components/BPC_ServerSaveSystem",
    "/Game/Ash/Core/Save/SAV_Options",
    "/Game/Ash/Core/Save/SAV_ServerData",
    "/Game/Ash/UI/Lobby/W_LobbyMenu",
    "/Game/Ash/UI/Lobby/W_Options",
    "/Game/Ash/UI/Lobby/W_Option_Video",
    "/Game/Ash/UI/Lobby/W_Option_Audio",
    "/Game/Ash/UI/Lobby/W_Option_Controlls",
    "/Game/Ash/UI/Lobby/W_Option_UI",
    "/Game/Ash/UI/Mission/W_PauseMenu",
    "/Game/Ash/UI/W_SaveSelector",
    "/Game/Ash/UI/W_SaveSelectorItem",
    "/Game/Ash/UI/W_Bigmap",
    "/Game/Ash/UI/W_Shop",
]

os.makedirs(ZIEL, exist_ok=True)
for pfad in BPS:
    bp = unreal.load_asset(pfad)
    name = pfad.rsplit("/", 1)[1]
    if not bp:
        print("Ash u4b: fehlt", pfad)
        continue
    try:
        graphen = BT.list_graphs(bp)
    except Exception as e:
        print("Ash u4b:", name, "keine Graphen:", e)
        continue
    with open(f"{ZIEL}/{name}__graphs.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(g.get_name() for g in graphen))
    with open(f"{ZIEL}/{name}__vars.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(str(v) for v in BT.list_variables(bp)))
    ok = fehl = 0
    for g in graphen:
        gname = g.get_name()
        try:
            text = str(BT.read_graph_dsl(g))
            ok += 1
        except Exception as e:
            text = f";; NICHT LESBAR: {e}"
            fehl += 1
        with open(f"{ZIEL}/{name}__{gname}.dsl", "w", encoding="utf-8") as f:
            f.write(text)
    print(f"Ash u4b: {name} {ok} gelesen, {fehl} nicht lesbar")
