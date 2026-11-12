# Plan fuer Beleg-Bilder Spielfigur (ed18): python ed18_plan.py <praefix>
import json, sys
p = sys.argv[1]
S = [{"op": "wait", "s": 2}, {"op": "fn", "komp": "", "name": "Set ViewMode", "args": [False, True]}, {"op": "wait", "s": 1.5}, {"op": "groom"}]
for w, n in ((0, "vorn"), (90, "seite")):
    S += [{"op": "kam", "winkel": w, "dist": 110, "dz": 12, "fov": 28, "bone": "head"}, {"op": "wait", "s": 1.5}, {"op": "shot", "name": f"ed18_{p}_{n}"}, {"op": "wait", "s": 1.5}]
S.append({"op": "ende"})
json.dump({"schritte": S}, open("H:/ASH/Saved/qa/hm/plan_bew.json", "w"))
