# ed31 (12.11.): Plan-Dateien fuer die Bilder vorher/nachher der Bedienungs-Befunde C4, C5, C8 (Inventar, Aufnahme-Meldung) und C2 (Lager).
# Aufruf: python Tools/ed31_plan.py spiel|lager <vor|nach>
#   spiel -> danach: bash Tools/ed19_play.sh 400   (Bilder H:/ASH/Saved/qa/hm/ed31_<vor|nach>_spiel.png, _inventar.png)
#   lager -> danach: bash Tools/hm_play.sh 400     (Bild H:/ASH/Saved/qa/hm/ed31_<vor|nach>_lager.png)
import json
import sys

Q = "H:/ASH/Saved/qa/hm"
W = lambda s: {"op": "wait", "s": s}
modus, p = sys.argv[1], sys.argv[2]
if modus == "spiel":
    st = [W(3), {"op": "geben", "id": "Ash_Cloth_Linen_Feet"}, W(1.2), {"op": "shot", "name": f"ed31_{p}_spiel"}, W(1),
          {"op": "taste", "key": "Tab"}, W(6), {"op": "shot", "name": f"ed31_{p}_inventar"}, W(1.5), {"op": "ende"}]
    json.dump({"schritte": st}, open(Q + "/plan_ed19.json", "w", encoding="utf-8"))
else:
    CH = "/Game/Ash/UI/Menus/WBP_AshCoop"
    BPS = ["/Game/Ash/UI/Menus/WBP_AshMainMenu", "/Game/Ash/UI/Menus/WBP_AshCoop", "/Game/Ash/UI/Menus/WBP_AshLager"]
    st = [W(3), {"op": "size", "v": "1920x1080"}, W(3), {"op": "main", "fn": "KoopAuf"}, W(3),
          {"op": "seite", "cls": CH, "fn": "HmSitzungStart", "args": ["Test World", 4, 1]}, W(8),
          {"op": "shot", "name": f"ed31_{p}_lager"}, W(3), {"op": "schalter", "v": False}, {"op": "ende"}]
    json.dump({"bps": BPS, "karte_dirty_ok": True, "schritte": st}, open(Q + "/plan.json", "w", encoding="utf-8"))
print("ok", modus, p)
