# Aufgabe 1 Testkarte V2: baut die Seite mit Raum-Skizze und Auswahl je Raum aus umzug.json und der Bestandsliste.
# Aufruf: python Tools/testkarte_v2/seite.py   → docs/tests/seiten/testkarte-v2-raeume.html
import json, re, math, collections, pathlib, html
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
    "kleidung": "Spiegel-Ecke mit festem Licht und Kamera-Punkten vorn, seitlich, hinten",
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
# Skizze: Mitte im Kreis, die anderen 14 Räume reihum
svg = ['<svg viewBox="0 0 360 360" role="img" aria-label="Skizze: die Räume im Kreis um die Mitte">']
for i, k in enumerate(keys[1:]):
    w = -math.pi / 2 + i * 2 * math.pi / (len(keys) - 1)
    x, y = 180 + 140 * math.cos(w), 180 + 140 * math.sin(w)
    svg.append(f'<line x1="180" y1="180" x2="{x:.0f}" y2="{y:.0f}" class="weg"/>')
for i, k in enumerate(keys):
    if i == 0: x, y = 180, 180
    else:
        w = -math.pi / 2 + (i - 1) * 2 * math.pi / (len(keys) - 1)
        x, y = 180 + 140 * math.cos(w), 180 + 140 * math.sin(w)
    kurz = raeume[k].replace("frei: ", "").split(",")[0].split(" und ")[0]
    cls = "frei" if k.startswith("frei") else ("mitte" if i == 0 else "raum")
    svg.append(f'<a href="#r-{k}"><g class="{cls}" data-raum="{k}"><rect x="{x-34:.0f}" y="{y-19:.0f}" width="68" height="38" rx="5"/>'
               f'<text x="{x:.0f}" y="{y-3:.0f}" class="n">{i}</text><text x="{x:.0f}" y="{y+11:.0f}">{e(kurz)}</text></g></a>')
svg.append("</svg>")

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
