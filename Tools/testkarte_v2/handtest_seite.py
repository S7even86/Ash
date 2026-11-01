# Testkarte V2: Handtest-Liste (Markdown) und Handtest-Seite mit Urteils-Knöpfen (passt / falsch / später, Speicher „handtest“)
# aus einer Punkte-Liste. Vorlage für Aussehen und Speichern: docs/tests/seiten/text-schrift-handtest.html.
# Bilder je Punkt (fürs Handy): Ash/Saved/Screenshots/WindowsEditor/HT_<nr>.png, Editor-Kamera am 29.10. auf V2 aufgenommen.
# Aufruf: python Tools/testkarte_v2/handtest_seite.py  → docs/tests/2026-10-29-testkarte-v2-handtest.md, docs/tests/seiten/testkarte-v2-handtest.html
import html, pathlib, re, io, base64
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[2]
VORWORT = ("Karte L_AshTests_V2 (Ash/Dev/Maps) öffnen, Play mit 2 Spielern als Listen Server. Das Dorf ist nach dem Grundriss vom 28.10. umgebaut: "
           "Marktplatz in der Mitte, zwei gepflasterte Hauptstraßen, umzäunte Höfe mit Tor. Häuser und Zäune sind noch Platzhalter, "
           "die echten Modelle kommen nach der Wahl auf der Dorf-Sichtungskarte im Lager. Bei „falsch“ bitte kurz notieren, was nicht stimmt.")
