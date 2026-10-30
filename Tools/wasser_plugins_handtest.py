# Wasser-Plugins (29.10.): Handtest-Liste (Markdown) und Handtest-Seite mit Urteils-Knöpfen (passt / falsch / später, Speicher
# „handtest“) wie Tools/testkarte_v2/handtest_seite.py, dazu Kontrollbilder als eingebettete JPEGs (Ash/Saved/Screenshots).
# Aufruf: python Tools/wasser_plugins_handtest.py  → docs/tests/2026-10-29-wasser-plugins-handtest.md, docs/tests/seiten/wasser-plugins-handtest.html
import base64, html, io, pathlib, re
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
SHOTS = ROOT / "Ash/Saved/Screenshots/WindowsEditor"
VORWORT = ("Karte L_AshTests_V2 (Ash/Dev/Maps) öffnen, Play mit 2 Spielern als Listen Server. Neu seit 29.10.: Riverology-Fluss im Süden "
           "(hinter dem Dorf, y ≈ 138 m), Strand und Oceanology-Meer im Osten (ab x ≈ 160 m), der Badeteich hat die Oceanology-Seeoberfläche. "
           "Alle Spielregeln (Schwimmen, Luft, Ausdauer, Nässe, Kälte, Trinken, Füllen) laufen über das bisherige Ash-Wassersystem. "
           "Bei „falsch“ bitte kurz notieren, was nicht stimmt.")
BILDER = [("Wasser_Fluss_Ufer.png", "Fluss vom Ufer"), ("Wasser_Meer_weit.png", "Strand und Meer"),
          ("Wasser_Badeteich.png", "Badeteich als See"), ("Wasser_Fluss_unter.png", "Unter Wasser im Fluss"),
          ("Wasser_Spritzer.png", "Spritzer beim Sprung (30.10.)"), ("Wasser_Nass_Vergleich.png", "Haut nass (links) und trocken (rechts)"),
          ("Wasser_Ufer_Wind.png", "Meer bei starkem Wind (Probe, Beaufort 6)"), ("Wasser_Schild_Meer.png", "Schild am Strand")]
