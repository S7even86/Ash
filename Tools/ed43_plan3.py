# ed43: Plan Aufgabe 3 (nach New Character und Done zurueck in die Charakterliste): echte Klicks, Schalter an, Kopie der Welten ohne Optionen-Datei
import json, os
QA = "H:/ASH/Saved/qa/hm"
fs = [f for f in os.listdir(QA + "/ed40_daten") if f.startswith("SAVE_") and "LocalData" not in f]
C = "/Game/Ash/UI/Menus/WBP_AshCharacters"
P = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"
klick = lambda feld, seite: {"op": "py", "code": "SEITE=%r; FELD=%r" % (seite, feld) + chr(10) + "exec(open('G:/Game/Tools/ed40_klickcode.py', encoding='utf-8').read())"}
S = [{"op": "wait", "s": 3}, {"op": "size", "v": "1920x1080"}, {"op": "wait", "s": 3}, {"op": "schalter", "v": True},
     {"op": "main", "fn": "CharactersAuf"}, {"op": "wait", "s": 3}, {"op": "text", "cls": C, "felder": ["DName"]}, {"op": "anzahl", "cls": C},
     {"op": "shot", "name": "ed43_3_vorher"}, {"op": "wait", "s": 1},
     klick("KnopfNeu", C), {"op": "wait", "s": 8}, {"op": "anzahl", "cls": P}, {"op": "shot", "name": "ed43_3_creator"}, {"op": "wait", "s": 1},
     klick("KnopfFertig", P), {"op": "wait", "s": 5}, {"op": "anzahl", "cls": P}, {"op": "anzahl", "cls": C}, {"op": "text", "cls": C, "felder": ["DName"]},
     {"op": "vis", "cls": C, "name": "DetailDaten"}, {"op": "shot", "name": "ed43_3_danach"}, {"op": "wait", "s": 1},
     {"op": "dateien", "slots": []}, {"op": "schalter", "v": False}, {"op": "ende"}]
json.dump({"bps": [], "schritte": S, "vorher": [{"art": "kopie", "von": QA + "/ed40_daten", "dateien": fs}]}, open(QA + "/plan.json", "w", encoding="utf-8"), ensure_ascii=False)
