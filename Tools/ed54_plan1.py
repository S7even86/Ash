import json
NW = "/Game/Ash/UI/Menus/WBP_AshNewWorld"; WO = "/Game/Ash/UI/Menus/WBP_AshWorlds"; CP = "/Game/Ash/UI/Menus/WBP_AshCoop"
F = ["Z2Wert", "DGross", "WALabel", "WBLabel"]
SLOTS = """import glob, os
for f in sorted(glob.glob('H:/ASH/Saved/SaveGames/SAVE_*.sav')):
    k = os.path.basename(f)[:-4]
    o = unreal.GameplayStatics.load_game_from_slot(k, 0)
    try: print('slot', k, 'Wer=', o.get_editor_property('AshWerDarf'), 'Reise=', o.get_editor_property('AshReiseStufe'))
    except Exception as e: print('slot', k, 'kein ServerData')
"""
COOPFIND = """pc = unreal.GameplayStatics.get_player_controller(w, 0)
gi = unreal.GameplayStatics.get_game_instance(w)
seen = set()
def kv(x):
    try:
        k = getattr(x, 'key', None); d = getattr(x, 'data', None)
        return str(k) + '=' + str(getattr(d, 'value', d))[:40] + ' ' + str([a for a in dir(d) if not a.startswith('_') and 'str' in a.lower()][:4])
    except Exception as e: return 'ERR ' + str(e)[:50]
for outer in (pc, w, gi):
    for i in range(30):
        o = unreal.find_object(outer, 'WBP_AshCoop_C_%d' % i)
        if o is not None and len(o.get_editor_property('Extra')) > 0 and o.get_path_name() not in seen:
            seen.add(o.get_path_name())
            print(o.get_name(), 'HmWer', o.get_editor_property('HmWer'), 'FreundeNur', o.get_editor_property('FreundeNur'), 'ExtraAnzahl', len(o.get_editor_property('Extra')))
if not seen: print('kein Coop-Widget mit Extra gefunden')
"""
def neu(name, wer_schritte):
    r = [{"op": "seite", "cls": WO, "fn": "HmNeuAuf"}, {"op": "wait", "s": 2}, {"op": "settext", "cls": NW, "name": "Eingabe", "text": name}, {"op": "wait", "s": 1}]
    r += [{"op": "seite", "cls": NW, "fn": "HmWechsel", "args": [2, 1]} for _ in range(wer_schritte)]
    r += [{"op": "var", "cls": NW, "name": "Wer"}, {"op": "seite", "cls": NW, "fn": "HmHinein"}, {"op": "wait", "s": 3}]
    return r
import sys
V = sys.argv[1] if len(sys.argv) > 1 else "C"
S = [{"op": "wait", "s": 3}, {"op": "size", "v": "1920x1080"}, {"op": "wait", "s": 3}, {"op": "main", "fn": "WorldsAuf"}, {"op": "wait", "s": 2}]
S += neu("ED54 " + ("Code" if V == "C" else "Friends"), 1 if V == "C" else 0)
S += [{"op": "py", "code": SLOTS}, {"op": "seite", "cls": WO, "fn": "HmAktion"}, {"op": "wait", "s": 0.1}, {"op": "py", "code": COOPFIND}, {"op": "wait", "s": 3}]
json.dump({"bps": [NW, WO, CP, "/Game/Ash/UI/Menus/WBP_AshSaveRow", "/Game/Ash/UI/Menus/WBP_AshLager"], "schritte": S}, open("H:/ASH/Saved/qa/hm/plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(S))
