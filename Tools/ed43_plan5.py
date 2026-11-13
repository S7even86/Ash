# ed43: Plan Aufgabe 5 (Log-Zeilen [AshMenu]/[AshStart]): echte Klicks, Kopie der Spielstaende aus ed40_daten (mit Charakter und Welten)
import json, os
QA = "H:/ASH/Saved/qa/hm"
fs = [f for f in os.listdir(QA + "/ed40_daten") if f.endswith(".sav")]
W = "/Game/Ash/UI/Menus/WBP_AshWorlds"
C = "/Game/Ash/UI/Menus/WBP_AshCharacters"
klick = lambda feld, seite: {"op": "py", "code": "SEITE=%r; FELD=%r" % (seite, feld) + chr(10) + "exec(open('G:/Game/Tools/ed40_klickcode.py', encoding='utf-8').read())"}
S = [{"op": "wait", "s": 3}, {"op": "size", "v": "1920x1080"}, {"op": "wait", "s": 3}, {"op": "schalter", "v": True},
     {"op": "main", "fn": "CharactersAuf"}, {"op": "wait", "s": 3}, klick("KnopfNeu", C), {"op": "wait", "s": 6},
     {"op": "py", "code": "print('MARK Creator offen')"}, klick("KnopfZurueck", "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"), {"op": "wait", "s": 4},
     {"op": "seite", "cls": C, "fn": "HmZurueck", "args": []}, {"op": "wait", "s": 2},
     {"op": "main", "fn": "WorldsAuf"}, {"op": "wait", "s": 3}, klick("KnopfEnter", W), {"op": "wait", "s": 4},
     {"op": "shot", "name": "ed43_5_lager"}, {"op": "schalter", "v": False}, {"op": "ende"}]
json.dump({"bps": [], "schritte": S, "vorher": [{"art": "kopie", "von": QA + "/ed40_daten", "dateien": fs}]}, open(QA + "/plan.json", "w", encoding="utf-8"), ensure_ascii=False)
