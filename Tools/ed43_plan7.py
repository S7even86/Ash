# ed43: Plan Aufgabe 7 (Weltwahl mit echtem Namen): Aufruf mit 'ohne' oder 'mit' (Charakter aus ed40_daten)
import json, os, sys
QA = 'H:/ASH/Saved/qa/hm'
W = '/Game/Ash/UI/Menus/WBP_AshWorlds'
mit = sys.argv[1] == 'mit'
allf = os.listdir(QA + '/ed40_daten')
fs = [f for f in allf if f.endswith('.sav') and (f.startswith('SAVE_') or (mit and f.startswith('CHAR_')))] if True else []
fs = [f for f in fs if mit or 'LocalData' not in f]
S = [{'op': 'wait', 's': 3}, {'op': 'size', 'v': '1920x1080'}, {'op': 'wait', 's': 3}, {'op': 'main', 'fn': 'WorldsAuf'}, {'op': 'wait', 's': 3}, {'op': 'text', 'cls': W, 'felder': ['DName', 'KnopfEnterText', 'WLinksLabel', 'WLinks']}, {'op': 'vis', 'cls': W, 'name': 'WLinksLabel'}, {'op': 'shot', 'name': 'ed43_7_' + sys.argv[1]}, {'op': 'wait', 's': 1}, {'op': 'ende'}]
json.dump({'bps': [], 'schritte': S, 'vorher': [{'art': 'kopie', 'von': QA + '/ed40_daten', 'dateien': fs}]}, open(QA + '/plan.json', 'w', encoding='utf-8'), ensure_ascii=False)
