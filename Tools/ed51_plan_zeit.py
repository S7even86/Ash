# ed51: Weltzeile und Detail mit Spielzeit (Spielzeit der Test-Kopien im Play gesetzt: A699 = 12 h 5 min, BED8 = 5 min). Aufruf: python ed51_plan_zeit.py ; dann Tools/ed49_play.sh 120
import json, os
QA = "H:/ASH/Saved/qa/hm"
fs = [f for f in os.listdir(QA + "/ed51_daten") if f.endswith(".sav")]
W = "/Game/Ash/UI/Menus/WBP_AshWorlds"
SETZ = ("w_ = [x for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.load_asset('%s').generated_class(), False)]" % W + chr(10) + "print('HmDauer 43500 =', w_[0].call_method('HmDauer', args=(43500.0,)) if w_ else 'keine Seite')" )
WAHL = ("ws = [x for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.load_asset('%s').generated_class(), False) if x.is_in_viewport() or x.get_parent() is not None]" % W + chr(10) +
        "rs = list(ws[0].get_editor_property('Recs'))" + chr(10) + "print('Recs', [r[:140] for r in rs])")
S = [{"op": "wait", "s": 3}, {"op": "schalter", "v": False}, {"op": "size", "v": "1920x1080"}, {"op": "wait", "s": 2}, {"op": "main", "fn": "WorldsAuf"}, {"op": "wait", "s": 3}, {"op": "py", "code": SETZ}, {"op": "py", "code": WAHL},
     {"op": "text", "cls": W, "felder": ["DName", "DZeile", "WSpielzeit"]}, {"op": "shot", "name": "ed51_worlds_1"}, {"op": "wait", "s": 4},
     {"op": "ende"}]
json.dump({"bps": [], "schritte": S, "reise": True, "vorher": [{"art": "kopie", "von": QA + "/ed51_daten", "dateien": fs}]}, open(QA + "/plan.json", "w", encoding="utf-8"), ensure_ascii=False)
