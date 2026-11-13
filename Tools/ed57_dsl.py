"""ed57: DSL-Text einiger Funktionen nur lesen (kein Speichern) nach H:/ASH/Saved/qa/ui57/dsl/."""
import sys, os, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
ZIEL = {"Menus/WBP_AshMainMenu": ["WorldsAuf", "KoopAuf", "CharactersAuf", "EinstellungenAuf", "LadenAuf", "Zeigen", "Schritt", "NeuesSpiel", "Weiterspielen", "RueckAuf", "Zurueck", "HmErsterStartAuf"],
        "Menus/WBP_AshWorlds": ["HmNeuAuf", "HmSicherungenAuf", "HmDetail", "HmSpiel", "HmEinstAuf", "HmZeigen", "HmZurueck", "HmSchritt", "HmAktion", "HmJa"],
        "Menus/WBP_AshNewWorld": ["HmZeigen", "HmWechsel", "HmHinein", "HmFertig", "HmModus", "HmTeil", "HmWaehle"],
        "Menus/WBP_AshBackups": ["HmZeigen", "HmWelt", "HmDetail"],
        "Menus/WBP_AshCharacters": ["HmZeigen", "HmAussehen", "HmDetail", "HmNeu", "HmAktion"],
        "Menus/WBP_AshCoop": ["ReiterZeigen", "HmWaehle", "LagerAuf", "HmGehe", "Starten", "HmZustaende"],
        "Menus/WBP_AshSettings": ["Zeigen", "ReiterZeigen", "Schritt"],
        "Menus/WBP_AshLager": ["Zeigen", "MenueZeigen", "Schritt"],
        "Menus/WBP_AshPauseMenu": ["Zeigen", "Schritt"],
        "Menus/WBP_AshSaveWindow": ["Zeigen", "Fuellen"],
        "Menus/WBP_AshHelpWindow": ["Zeigen", "BereichWahl"],
        "Menus/WBP_AshLanding": ["HmWeiter"],
        "Lobby/W_LobbyMenu": ["Open Window", "Close Window", "HmLanding", "HmVersionMeldung"]}
os.makedirs("H:/ASH/Saved/qa/ui57/dsl", exist_ok=True)
for p, fns in ZIEL.items():
    b = unreal.load_asset("/Game/Ash/UI/" + p)
    gs = bt_dsl.graphs(b)
    t = ""
    for f in fns:
        if f in gs:
            t += f"\n;;;;;;;; {f}\n" + str(BT.read_graph_dsl(gs[f]))
    open(f"H:/ASH/Saved/qa/ui57/dsl/{p.split('/')[1]}.txt", "w", encoding="utf-8").write(t)
print("ED57-DSL fertig")
