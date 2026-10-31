# Abnahme-Seite Ställe, Zäune, Tore, Tröge (S7even 31.10.): baut docs/tests/seiten/stall-vergleich.html mit eingebetteten Bildern von Tools/stall_vergleich.py.
# Aufruf: python Tools/stall_vergleich_seite.py
import base64
import io
import json

from PIL import Image

D = "G:/Game/Ash/Saved/"
a = json.load(open(D + "stall_vergleich.json", encoding="utf-8"))
GRUPPEN = [("stall", "Ställe und Scheunen", "Die Tiere rechts im Bild zeigen die Größe."), ("zaun", "Zäune fürs Gehege", "Das Schaf zeigt, wie hoch ein Zaun mindestens sein muss."),
           ("tor", "Tore", "Nur ESRPG hat in den Ash-Paketen fertige Tore. Im Lager gibt es weitere bei Medieval Village."), ("trog", "Tröge", "Der Trog ist die Stelle, an der gefüttert wird und Eier und Wolle landen.")]
WEG = {"holzkaefig", "zaun_rough"}  # Hängekäfig und loser Astschnitt: kein Stall und kein Zaun
HINWEIS = {"huhn_esrpg": "Farbiges, flächiges Dach, wirkt gröber als die Tiere. Hat eine Paarungs-Animation.", "schwein_esrpg": "Rotes Tuch und flächiges Dach, wirkt gröber als die Tiere. Hat eine Paarungs-Animation.",
           "scheune": "Fertig aus der Windmills-Demo, mit Toren, Heu und Zaun. Das Dach hat Löcher wie auf einem verlassenen Hof.", "heuschuppen": "Offener Unterstand mit einer schrägen Rückwand, kein geschlossener Stall.",
           "zaun_windmills": "Passt zur Scheune und ist hoch genug für alle Tiere.", "zaun_esrpg1": "Niedrig, ein Schaf käme optisch darüber.", "zaun_esrpg3": "Niedrig, ein Schaf käme optisch darüber.", "zaun_esrpg_holz": "Niedrig, aber der ESRPG-Bau kennt ihn schon.",
           "zaun_fantasy": "Sehr sparsam, nur 76 Dreiecke.", "zaun_ast": "Rohe Äste, nur zwei Querstangen.", "zaun_ruin": "Hoch und dicht, wirkt eher wie eine Palisade.", "zaun_brushify": "Spitze Pfähle, eher Wehranlage als Weide.",
           "tor_1": "Rote Platte im Rahmen, müsste umgefärbt werden.", "tor_2": "Blaue Platte im Rahmen, müsste umgefärbt werden.", "trog_huhn": "Hängender Futterspender mit 1,75 m, grob wie der Stall.", "trog_schwein": "Schale mit Grünzeug, grob wie der Stall.", "trog_alt": "Fotogescanntes Holz, passt zu allen Tieren außer Küken."}


def bild(sid, s):
    im = Image.open(f"{D}Screenshots/WindowsEditor/stall_{sid}_{s}.png").convert("RGB")
    w, h = im.size
    # oben ist schwarzer Himmel, die Scheune steht von weiter weg
    im = im.crop((int(w * .22), int(h * .22), int(w * .78), int(h * .78))) if sid == "scheune" else im.crop((int(w * .06), int(h * .14), int(w * .94), h))
    b = io.BytesIO()
    im.resize((520, 340)).save(b, "JPEG", quality=72)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


daten = [{"id": g, "name": n, "text": t, "m": [{"id": k, "name": v["name"], "paket": v["paket"], "tier": v["tier"], "masse": v["masse_m"], "dreiecke": v["dreiecke"], "hinweis": HINWEIS.get(k, ""), "a": bild(k, "a"), "b": bild(k, "b")}
                                                 for k, v in a.items() if v["gruppe"] == g and k not in WEG]} for g, n, t in GRUPPEN]
html = open("G:/Game/Tools/stall_vergleich_vorlage.html", encoding="utf-8").read().replace("/*DATEN*/[]", json.dumps(daten, ensure_ascii=False, separators=(",", ":")))
open("G:/Game/docs/tests/seiten/stall-vergleich.html", "w", encoding="utf-8").write(html)
print(len(html) // 1024, "KB")