PUNKTE = [  # (Ort, So geht's, Erwartet)
    ("Fluss, Aussehen", "Vom Dorf nach Süden gehen und am Ufer entlang laufen", "Fließendes Wasser mit Schaum, keine dunklen Kleckse, das Ufer schließt ohne Lücken an"),
    ("Fluss, Schwimmen", "Ins Wasser gehen, schwimmen, tauchen (Strg), wieder auftauchen", "Ab etwa 1 m Tiefe schwimmt man, Luft sinkt nur beim Tauchen, Ausdauer sinkt beim Schwimmen"),
    ("Fluss, unter Wasser", "Unter Wasser umsehen", "Klares, grünliches Wasser mit Sicht auf den Grund (Bild vom Plugin), dazu der Unterwasser-Ton"),
    ("Fluss, Trinken und Füllen", "Am flachen Ufer stehen, E tippen, dann E halten (leeren Trinkschlauch dabei)", "Tippen stillt Durst (+25), Halten füllt den Trinkschlauch, Ufer-Animation läuft"),
    ("Mündung", "Zur Mündung ins Meer gehen (Osten)", "Fluss geht ohne harten Farbwechsel ins türkise Flachwasser des Meeres über"),
    ("Strand und Meer, Aussehen", "Am Strand stehen, aufs Meer schauen, ins flache Wasser gehen", "Sandstrand, türkis im Flachen, tiefblau weiter draußen, leichte Wellen"),
    ("Meer, Schwimmen", "Hinausschwimmen, tauchen, bis die Ausdauer ausgeht", "Schwimmen und Tauchen wie im Fluss; ohne Ausdauer geht die Luft verloren; niemand fällt durch den Meeresboden"),
    ("Meer, unter Wasser", "Unter Wasser umsehen", "Blaues Meerwasser mit dem Unterwasser-Bild von Oceanology (seit 29.10. auch im Spiel)"),
    ("Meer, Salzwasser", "Im Flachen E tippen, dann mit leerem Trinkschlauch E halten", "Tippen: Meldung „Salzwasser – davon wirst du nur durstiger“, Durst wird schlechter (−10); Halten: „Meerwasser taugt nicht für deine Behälter“, nichts gefüllt"),
    ("Kartenrand im Meer", "Am Süd- und Nordende des Strandes stehen", "Die Landschaft fällt ins Meer ab, keine sichtbare Plattenkante (westlich des Strandes bleibt der normale Kartenrand). "
     "Bekannt und bleibt so (S7even 29.10.): seitlich neben der Insel zeigt die Westkante des Meeres einen hellblauen Streifen, "
     "die Stufe zum abgesenkten Horizont-Ring; im echten Tal wird das Meer neu gesetzt"),
    ("Badeteich", "In den Badeteich gehen, schwimmen, tauchen, vom Steg aus schauen", "Oceanology-Seeoberfläche, unter Wasser blau mit Lichtflecken, Schwimmen wie bisher"),
    ("Nässe und Kälte", "Nach dem Schwimmen an Land gehen, Anzeige beobachten", "„nass 100 %“, trocknet langsam; im kalten Wasser sinkt die Körpertemperatur schneller"),
    ("Koop", "Zweiten Spieler im Fluss und im Meer schwimmen und Salzwasser trinken lassen", "Gleiches Verhalten wie beim Host, Durst ändert sich nur beim Trinkenden"),
    ("Leistung", "Am Strand stehen und über Meer und Dorf schauen (stat fps)", "Flüssig, keine Ruckler beim Umdrehen"),
    ("Fluss, Strömung", "Am blauen Schild „Fluss: Strömung“ (Nordufer südlich des Dorfs) ins Wasser gehen und ohne Taste schwimmen, dann gegen den Strom (Westen) und mit dem Strom (Osten) schwimmen; danach im Badeteich ohne Taste schwimmen",
     "Im Fluss treibt man ohne Taste langsam nach Osten (etwa 0,5 m/s), gegen den Strom kommt man langsamer voran, mit dem Strom nicht schneller als sonst; im Badeteich und im Meer treibt nichts. Ist die Stärke richtig?"),
    ("Wasser-Töne", "Am Fluss stehen, zum Strand gehen, zum Badeteich gehen; dann im Fluss schwimmen, schnell schwimmen (Umschalt), tauchen; vom Steg ins Wasser springen; zweiten Spieler schwimmen lassen und zuhören",
     "Fluss rauscht am Ufer, am Strand Brandung, am Badeteich leises Plätschern (jeweils mit Abstand leiser). Beim Schwimmen an der Oberfläche platscht es im Takt der Züge, schneller öfter, getaucht nicht, beim Treiben ohne Taste nicht; Sprung ins Wasser: Platscher (ESRPG). Den Mitspieler hört man auch. Lautstärke passend?"),
    ("Auf den Wellen treiben", "Am blauen Schild „Meer“ am Strand ins Meer gehen, ohne Taste an der Oberfläche liegen bleiben und auf die Wellen schauen; dann tauchen; danach im Badeteich und im Fluss an der Oberfläche liegen",
     "Im Meer hebt und senkt sich der Blick sanft mit den Wellen (bis etwa ±25 cm), der Kopf taucht nicht durch Wellenberge ein; getaucht ruhig; im Badeteich und Fluss kein Schaukeln. Fühlt es sich gut an oder zu stark/zu schwach?"),
    ("Spritzer und Blasen", "Vom Steg oder aus 3 m Höhe ins Wasser springen; an der Oberfläche schwimmen; tauchen und nach oben schauen; zweiter Spieler macht dasselbe",
     "Beim Sprung ein großer Spritzer am Wasserspiegel, bei Schwimmzügen kleine Spritzer im Takt des Platschens, getaucht steigen Blasen vom Kopf auf und verschwinden beim Auftauchen; beim Mitspieler sieht man dasselbe"),
    ("Waten", "Langsam und schnell durch knietiefes Wasser am Strand und am Flussufer laufen, dann an Land",
     "Im Wasser platschen die Schritte (ESRPG-Wasserschritte), an Land wieder normale Schritte"),
    ("Nasse Haut", "Schwimmen, an Land gehen, Figur von vorne ansehen (Kamera umschalten, V); einige Minuten warten",
     "Nach dem Schwimmen glänzt die Haut (Körper und Gesicht) feucht und wird mit dem Trocknen (Anzeige „nass“) wieder matt; beim Mitspieler gleich. Kleidung glänzt nicht mit"),
    ("Gegenstände treiben", "Am Strand, im Badeteich und am Fluss je einen Gegenstand aus dem Inventar ins Wasser werfen; zweiter Spieler schaut zu",
     "Gegenstände sinken nicht, sondern treiben an der Oberfläche; im Meer heben und senken sie sich mit den Wellen, im Fluss treiben sie langsam flussabwärts, im Teich bleiben sie liegen; aufheben mit E geht; beim Mitspieler an derselben Stelle"),
    ("Ufer", "Am Strand stehen und die Wasserlinie entlang schauen",
     "Ruhiges Auslaufen am Ufer. Bei leichter Brise (jetzt) keine Brandungswellen – die kommen erst mit stärkerem Wind (Bild „Meer bei starkem Wind“, später mit dem Wetter)"),
]
e = html.escape
md = ["# Handtest Wasser-Plugins (29.10.2026)", "", VORWORT, "", "Seite: (Link folgt nach dem Veröffentlichen)", ""]
karten = []
for i, (ort, wie, erwartet) in enumerate(PUNKTE, 1):
    md += [f"## {i}. {ort}", f"- So geht's: {wie}", f"- Erwartet: {erwartet}", "- Urteil: passt / falsch / später", ""]
    karten.append(f'''  <section class="punkt" id="p{i}">
    <h2><span class="nr">{i}</span> {e(ort)}</h2>
    <p><b>So geht's:</b> {e(wie)}</p>
    <p><b>Erwartet:</b> {e(erwartet)}</p>
    <div class="urteil" data-key="p{i}" role="group" aria-label="Urteil Punkt {i}">
      <button type="button" data-wert="passt">passt</button><button type="button" data-wert="falsch">falsch</button><button type="button" data-wert="spaeter">später</button>
      <input type="text" id="n-p{i}" placeholder="Notiz" aria-label="Notiz Punkt {i}"><span class="stand" aria-live="polite"></span>
    </div>
  </section>''')
