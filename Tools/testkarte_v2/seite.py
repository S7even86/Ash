# Aufgabe 1 Testkarte V2: baut die Seite mit Raum-Skizze und Auswahl je Raum aus umzug.json und der Bestandsliste.
# Aufruf: python Tools/testkarte_v2/seite.py   → docs/tests/seiten/testkarte-v2-raeume.html
import json, re, collections, pathlib, html
hier = pathlib.Path(__file__).parent
bestand = json.loads((hier / "bestand_2026-10-28.json").read_text(encoding="utf-8"))
umzug = json.loads((hier / "umzug.json").read_text(encoding="utf-8"))
regeln = [(re.compile(m), r, n) for m, r, n in umzug["regeln"]]
raeume = umzug["raeume"]

herkunft = collections.defaultdict(collections.Counter)   # Raum → alter Ordner → Zahl
hinweise = collections.defaultdict(list)
teile = collections.defaultdict(list)                     # für weg/klaeren die einzelnen Teile
for ordner, liste in bestand["ordner"].items():
    for zeile in liste:
        name = zeile.split(" | ")[0]
        m, raum, notiz = next(x for x in regeln if x[0].search(f"{ordner}/{name}"))
        herkunft[raum][ordner if ordner != "None" else "ohne Ordner"] += 1
        if notiz and notiz not in hinweise[raum]: hinweise[raum].append(notiz)
        teile[raum].append((name, ordner, zeile.split(" | ")[2]))

neu = {  # was V2 zusätzlich neu bekommt (aus dem Entwurf)
    "mitte": "2 Startpunkte, Wegweiser zu allen Räumen, Kiste Startausrüstung",
    "kleidung": "je Rüstungsset ein Kleiderständer mit der Rüstung, davor je eine Kiste mit genau dieser Rüstung (dein Wunsch 28.10.); Spiegel-Ecke mit festem Licht und Kamera-Punkten vorn, seitlich, hinten",
    "waffen": "Tische nach Halter-Ort (Hüfte, Rücken, Hand)",
    "kampf": "Deckung im Raum; Wolfsfeld und lange Kampfstrecke draußen dahinter",
    "bauen": "große ebene Fläche, Fahne",
    "essen": "Ställe und Platz für Tiere (Kapitel 14)",
    "wasser": "Becken mit flachen Ausstiegen an allen Seiten",
    "bewegung": "Zaun 1 m, Mauer 1,5 m, Kante 2 m, Ausdauer-Strecke",
    "schlafen": "Kälte-Feld",
}
e = html.escape
keys = list(raeume)
# Grundriss im Maßstab: 1 Einheit = 1 m, Raster aus umzug.json
gr = umzug["grundriss"]; Z, W = gr["zelle"], gr["weg"]
spalten = 1 + max(c for c, _ in gr["lage"].values()); zeilen_n = 1 + max(r for _, r in gr["lage"].values())
oben = max(h for *_, h in gr["draussen"]) + W          # Platz für die Flächen draußen im Norden
breite, hoehe = spalten * Z + (spalten + 1) * W, oben + zeilen_n * Z + (zeilen_n + 1) * W + 14
ecke = lambda c, r: (W + c * (Z + W), oben + W + r * (Z + W))
svg = [f'<svg viewBox="0 0 {breite} {hoehe}" role="img" aria-label="Grundriss der Testkarte V2, Norden oben, Maßstab in Metern">',
       f'<rect x="0" y="{oben}" width="{breite}" height="{hoehe - oben - 14}" class="boden"/>']
for k, ziel, b, h in gr["draussen"]:
    x, y = ecke(*gr["lage"][k])
    svg.append(f'<rect x="{x}" y="{y - W - h}" width="{b}" height="{h}" class="draussen"/>'
               f'<text x="{x + b / 2}" y="{y - W - h / 2 + 2}" class="d">{e(ziel)} ↑</text>')
