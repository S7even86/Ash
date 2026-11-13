# ed40: Plan Welt mit „Who may join: Nobody“ über den ECHTEN Klickweg (Mausklick auf Enter), mit Spur (Ton, Ladebild, Zähler). Daten: Kopie aus ed49_daten (Welt A699… (dasds) wird im Test-Ordner auf Wer=0 gesetzt; nur Kopie, S7evens Ordner bleibt).
# Aufruf: python ed40_plan_welt.py [dauer_s]
import json, os, sys
QA = "H:/ASH/Saved/qa/hm"
dauer = float(sys.argv[1]) if len(sys.argv) > 1 else 12
fs = [f for f in os.listdir(QA + "/ed49_daten") if f.endswith(".sav")]
W = "/Game/Ash/UI/Menus/WBP_AshWorlds"
def klick(feld, seite):
    return {"op": "py", "code": "SEITE=%r; FELD=%r" % (seite, feld) + chr(10) + "exec(open('G:/Game/Tools/ed40_klickcode.py', encoding='utf-8').read())"}
WAHL = ("ws = [x for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.load_asset('%s').generated_class(), False) if x.is_in_viewport() or x.get_parent() is not None]" % W + chr(10) +
        "rs = list(ws[0].get_editor_property('Recs'))" + chr(10) +
        "i = [k for k, r in enumerate(rs) if r.startswith('SAVE_A699')][0]" + chr(10) +
        "p_ = rs[i].split(';')" + chr(10) + "p_[5] = '0'" + chr(10) + "ws[0].call_method('HmTest', args=(';'.join(p_),))" + chr(10) + "print('Welt dasds als Nobody gesetzt (nur Zeile im Speicher):', ';'.join(p_)[:120])")
SPUR = "DAUER=%s" % dauer + chr(10) + "exec(open('G:/Game/Tools/ed50_spur.py', encoding='utf-8').read())"
NOBODY_ALT = ("o = unreal.GameplayStatics.load_game_from_slot('SAVE_A699D3F348D45DAE1F2585A48544925F', 0)" + chr(10) + "o.set_editor_property('AshWerDarf', 0)" + chr(10) +
          "print('Welt auf Nobody', unreal.GameplayStatics.save_game_to_slot(o, 'SAVE_A699D3F348D45DAE1F2585A48544925F', 0), o.get_editor_property('AshWerDarf'))")
NAHTLOS = sys.argv[2] == "nahtlos" if len(sys.argv) > 2 else False   # nur Test im Speicher: im PIE ist nahtlose Reise aus (Log: net.AllowPIESeamlessTravel), wie im echten Spiel einschalten; am Ende zurück auf 0
CV = lambda v: {"op": "py", "code": "unreal.SystemLibrary.execute_console_command(w, 'net.AllowPIESeamlessTravel %d')" % v + chr(10) + "print('net.AllowPIESeamlessTravel', %d)" % v}
S = ([CV(1)] if NAHTLOS else []) + [{"op": "wait", "s": 3}, {"op": "schalter", "v": False}, {"op": "size", "v": "1920x1080"}, {"op": "wait", "s": 2},
     {"op": "main", "fn": "WorldsAuf"}, {"op": "wait", "s": 3}, {"op": "py", "code": WAHL}, {"op": "wait", "s": 1},
     {"op": "text", "cls": W, "felder": ["DName", "DZeile", "KnopfEnterText"]},
     {"op": "shot", "name": "ed50_3_welt_vorher"}, {"op": "wait", "s": 2},
     {"op": "py", "code": SPUR}, klick("KnopfEnter", W), {"op": "wait", "s": 1.5}, {"op": "shot", "name": "ed50_3_welt_1s"},
     {"op": "wait", "s": 3}, {"op": "shot", "name": "ed50_3_welt_4s"}, {"op": "wait", "s": dauer - 5},
     {"op": "schalter", "v": False}] + ([CV(0)] if NAHTLOS else []) + [{"op": "ende"}]
json.dump({"bps": [], "schritte": S, "reise": True, "vorher": [{"art": "kopie", "von": QA + "/ed49_daten", "dateien": fs}]}, open(QA + "/plan.json", "w", encoding="utf-8"), ensure_ascii=False)
print("plan geschrieben, Dauer", dauer)
