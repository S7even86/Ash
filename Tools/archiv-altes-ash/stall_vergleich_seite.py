# Abnahme-Seite Stall und Zaun (S7even 31.10.): baut docs/tests/seiten/stall-vergleich.html mit eingebetteten Bildern von Tools/stall_vergleich.py.
# Aufruf: python Tools/stall_vergleich_seite.py
import base64
import io
import json

from PIL import Image

D = "G:/Game/Ash/Saved/"
a = json.load(open(D + "stall_vergleich.json", encoding="utf-8"))
GRUPPEN = [("stall", "Stall", "Ein Stall für alle Tiere. Das Tier im Bild zeigt die Größe."), ("zaun", "Zaun fürs Gehege", "Jedes Zaunfeld und das Tor bekommen dieses Modell. Das Schaf zeigt, wie hoch der Zaun mindestens sein muss.")]
NUR = ["anbau_hinten", "anbau_seite", "unterstand", "scheune", "heuschuppen", "vordach", "zaun_windmills", "zaun_farming", "zaun_esrpg1", "zaun_esrpg_holz", "zaun_brushify", "zaun_ast", "zaun_ruin", "zaun_fantasy"]
HINWEIS = {"anbau_hinten": "Meine Empfehlung. Klein und auf drei Seiten aus Brettern, das Holzdach passt zum Bretterzaun. Fertig zusammengesetzt aus den Teilen der Scheune, im Spiel bisher ungetestet.",
           "anbau_seite": "Offenes Dach auf Pfosten, keine Wände. Die Tiere stehen darunter im Freien.",
           "unterstand": "Großes Strohdach, sehr stimmig, aber mehr als 10 m breit. In einem Gehege von 12 × 12 m bliebe kaum Platz.",
           "scheune": "Fertig aus der Windmills-Demo, mit Toren. Das Dach hat Löcher wie auf einem verlassenen Hof, mit 13 m ist sie fast so lang wie ein 12-m-Gehege.",
           "heuschuppen": "Der vorläufige Stall. Offen, mit einer schrägen Rückwand.", "vordach": "Nur ein Holzdach auf Stützen, eher Vordach als Stall.",
           "zaun_windmills": "Meine Empfehlung und schon eingebaut. Hoch genug für alle Tiere, passt zur Scheune und zum Anbau.", "zaun_farming": "Sauberer, niedriger Hofzaun, wirkt ordentlicher als der Rest.",
           "zaun_esrpg1": "Niedrig und grob, ESRPG soll abgebaut werden.", "zaun_esrpg_holz": "Niedrig und grob, ESRPG soll abgebaut werden.", "zaun_brushify": "Spitze Pfähle, eher Wehranlage als Weide.",
           "zaun_ast": "Rohe Äste, nur zwei Querstangen.", "zaun_ruin": "Hoch und dicht, wirkt eher wie eine Palisade.", "zaun_fantasy": "Sehr sparsam, nur 76 Dreiecke, aus der Nähe einfach."}


def bild(sid, s):
    im = Image.open(f"{D}Screenshots/WindowsEditor/stall_{sid}_{s}.png").convert("RGB")
    w, h = im.size
    # oben ist schwarzer Himmel, die Scheune steht von weiter weg
    im = im.crop((int(w * .22), int(h * .22), int(w * .78), int(h * .78))) if sid == "scheune" else im.crop((int(w * .06), int(h * .14), int(w * .94), h))
    b = io.BytesIO()
    im.resize((840, 550)).save(b, "JPEG", quality=76)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


daten = [{"id": g, "name": n, "text": t, "m": [{"id": k, "name": a[k]["name"], "paket": a[k]["paket"], "tier": a[k]["tier"], "masse": a[k]["masse_m"], "dreiecke": a[k]["dreiecke"], "hinweis": HINWEIS.get(k, ""), "a": bild(k, "a"), "b": bild(k, "b")}
                                                 for k in NUR if a[k]["gruppe"] == g]} for g, n, t in GRUPPEN]
html = open("G:/Game/Tools/stall_vergleich_vorlage.html", encoding="utf-8").read().replace("/*DATEN*/[]", json.dumps(daten, ensure_ascii=False, separators=(",", ":")))
open("G:/Game/docs/tests/seiten/stall-vergleich.html", "w", encoding="utf-8").write(html)
print(len(html) // 1024, "KB")
