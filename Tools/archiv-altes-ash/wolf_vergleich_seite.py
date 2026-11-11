# Handtest-Seite zum Wolf-Vergleich (S7even 30.10.): baut docs/tests/seiten/wolf-vergleich-handtest.html mit eingebetteten Bildern (data-URI, siehe artifact-page-lessons).
# Bilder von Tools/wolf_vergleich.py, Aufruf danach: python Tools/wolf_vergleich_seite.py
import base64
import io
import json

from PIL import Image

D = "G:/AshLager/AshLager/Saved/"
a = json.load(open(D + "wolf_vergleich.json", encoding="utf-8"))
WOELFE = ["animx_ohne_fell", "animx_fell", "forest", "rog"]
NAME = {"animx_ohne_fell": "AnimX ohne Fell", "animx_fell": "AnimX mit Fell", "forest": "Forest / Animal Variety", "rog": "ROG Creatures"}
INFO = {"animx_ohne_fell": "Etwa 18.000 Ecken, 3 LOD-Stufen, Lizenz offen", "animx_fell": "Etwa 487.000 Ecken, 6 LOD-Stufen, Lizenz offen",
        "forest": "Der Wolf, der schon in Ash ist. Etwa 6.200 Ecken, 4 LOD-Stufen, in deiner Fab-Bibliothek", "rog": "Etwa 16.000 Ecken, 4 LOD-Stufen, Lizenz offen"}
HAND = [("stehen", "Stehen"), ("gehen", "Gehen"), ("rennen", "Rennen"), ("angriff", "Angriff"), ("treffer", "Treffer"), ("tod", "Tod")]


def bild(w, h):
    im = Image.open(f"{D}Screenshots/WindowsEditor/wolf_{w}_{h}.png").convert("RGB").crop((170, 120, 730, 570)).resize((420, 338))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=72)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


daten = {"woelfe": [{"id": w, "name": NAME[w], "info": INFO[w], "clips": a[w]["clips_gesamt"]} for w in WOELFE],
         "hand": [{"id": h, "name": n, "bilder": {w: {"src": bild(w, h), "clip": a[w]["handlung"][h]["clip"], "sek": a[w]["handlung"][h]["sek"]} for w in WOELFE}} for h, n in HAND]}
html = open("G:/Game/Tools/wolf_vergleich_vorlage.html", encoding="utf-8").read().replace("/*DATEN*/{}", json.dumps(daten, ensure_ascii=False, separators=(",", ":")))
open("G:/Game/docs/tests/seiten/wolf-vergleich-handtest.html", "w", encoding="utf-8").write(html)
print(len(html) // 1024, "KB")
