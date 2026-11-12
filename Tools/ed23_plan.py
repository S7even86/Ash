# Plan fuer ed23: Koop-Lager mit eigenem Pod. Aufruf: python Tools/ed23_plan.py a|b   (a = Code im Spielstand, b = ohne)
import json, sys
QA = "H:/ASH/Saved/qa/hm"
w = lambda s: {"op": "wait", "s": s}
n = sys.argv[1]
st = [w(3), {"op": "size", "v": "1920x1080"}, w(3), {"op": "main", "fn": "KoopAuf"}, w(3),
      {"op": "seite", "cls": "/Game/Ash/UI/Menus/WBP_AshCoop", "fn": "HmSitzungStart", "args": ["Test World", 4, 1]}, w(10),
      {"op": "augen"}, {"op": "shot", "name": f"ed23_{n}_lager"}, w(3),
      {"op": "hals", "ziel": "lager", "pod": 0, "winkel": 0, "dist": 120, "fov": 40, "dz": 8}, w(3), {"op": "shot", "name": f"ed23_{n}_nah"}, w(3),
      {"op": "ende"}]
BPS = ["/Game/Ash/Core/BP_LobbyPod", "/Game/Ash/Core/Components/BPC_LobbyComponent", "/Game/Ash/UI/Menus/WBP_AshCoop", "/Game/Ash/UI/Menus/WBP_AshLager"]
json.dump({"schritte": st, "bps": BPS, "karte_dirty_ok": True}, open(f"{QA}/plan.json", "w"), ensure_ascii=False)
print("ok", n)
