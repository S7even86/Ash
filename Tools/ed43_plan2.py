# ed43: Plan Aufgabe 2 (Sperre ohne Charakter): echter Klick auf Enter in der Weltwahl, Schalter an, kein Charakter gewaehlt (SAVE_LocalData fehlt in der Kopie)
import json, os
QA = "H:/ASH/Saved/qa/hm"
fs = [f for f in os.listdir(QA + "/ed40_daten") if f.startswith("SAVE_") and "LocalData" not in f]
W = "/Game/Ash/UI/Menus/WBP_AshWorlds"
klick = lambda feld, seite: {"op": "py", "code": "SEITE=%r; FELD=%r" % (seite, feld) + chr(10) + "exec(open('G:/Game/Tools/ed40_klickcode.py', encoding='utf-8').read())"}
S = [{"op": "wait", "s": 3}, {"op": "size", "v": "1920x1080"}, {"op": "wait", "s": 3}, {"op": "schalter", "v": True},
     {"op": "main", "fn": "WorldsAuf"}, {"op": "wait", "s": 3}, {"op": "text", "cls": W, "felder": ["DName", "KnopfEnterText"]},
     {"op": "shot", "name": "ed43_2_vorher"}, {"op": "wait", "s": 1},
     {"op": "py", "code": "print('KARTE', w.get_name())"},
     klick("KnopfEnter", W), {"op": "wait", "s": 1.2}, {"op": "shot", "name": "ed43_2_meldung"}, {"op": "wait", "s": 2},
     {"op": "anzahl", "cls": W}, {"op": "py", "code": "print('KARTE', w.get_name())"}, {"op": "shot", "name": "ed43_2_danach"}, {"op": "wait", "s": 1},
     {"op": "schalter", "v": False}, {"op": "ende"}]
json.dump({"bps": [], "schritte": S, "vorher": [{"art": "kopie", "von": QA + "/ed40_daten", "dateien": fs}]}, open(QA + "/plan.json", "w", encoding="utf-8"), ensure_ascii=False)
