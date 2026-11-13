# ED50 Punkt 3: Welt mit Who may join = Nobody ueber den echten Weg anlegen (Neue Welt) und mit echtem Mausklick auf Enter starten; Spur mit allen laufenden Toenen (ed50_spur.py).
import json
QA = "H:/ASH/Saved/qa/hm"
W = "/Game/Ash/UI/Menus/WBP_AshWorlds"; N = "/Game/Ash/UI/Menus/WBP_AshNewWorld"
def klick(feld, seite):
    return {"op": "py", "code": "SEITE=%r; FELD=%r" % (seite, feld) + chr(10) + "exec(open('G:/Game/Tools/ed40_klickcode.py', encoding='utf-8').read())"}
WAHL = ("ws = [x for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.load_asset('%s').generated_class(), False) if x.is_in_viewport() or x.get_parent() is not None]" % W + chr(10) +
        "rs = list(ws[0].get_editor_property('Recs'))" + chr(10) + "print('RECS', [r[:70] for r in rs])" + chr(10) +
        "i = [k for k, r in enumerate(rs) if r.startswith('SAVE_B6FE')][0]" + chr(10) + "ziel = rs[i].split(';')[1]" + chr(10) +
        "for _ in range(len(rs)):" + chr(10) + "    if str(ws[0].get_editor_property('DName').get_text()) == ziel: break" + chr(10) + "    ws[0].call_method('HmSchritt', args=(1,))" + chr(10) +
        "print('gewaehlt', ziel, ws[0].get_editor_property('DName').get_text())")
SPUR = "DAUER=14" + chr(10) + "exec(open('G:/Game/Tools/ed50_spur.py', encoding='utf-8').read())"
CV = lambda v: {"op": "py", "code": "unreal.SystemLibrary.execute_console_command(w, 'net.AllowPIESeamlessTravel %d')" % v}
S = [CV(1), {"op": "wait", "s": 3}, {"op": "schalter", "v": False}, {"op": "size", "v": "1920x1080"}, {"op": "wait", "s": 2},
     {"op": "main", "fn": "WorldsAuf"}, {"op": "wait", "s": 3}, {"op": "seite", "cls": W, "fn": "HmNeuAuf"}, {"op": "wait", "s": 2},
     {"op": "settext", "cls": N, "name": "Eingabe", "text": "Solo Test"}, {"op": "wait", "s": 1},
     {"op": "seite", "cls": N, "fn": "HmWechsel", "args": [2, -1]}, {"op": "seite", "cls": N, "fn": "HmHinein"}, {"op": "wait", "s": 3},
     {"op": "py", "code": WAHL}, {"op": "wait", "s": 1.5}, {"op": "saves"}, {"op": "text", "cls": W, "felder": ["DName", "DZeile", "KnopfEnterText"]}, {"op": "shot", "name": "ed50_3_solo_vorher"}, {"op": "wait", "s": 1},
     {"op": "py", "code": SPUR}, klick("KnopfEnter", W), {"op": "wait", "s": 1.5}, {"op": "shot", "name": "ed50_3_solo_1s"},
     {"op": "wait", "s": 10}, CV(0), {"op": "ende"}]
json.dump({"bps": [], "schritte": S, "reise": True, "vorher": [{"art": "kopie", "von": QA + "/ed49_daten", "dateien": [f for f in __import__("os").listdir(QA + "/ed49_daten") if f.endswith(".sav")]}]}, open(QA + "/plan.json", "w", encoding="utf-8"), ensure_ascii=False)
print("plan geschrieben")