for i, k in enumerate(keys):
    x, y = ecke(*gr["lage"][k])
    kurz = raeume[k].replace("frei: ", "").split(",")[0].split(" und ")[0]
    cls = "frei" if k.startswith("frei") else ("mitte" if k == "mitte" else "raum")
    svg.append(f'<a href="#r-{k}"><g class="{cls}" data-raum="{k}"><rect x="{x}" y="{y}" width="{Z}" height="{Z}" rx="1.5"/>'
               f'<rect x="{x + Z / 2 - 4}" y="{y + Z - 1}" width="8" height="2" class="tor"/>'
               f'<text x="{x + Z / 2}" y="{y + 15}" class="n">{i}</text><text x="{x + Z / 2}" y="{y + 23}">{e(kurz)}</text>'
               f'<text x="{x + Z / 2}" y="{y + 30}" class="m">{Z} × {Z} m</text></g></a>')
by = hoehe - 6
svg.append(f'<line x1="{W}" y1="{by}" x2="{W + 20}" y2="{by}" class="mass"/><text x="{W + 24}" y="{by + 1.5}" class="m links">20 m</text>'
           f'<text x="{breite - W}" y="{by + 1.5}" class="m rechts">gesamt {breite} × {hoehe - oben - 14} m · N ↑</text></svg>')

def knoepfe(key, werte, label):
    b = "".join(f'<button type="button" data-wert="{w}">{t}</button>' for w, t in werte)
    return (f'<div class="urteil" data-key="{key}" role="group" aria-label="{e(label)}">{b}'
            f'<input type="text" placeholder="Notiz" aria-label="Notiz {e(label)}"><span class="stand" aria-live="polite"></span></div>')

wer = [("claude", "Claude: Rohbau"), ("selbst", "ich baue selbst"), ("spaeter", "später")]
karten = []
for i, k in enumerate(keys):
    zeilen = "".join(f"<li>{e(o)}: {n}</li>" for o, n in herkunft[k].most_common())
    inhalt = f"<p><b>Zieht um:</b></p><ul>{zeilen}</ul>" if zeilen else "<p><b>Zieht um:</b> nichts, leerer Bauplatz.</p>"
    if k in neu: inhalt += f"<p><b>Kommt neu dazu:</b> {e(neu[k])}</p>"
    if hinweise[k]: inhalt += f'<p class="mute">{e("; ".join(hinweise[k]))}</p>'
    wahl = "" if k.startswith("frei") else knoepfe("raum_" + k, wer, raeume[k])
    karten.append(f'<section class="punkt" id="r-{k}"><h2><span class="nr">{i}</span> {e(raeume[k])}</h2>{inhalt}{wahl}</section>')

klaer = "".join(f'<section class="punkt"><h2><span class="nr">?</span> {e(n)}</h2><p class="mute">Ort {e(p)} cm, Ordner {e(o)}. {e(next(x[2] for x in regeln if x[0].search(o+"/"+n)))}</p>'
                + knoepfe("teil_" + re.sub(r"\W", "_", n), [("mit", "mitnehmen"), ("weg", "weglassen")], n) + "</section>"
                for n, o, p in teile["klaeren"])
weg = "".join(f"<li>{e(o)}: {n}</li>" for o, n in herkunft["weg"].most_common())

vorlage = (hier / "seite_vorlage.html").read_text(encoding="utf-8")
out = (vorlage.replace("{{SKIZZE}}", "".join(svg)).replace("{{RAEUME}}", "".join(karten))
       .replace("{{KLAEREN}}", klaer).replace("{{WEG}}", weg)
       .replace("{{NEU}}", str(sum(herkunft["neu"].values()))).replace("{{SUMME}}", str(sum(map(len, bestand["ordner"].values())))))
ziel = hier.parents[1] / "docs/tests/seiten/testkarte-v2-raeume.html"
ziel.write_text(out, encoding="utf-8")
print(ziel, len(out))
