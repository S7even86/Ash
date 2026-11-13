# ed40 (13.11. nachts): zwei Handtest-Fehler am Hauptmenü.
#  Punkt 7: WBP_AshCharacters.HmDaten ohne Platzhalter (nach Delete des letzten Charakters tauchten Runa und Halvar auf).
#  Punkt 12: WBP_AshWorlds.HmAktion, Zweig „Who may join: Nobody“: gleich servertravel statt WBPLobbyMenu.StartGame (Zähler mit Tick-Ton, Ausblenden, 1 s Warten).
# Aufruf: ue_remote "G:/Game/Tools/ed40_fix.py bauen"  (schreibt und kompiliert, speichert nichts)  |  "... speichern" (speichert nur diese zwei Pakete)
import sys
ARGS = list(sys.argv[1:])
sys.argv = ["hm_menue.py", "ed40_keiner"]
exec(open("G:/Game/Tools/hm_menue.py", encoding="utf-8").read())
QA = "H:/ASH/Saved/qa/hm"
bc, bw = unreal.load_asset(P_CH), unreal.load_asset(P_WORLDS)
if ARGS and ARGS[0] == "bauen":
    open(f"{QA}/ed40_vorher.txt", "w", encoding="utf-8").write("=== Characters.HmDaten\n" + str(BT.read_graph_dsl(bt_dsl.graphs(bc)["HmDaten"])) + "\n=== Worlds.HmAktion\n" + str(BT.read_graph_dsl(bt_dsl.graphs(bw)["HmAktion"])))
    d1 = bt_dsl.write_fn(bc, "HmDaten", [], CH_DATEN, muss=("HmEcht",))
    d2 = bt_dsl.write_fn(bw, "HmAktion", [], AS_AKTION, muss=("servertravel", "HmMerken", "CreateModifySave", "SetServerSaveName", "HmSitzungStart"))
    assert "Charaktere" not in d1 and "StartGame" not in d2, "Platzhalter oder StartGame noch da"
    print(TAG, "ED40 Status", kompilieren(P_CH), kompilieren(P_WORLDS))
    open(f"{QA}/ed40_nachher.txt", "w", encoding="utf-8").write("=== Characters.HmDaten\n" + d1 + "\n=== Worlds.HmAktion\n" + d2)
if ARGS and ARGS[0] == "speichern":
    for p in (P_CH, P_WORLDS):
        print(TAG, "ED40 gespeichert" if eal.save_asset(p, only_if_is_dirty=False) else "ED40 NICHT gespeichert", p)
