# ed51 Auftrag 3: Kopfschatten geduckt, Ich-Sicht gegen Dritte Person (Taste V), gleiche Stelle, Blick senkrecht nach unten. Aufruf: python ed51_plan_kopf.py ; dann Tools/ed48_spiel.sh 120 40
import json
S = [{"op": "wait", "s": 1.5}, {"op": "size", "v": "1280x720"}, {"op": "wait", "s": 4}, {"op": "yaw", "v": 0}, {"op": "pitch", "v": -85}, {"op": "wait", "s": 1.5},
     {"op": "taste", "vk": 67}, {"op": "wait", "s": 5}, {"op": "duck"}, {"op": "shot", "name": "ed51_vgl_ich_oben"}, {"op": "wait", "s": 2},
     {"op": "taste", "vk": 86}, {"op": "wait", "s": 5}, {"op": "duck"}, {"op": "shot", "name": "ed51_vgl_dritte_oben"}, {"op": "wait", "s": 2}, {"op": "ende"}]
json.dump({"schritte": S}, open("H:/ASH/Saved/qa/hm/ed48_plan.json", "w"))
