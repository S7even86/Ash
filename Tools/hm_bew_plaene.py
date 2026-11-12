# Erzeugt die Plan-Dateien plan_bew.json für die Bewegungs-Läufe (vorn, seitlich, ich). Aufruf: python hm_bew_plaene.py <vorn|seitlich|ich>
import json
import sys

art = sys.argv[1]
S = []
n = {}


def shot(k):
    n[k] = n.get(k, 0)
    S.append({"op": "shot", "name": f"ed12_spiel_{k}_{art}_{n[k]}"})
    n[k] += 1
    S.append({"op": "wait", "s": 1})


S += [{"op": "wait", "s": 2}] + ([] if art == "ichstd" else [{"op": "fn", "komp": "", "name": "Set ViewMode", "args": [art == "ich", True]}]) + [{"op": "wait", "s": 1.5},
      {"op": "var", "komp": "CharMoveComp", "name": "max_walk_speed"}]
if art not in ("ich", "ichstd"):
    S.append({"op": "kam", "winkel": 0 if art == "vorn" else 90, "dist": 120, "dz": 10, "fov": 38, "bone": "head"})
    S.append({"op": "wait", "s": 1})
shot("stand"); shot("stand")
S.append({"op": "bewegung", "vor": 0.4}); S.append({"op": "wait", "s": 1.5}); shot("gehen"); shot("gehen"); shot("gehen")
S.append({"op": "bewegung", "vor": 1}); S.append({"op": "wait", "s": 1.5}); shot("laufen"); shot("laufen"); shot("laufen")
S.append({"op": "stopp"}); S.append({"op": "wait", "s": 1})
S.append({"op": "bewegung", "gier": 120}); S.append({"op": "wait", "s": 0.5}); shot("drehen"); shot("drehen"); S.append({"op": "stopp"})
for yaw, pitch in ((60, 0), (-60, 0), (0, 50), (0, -50)):
    S.append({"op": "blick", "yaw": yaw, "pitch": pitch, "rel": True}); S.append({"op": "wait", "s": 1}); shot("blick")
if art in ("ich", "ichstd"):
    S.append({"op": "blick", "yaw": 0, "pitch": -70, "rel": True}); S.append({"op": "wait", "s": 1}); shot("blick")
    S.append({"op": "bewegung", "vor": 0.4}); S.append({"op": "wait", "s": 1}); shot("blick"); S.append({"op": "stopp"})
S.append({"op": "ende"})
json.dump({"schritte": S}, open("H:/ASH/Saved/qa/hm/plan_bew.json", "w"))
print(len(S), "Schritte")
