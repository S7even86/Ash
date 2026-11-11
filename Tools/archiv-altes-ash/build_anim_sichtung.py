"""Baut die Seite „Ash Animations-Sichtung“ aus Ash/Saved/anim_inventory/sichtung.json (Tools/anim_sichtung.py).
Aufruf: python Tools/build_anim_sichtung.py <ziel.html>. Urteile liegen im Artifact-Speicher (Sammlungen urteile, topf)."""
import json
import sys

data = json.load(open("G:/Game/Ash/Saved/anim_inventory/sichtung.json", encoding="utf-8"))
tpl = open("G:/Game/Tools/anim_sichtung_template.html", encoding="utf-8").read()
open(sys.argv[1], "w", encoding="utf-8").write(tpl.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)))
print("geschrieben", sys.argv[1], len(data["places"]), "Plätze", len(data["rest"]), "Topf-Gruppen")