PUNKTE = [  # (Ort, So geht's, Erwartet)
    ("Marktplatz", "Play starten, beide Spieler umsehen", "Beide stehen auf dem Pflaster am Marktplatz, Himmel bei Tag, Boden und Pflaster flackern nicht"),
    ("Hauptstraßen", "Einmal die Straße Nord–Süd und einmal West–Ost ablaufen", "Pflaster ohne Löcher und Kanten zum Stolpern, die Erdgassen zwischen den Höfen sind als Wege erkennbar"),
    ("Höfe", "An drei Höfen ins Tor und wieder hinaus gehen, einmal gegen einen Zaun laufen", "Tore sind frei, Zäune halten auf, jedes Raumschild ist von der Straße aus lesbar"),
    ("1 Kleidung", "Vor die sieben Holzpuppen stellen, eine Kiste davor öffnen und ein Teil anziehen", "Jede Puppe trägt ihr Set (Leinen, Wolle, Leder, Schurke, Kette, Paladin, Bürger), die Kiste davor enthält genau dieses Set, Anziehen geht"),
    ("1 Kleidung, Spiegel-Ecke", "Im Outliner V2_Kleidung_Kamera_vorn, _seitlich, _hinten mit Rechtsklick › Pilot ansehen, die Figur auf das Holzpodest stellen", "Die drei Kameras zeigen die Figur von vorn, von der Seite und von hinten, gut beleuchtet"),
    ("1 Kleidung, Ecke am Haus", "Alte Kleidungskiste neben dem Schneiderhaus öffnen", "Kiste mit den bisherigen Test-Kleidungsteilen ist da"),
    ("2 Waffen", "Waffen und Werkzeuge von den Tischen aufheben, im Schießstand auf die Scheiben bei 10, 20 und 27 m schießen", "Alles lässt sich aufheben, Pfeile treffen und bleiben stecken"),
    ("2 Waffen, Tor zur Test-Figur", "Durch das Tor der Test-Figur gehen", "Die Karte lädt neu, die Test-Figur mit den Schwert-Sätzen startet, das Schwert liegt in der Schnellleiste"),
    ("3 Kampf", "In die Arena gehen", "Banditen und Puppen erscheinen erst in Spielernähe, Banditen greifen an, eigene Treffer machen Schaden"),
    ("Kampfstrecke und Wolfsfeld", "Durch das Nordtor zur Kampfstrecke und weiter zum Wolfsfeld", "Banditen an der Strecke, Wölfe im Wolfsfeld, beide erscheinen erst in Spielernähe"),
    ("4 Rohstoffe", "Einen Baum fällen, Kräuter und Beeren sammeln, Kupfer abbauen, einen Kadaver zerlegen", "Baum, Kräuter, Beeren, Kupfer und Kadaver geben ihre Rohstoffe, der Waldboden sieht nach Wald aus"),
    ("5 Herstellen", "An Werkbank und Schmiede (Schmelzofen, Amboss, Schleifstein) je ein Teil herstellen, Roh-Kisten öffnen", "Stationen funktionieren, Kisten sind gefüllt"),
    ("6 Bauen", "Aus den Bau-Kisten ein Bauteil auf die Bauwiese setzen, eines auf den Hang", "Setzen geht auf der Wiese und am Hang (Landschaft mit Tag IsLandscape)"),
    ("7 Essen", "Beete ansehen und eines bepflanzen, am Lagerfeuer etwas kochen", "Beete sind die neuen Ash-Beete, Kochen geht"),
    ("8 Wasser", "In den Badeteich gehen, schwimmen, an mehreren Stellen ans Ufer, vom Angelsteg aus angeln, Brunnen und Wasserkiste nutzen", "Schwimmen geht, man kommt überall flach heraus, Angeln vom Steg geht, Wasser lässt sich holen"),
    ("9 Bewegung", "Über den Zaun (1 m), die Mauer (1,5 m) und auf die Kante (2 m)", "Die Figur kommt über Zaun und Mauer und auf die Kante, Überspringen und Klettern gehen ohne Hängenbleiben"),
    ("10 Schlafen", "Ins Bett legen, die Schlafrolle nutzen, unter dem Dach am Feuer stehen", "Schlafen und Wärme gehen"),
    ("11 Materialraum", "Durch die Musterhalle gehen", "Bodenproben und Blut-Abziehbilder sind vollständig und an ihrem Platz"),
    ("Koop", "Den zweiten Spieler drei der Punkte oben nachmachen lassen", "Für den zweiten Spieler sieht und verhält sich alles gleich"),
    ("Leistung", "Auf dem Marktplatz stehen und über das Dorf schauen (Bilder pro Sekunde mit stat fps)", "Flüssig, keine Ruckler beim Umdrehen"),
    ("Gesamteindruck", "Einmal durch das ganze Dorf laufen", "Wirkt geordnet wie ein Dorf. Notiz: was an Struktur noch fehlt"),
]
e = html.escape
md = ["# Handtest Testkarte V2 (29.10.2026)", "", VORWORT, "", "Seite: https://claude.ai/artifact/SRrAMVUDFKcTLC4HJ6uBpL", ""]
karten = []
for i, (ort, wie, erwartet) in enumerate(PUNKTE, 1):
    md += [f"## {i}. {ort}", f"- So geht's: {wie}", f"- Erwartet: {erwartet}", "- Urteil: passt / falsch / später", ""]
    f = ROOT / f"Ash/Saved/Screenshots/WindowsEditor/HT_{i:02d}.png"
    img = ""
    if f.exists():
        buf = io.BytesIO(); Image.open(f).convert("RGB").resize((640, 360)).save(buf, "JPEG", quality=66)
        img = (f'<img src="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}" alt="So sieht {e(ort)} aus" '
               'width="640" height="360" loading="lazy" style="width:100%;height:auto;border-radius:4px;display:block">')
    karten.append(f'''  <section class="punkt" id="p{i}">
    <h2><span class="nr">{i}</span> {e(ort)}</h2>
    {img}
    <p><b>So geht's:</b> {e(wie)}</p>
    <p><b>Erwartet:</b> {e(erwartet)}</p>
    <div class="urteil" data-key="p{i}" role="group" aria-label="Urteil Punkt {i}">
      <button type="button" data-wert="passt">passt</button><button type="button" data-wert="falsch">falsch</button><button type="button" data-wert="spaeter">später</button>
      <input type="text" id="n-p{i}" placeholder="Notiz" aria-label="Notiz Punkt {i}"><span class="stand" aria-live="polite"></span>
    </div>
  </section>''')
(ROOT / "docs/tests/2026-10-29-testkarte-v2-handtest.md").write_text("\n".join(md), encoding="utf-8")
vorlage = (ROOT / "docs/tests/seiten/text-schrift-handtest.html").read_text(encoding="utf-8")
kopf = vorlage[:vorlage.index("<main>")]
kopf = kopf.replace("<title>Texte und Schrift Handtest</title>", "<title>Testkarte V2 Handtest</title>")
kopf = re.sub(r"/\* Layout:[^*]*\*/", "/* Layout: Vorwort, Zähler klebt oben, je Prüfpunkt eine Karte mit Urteil. */", kopf)
skript = vorlage[vorlage.index("<script>"):]
seite = (kopf + "<main>\n  <h1>Testkarte V2 Handtest</h1>\n  <p class=\"vorwort\">" + e(VORWORT) + "</p>\n  <div class=\"leiste\" id=\"zahl\" aria-live=\"polite\"></div>\n\n"
         + "\n".join(karten) + "\n</main>\n" + skript)
(ROOT / "docs/tests/seiten/testkarte-v2-handtest.html").write_text(seite, encoding="utf-8")
print(len(PUNKTE), "Punkte")
