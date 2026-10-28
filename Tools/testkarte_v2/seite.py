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
# Dorf-Grundriss im Maßstab: 1 Einheit = 1 m, Formen aus umzug.json
gr = umzug["grundriss"]
def eckpunkte(f):
    if f["form"] == "kreis": return [(f["x"] + s * f["r"], f["y"] + t * f["r"]) for s in (-1, 1) for t in (-1, 1)]
    if f["form"] == "poly": return [tuple(p) for p in f["punkte"]]
    w = max(f["b"], f["h"]) / 2 * 1.1
    return [(f["x"] + s * w, f["y"] + t * w) for s in (-1, 1) for t in (-1, 1)]
def form(f, cls=""):
    if f["form"] == "kreis": return f'<circle cx="{f["x"]}" cy="{f["y"]}" r="{f["r"]}" class="{cls}"/>'
    if f["form"] == "poly": return f'<polygon points="{" ".join(f"{x},{y}" for x, y in f["punkte"])}" class="{cls}"/>'
    return (f'<rect x="{f["x"] - f["b"] / 2}" y="{f["y"] - f["h"] / 2}" width="{f["b"]}" height="{f["h"]}" rx="1.5" '
            f'transform="rotate({f["dreh"]} {f["x"]} {f["y"]})" class="{cls}"/>')
def gasse(p):  # weiche Kurve durch die Punkte
    d = f"M{p[0][0]},{p[0][1]}"
    for i in range(1, len(p) - 1):
        mx, my = (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2
        d += f" Q{p[i][0]},{p[i][1]} {mx},{my}"
    return d + f" L{p[-1][0]},{p[-1][1]}"
alle = [pt for f in list(gr["raeume"].values()) + gr["beiwerk"] for pt in eckpunkte(f)]
x0, y0 = min(x for x, _ in alle) - 6, min(y for _, y in alle) - 6
x1, y1 = max(x for x, _ in alle) + 6, max(y for _, y in alle) + 14
svg = [f'<svg viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}" role="img" aria-label="Dorf-Grundriss der Testkarte V2, Norden oben, Maßstab in Metern">',
       f'<rect x="{x0:.0f}" y="{y0:.0f}" width="{x1 - x0:.0f}" height="{y1 - y0:.0f}" class="boden"/>']
svg += [f'<path d="{gasse(g)}" class="gasse"/>' for g in gr["gassen"]]
svg += [f'<rect x="{t["x"] - t["b"] / 2}" y="{t["y"] - t["h"] / 2}" width="{t["b"]}" height="{t["h"]}" class="strasse {t["art"]}"/>' for t in gr.get("strassen", [])]
for i, k in enumerate(keys):
    f = gr["raeume"][k]
    kurz = raeume[k].replace("frei: ", "").split(",")[0].split(" und ")[0]
    cls = "frei" if k.startswith("frei") else ("mitte" if k == "mitte" else "raum")
    unter = f["info"] if k.startswith("frei") or k == "mitte" else f'{f["info"]}'
    svg.append(f'<a href="#r-{k}"><g class="{cls}" data-raum="{k}">{form(f, "flaeche " + f.get("art", ""))}'
               f'<text x="{f["x"]}" y="{f["y"] - 2}" class="n">{i}</text><text x="{f["x"]}" y="{f["y"] + 5}">{e(kurz)}</text>'
               f'<text x="{f["x"]}" y="{f["y"] + 10}" class="m">{e(unter)}</text></g></a>')
    if k != "mitte":   # Zaun um den Hof, Tor (6 m) zur nächsten Straße
        svg.append(form(f, "zaun"))
        hb, hh = (f["r"], f["r"]) if f["form"] == "kreis" else (f["b"] / 2, f["h"] / 2)
        ty = f["y"] + (hh if f.get("tor") == "s" else -hh)
        svg.append(f'<rect x="{f["x"] - 3}" y="{ty - 1}" width="6" height="2" class="tor"/>')
for f in gr["beiwerk"]:
    svg.append(form(f, "draussen" if f.get("draussen") else "beiwerk") + f'<text x="{f["x"]}" y="{f["y"] + 1.5}" class="d">{e(f["info"])}</text>')
for h in gr.get("haeuser", []):
    svg.append(form(h, "haus") + f'<text x="{h["x"]}" y="{h["y"] + 1.3}" class="h">{e(h["info"])}</text>')
by = y1 - 6
svg.append(f'<line x1="{x0 + 6:.0f}" y1="{by:.0f}" x2="{x0 + 26:.0f}" y2="{by:.0f}" class="mass"/><text x="{x0 + 29:.0f}" y="{by + 1.5:.0f}" class="m links">20 m</text>'
           f'<text x="{x1 - 6:.0f}" y="{by + 1.5:.0f}" class="m rechts">Norden ↑ · etwa {x1 - x0 - 12:.0f} × {y1 - y0 - 20:.0f} m</text></svg>')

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