bilder = []
for datei, titel in BILDER:
    im = Image.open(SHOTS / datei).convert("RGB").resize((640, 360))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=78)
    bilder.append(f'<figure><img src="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}" alt="{e(titel)}" width="640" height="360"><figcaption>{e(titel)}</figcaption></figure>')
md_pfad = ROOT / "docs/tests/2026-10-29-wasser-plugins-handtest.md"
if md_pfad.exists():                                  # Link der veröffentlichten Seite behalten
    alt = re.search(r"Seite: (https://\S+)", md_pfad.read_text(encoding="utf-8"))
    if alt: md[4] = f"Seite: {alt.group(1)}"
md_pfad.write_text("\n".join(md), encoding="utf-8")
vorlage = (ROOT / "docs/tests/seiten/text-schrift-handtest.html").read_text(encoding="utf-8")
kopf = vorlage[:vorlage.index("<main>")]
kopf = kopf.replace("<title>Texte und Schrift Handtest</title>", "<title>Wasser-Plugins Handtest</title>")
kopf = re.sub(r"/\* Layout:[^*]*\*/", "/* Layout: Vorwort, Bilderstreifen, Zähler klebt oben, je Prüfpunkt eine Karte mit Urteil. */", kopf)
kopf = kopf.replace("</style>", ".bilder{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;margin:16px 0}"
                    ".bilder figure{margin:0}.bilder img{width:100%;height:auto;border-radius:8px;display:block}"
                    ".bilder figcaption{font-size:.85em;opacity:.8;margin-top:4px}</style>", 1)
skript = vorlage[vorlage.index("<script>"):]
seite = (kopf + "<main>\n  <h1>Wasser-Plugins Handtest</h1>\n  <p class=\"vorwort\">" + e(VORWORT) + "</p>\n  <div class=\"bilder\">"
         + "".join(bilder) + "</div>\n  <div class=\"leiste\" id=\"zahl\" aria-live=\"polite\"></div>\n\n" + "\n".join(karten) + "\n</main>\n" + skript)
(ROOT / "docs/tests/seiten/wasser-plugins-handtest.html").write_text(seite, encoding="utf-8")
print(len(PUNKTE), "Punkte")
