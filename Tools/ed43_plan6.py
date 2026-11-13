# ed43: Plan Aufgabe 6 (Weltliste nach zuletzt gespielt): zwei Welt-Dateien der Testkopie bekommen AshZuletzt (nur Kopie), Worlds zeigt die neueste zuerst
import json, os
QA = "H:/ASH/Saved/qa/hm"
fs = [f for f in os.listdir(QA + "/ed40_daten") if f.endswith(".sav")]
W = "/Game/Ash/UI/Menus/WBP_AshWorlds"
SET = ("for slot, z in (('SAVE_8B0AFC7047F3908033AD7DBB326874BB', '1700000000'), ('SAVE_A699D3F348D45DAE1F2585A48544925F', '1800000000'), ('SAVE_3E2C057141E59B00936C4AABFC83C6F3', '1750000000')):" + chr(10) +
       "    o = unreal.GameplayStatics.load_game_from_slot(slot, 0)" + chr(10) +
       "    o.set_editor_property('AshZuletzt', z)" + chr(10) +
       "    print('ZULETZT gesetzt', slot[:13], z, unreal.GameplayStatics.save_game_to_slot(o, slot, 0), o.get_editor_property('AshTag'))")
S = [{"op": "wait", "s": 3}, {"op": "size", "v": "1920x1080"}, {"op": "wait", "s": 2}, {"op": "schalter", "v": False},
     {"op": "py", "code": SET}, {"op": "main", "fn": "WorldsAuf"}, {"op": "wait", "s": 3}, {"op": "var", "cls": W, "name": "Recs"},
     {"op": "shot", "name": "ed43_6_liste"}, {"op": "wait", "s": 1}, {"op": "ende"}]
json.dump({"bps": [], "schritte": S, "vorher": [{"art": "kopie", "von": QA + "/ed40_daten", "dateien": fs}]}, open(QA + "/plan.json", "w", encoding="utf-8"), ensure_ascii=False)
