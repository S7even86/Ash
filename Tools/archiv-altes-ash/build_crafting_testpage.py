"""Crafting Task 12: baut die Handtest-Seite docs/tests/seiten/ash-testlauf-crafting.html und die Checkliste
docs/tests/week-09-crafting-checkliste.md aus einer Liste (ITEMS unten). Vorlage für Aussehen und Markier-Speicher
(Artifact-Datenbank, Sammlung "checks") ist die Wasser-Seite docs/tests/seiten/ash-testlauf-wasser.html.
Aufruf: python Tools/build_crafting_testpage.py   (danach die Seite als Artifact veröffentlichen)"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs/tests/seiten/ash-testlauf-wasser.html")
OUT = os.path.join(ROOT, "docs/tests/seiten/ash-testlauf-crafting.html")
MD = os.path.join(ROOT, "docs/tests/week-09-crafting-checkliste.md")

HEAD = """<div class="eyebrow">Ash · Crafting · Werkbank, Lagerfeuer, Brunnen</div>
    <h1>Testlauf Crafting</h1>
    <p class="lede">Rezepte und Berufe, Qualität, Stoff/Stroh/Knochen und die neuen Wasserbehälter. Markiere jeden Punkt mit <strong>Geht</strong> oder <strong>Problem</strong>. Bei Problemen kurz aufschreiben, was passiert ist. Claude liest deine Markierungen direkt aus.</p>
  </header>"""

KEYS = """<details class="keys" id="keys" open>

    <summary>Vorbereitung, Tasten und Test-Kisten</summary>

    <div class="keys-body">
      <p><strong>Play:</strong> Play-Menü (drei Punkte neben ▶): <strong>Number of Players = 2</strong>, <strong>Net Mode → Play As Listen Server</strong>, dann ▶. Beim Schließen des Editors „Don't Save“.</p>
      <p><strong>Karte:</strong> <strong>L_AshTests</strong> (Ash › Dev › Maps). Werkbank, Lagerfeuer, Brunnen und das Testbecken stehen dort.</p>
      <p><strong>Test-Kisten auf dem Testboden</strong> (Reihe mit Nummern-Schildern, seit 07.10.): <em>1 Rohstoffe: Holz und Fasern</em> (Holz, Bretter, Eichenholz, Stöcke, Fasern, Stroh), <em>2 Rohstoffe: Stein, Lehm, Kohle</em> (Stein, Feuerstein, Lehm, Kohle, Schwefel), <em>3 Rohstoffe: Tier und Pflanze</em> (Fell, Sehne, Knochen, Leder, Wolle, Leinen, Fleisch, Beeren, Kräuter), <em>4 Steinwerkzeuge und Waffen</em>, <em>5 Metall</em> (Erz, Barren, Kohle, Eisenwerkzeuge, Schwert), <em>6 Kleidung</em>, <em>7 Wasser</em> (Trinkschlauch, Tonkrug, ungebrannter Krug, 2 Glasflaschen, 5 leere Krüge), <em>8 Bauteile</em>, <em>9 Baupläne</em>.</p>
      <div class="keys-grid">
        <span><kbd>E</kbd> Werkbank, Lagerfeuer, Brunnen öffnen</span>
        <span><kbd>E</kbd> halten am Wasser: Behälter füllen</span>
        <span><kbd>B</kbd> Berufs-Übersicht auf/zu</span>
        <span><kbd>I</kbd> Inventar</span>
        <span><kbd>Esc</kbd> Fenster schließen</span>
      </div>
      <p class="rule">Neu am Knopf „Reparieren“: die Kosten-Meldung (cf28) und dass nur noch das Werkbank-Fach repariert wird (cf29).</p>
      <ul class="known">
        <li>Die Berufs-Übersicht (Taste B) ist schlicht gehalten. Ihr Aussehen kommt später mit der Interface-Runde.</li>
        <li>Das Strohdach sieht noch aus wie das ESRPG-Holzdach (Platzhalter). Stroh hat noch das Palmblatt-Bild.</li>
        <li>Trinkschlauch und Tonkrug haben noch ESRPG-Bilder als Symbol (Platzhalter).</li>
        <li>Die Brunnen-Rezepte heißen noch englisch „Water jar“.</li>
        <li>Viele Gegenstandsnamen aus ESRPG sind noch englisch (z. B. „Wood“ in Meldungen).</li>
        <li>Baupläne liegen in keiner Test-Kiste. Wenn du sie testen willst, sag Claude Bescheid.</li>
      </ul>
    </div>
  </details>"""

# (Gruppen-ID, Titel, Hinweis, [(ID, Kurzname, was tun / was soll passieren)])
ITEMS = [
    ("r", "Rezepte und Berufe", "Figur und Werkbank", [
        ("cf1", "Nur Start-Rezepte", "An der Figur und an der Werkbank stehen nur einfache Rezepte (Steinwerkzeuge, Fackel, Leinen, Stroh, Truhe …). Bogen, Palisaden und Eisensachen fehlen noch. Passt die Auswahl für den Anfang?"),
        ("cf2", "Leinen von Hand", "Im Herstellen-Menü der Figur gibt es Leinen (3 Faser, 2 s), an der Werkbank auch. Den alten ESRPG-Stoff („Cloth“) gibt es nicht mehr."),
        ("cf3", "Beruf steigt", "Etwa 20 einfache Aufträge an der Werkbank (z. B. Truhen): Meldung zum Aufstieg auf Stufe 2. Danach stehen Bogen und Palisaden an der Werkbank. Fühlt sich das Tempo richtig an?"),
        ("cf4", "Aufträge laufen weiter", "An der Werkbank mehrere Truhen starten, Fenster schließen, weggehen: die Aufträge werden fertig, und die Erfahrung bekommst du, nicht der andere Spieler."),
        ("cf5", "Gute Qualität", "Mit Holz Stufe 2 „Steinbeil (gut)“ herstellen: es kostet das 1,5-Fache und hält länger (Haltbarkeit im Tooltip). Ist der Unterschied spürbar?"),
        ("cf6", "Mitspieler lernt für sich", "Steigt der Mitspieler auf, bekommt nur er die neuen Rezepte, der Host nicht."),
        ("cf27", "Berufe nach Speichern und Laden", "Mit Holz Stufe 2 (Bogen gelernt) speichern, Spiel beenden, laden: Stufe und Erfahrung (Taste B) stimmen, der Bogen steht noch an der Werkbank."),
        ("cf28", "Kosten beim Reparieren", "Beschädigtes Werkzeug ins Werkbank-Fach legen und „Reparieren“ klicken: die Meldung nennt die Kosten, z. B. „Steinbeil repariert (2 Wood, 1 Sharp Stone, 1 Leinen).“ Die Namen aus ESRPG sind noch englisch."),
        ("cf29", "Nur was im Fach liegt", "Eine beschädigte Waffe in der Hand bzw. im Inventar lassen und „Reparieren“ klicken: sie wird NICHT repariert, die Meldung sagt, man soll sie ins Werkbank-Fach legen. Ins Fach gelegt: repariert."),
    ]),
    ("b", "Berufs-Übersicht", "Taste B", [
        ("cf22", "Übersicht mit B", "Ohne offenes Fenster B drücken: rechts erscheint „BERUFE“ mit drei Zeilen (Stufe, Erfahrung, Balken). Noch einmal B: sie verschwindet."),
        ("cf23", "Werte laufen mit", "Bei offener Übersicht ein paar Dinge herstellen: Erfahrung und Balken steigen von selbst, beim Aufstieg springt die Stufe."),
        ("cf24", "Jeder sieht seine Werte", "Der Mitspieler öffnet mit B seine eigene Übersicht und sieht seine Stufen, nicht die des Hosts."),
        ("cf25", "Bei offener Werkbank", "Mit offenem Werkbank-Fenster wirkt B nicht (wie alle Tasten der Figur). Stört das?"),
        ("cf26", "Platz und Größe", "Passt die Übersicht rechts in der Mitte, verdeckt sie nichts Wichtiges? Laufen und Umsehen gehen weiter."),
    ]),
    ("m", "Stoff, Stroh und Knochen", "Werkbank und Bau-Menü", [
        ("cf7", "Beute gibt Leinen", "Die Holzkiste im Tal und die Test-Kiste Werkzeug geben Leinen statt Stoff."),
        ("cf8", "Stroh herstellen", "An der Werkbank: 2 Faser → 1 Stroh (2 s). Stroh brennt im Lagerfeuer."),
        ("cf9", "Dach aus Stroh", "Ein Dach kostet 5 Holz und 6 Stroh, ein halbes Dach 3 und 4. Ohne Stroh lässt es sich nicht bauen. Aussehen ist noch das ESRPG-Holzdach."),
        ("cf10", "Puppe, Komposter, Ställe", "Übungspuppe, Komposter, Hühner- und Schweinestall brauchen Stroh statt Palmblättern."),
        ("cf11", "Knochenwaffen", "Knochenhammer und Knochen-Stangenwaffe brauchen Knochen (Test-Kiste Paket 5)."),
    ]),
    ("w", "Wasserbehälter", "Testbecken, Brunnen, Lagerfeuer", [
        ("cf12", "Trinkschlauch herstellen", "An der Werkbank aus 2 Leder und 1 Sehne (Test-Kiste Paket 5). Er kommt leer heraus (0 Schlucke), der Leder-Beruf bekommt Erfahrung."),
        ("cf13", "Tonkrug formen und brennen", "4 Lehm (Test-Kiste Material) von Hand zum ungebrannten Krug formen, dann im brennenden Lagerfeuer oder Ofen brennen (20 s). Er kommt leer heraus."),
        ("cf14", "Füllen am Wasser", "Am Becken E halten: alle Behälter in Inventar und Schnellleiste werden voll (Trinkschlauch 3, Tonkrug 5, Glasflasche 8), leere Krüge werden Glasflaschen. Meldung „Behälter gefüllt.“"),
        ("cf15", "Trinken mit Schlucken", "Einen Behälter über die Schnellleiste benutzen: Durst steigt, die Zahl am Gegenstand sinkt um 1. Leer bleibt er liegen und lässt sich nicht mehr benutzen."),
        ("cf16", "Knopf am Brunnen", "Brunnen öffnen (E) und „Behälter füllen“ klicken: alle getragenen Behälter sind voll. Passen Text und Platz neben „Take all“?"),
        ("cf17", "Knopf am Wasserspeicher", "Nur wenn du einen Wasserspeicher bauen kannst (Holz Stufe 3): derselbe Knopf, dieselbe Wirkung."),
        ("cf18", "Speichern und Laden", "Behälter halb leer trinken, speichern, laden: die Schlucke stimmen noch."),
        ("cf19", "Wie sie aussehen", "Trinkschlauch und Tonkrug fallen lassen: passt die Größe am Boden?"),
        ("cf20", "Zu zweit", "Der Mitspieler füllt, trinkt und nutzt den Brunnen-Knopf genauso, die Zahlen stimmen in seinem Fenster."),
        ("cf21", "Leck (dauert lange)", "Freiwillig: einen vollen Trinkschlauch liegen lassen. Nach 40 Minuten Spielzeit hat er einen Schluck weniger."),
    ]),
]


def main():
    s = open(SRC, encoding="utf-8").read()
    s = s.replace("<title>Ash Testlauf Wasser</title>", "<title>Ash Testlauf Crafting</title>", 1)
    s = s.replace('"ash-wasser-checks"', '"ash-crafting-checks"')
    a = s.index('<div class="eyebrow">')
    b = s.index("</header>", a) + len("</header>")
    s = s[:a] + HEAD + s[b:]
    a = s.index('<details class="keys" id="keys" open>')
    b = s.index("</details>", a) + len("</details>")
    s = s[:a] + KEYS + s[b:]
    a = s.index("const GROUPS = ") + len("const GROUPS = ")
    depth, i = 0, a
    while True:                                   # Ende des JSON-Felds (Klammern zählen, Texte enthalten keine eckigen Klammern)
        ch = s[i]
        depth += ch == "["
        depth -= ch == "]"
        i += 1
        if depth == 0:
            break
    groups = [{"id": g, "title": t, "hint": h, "items": [list(x) for x in items]} for g, t, h, items in ITEMS]
    s = s[:a] + json.dumps(groups, ensure_ascii=False, indent=1) + s[i:]
    assert "Wasser" not in s.split("const GROUPS")[0].split("<style>")[0], "Titel"
    open(OUT, "w", encoding="utf-8", newline="\n").write(s)
    lines = ["# Testlauf Crafting – Rezepte, Berufe, Qualität, Stoff/Stroh/Knochen, Wasserbehälter", "",
             "Klick-Seite: „Ash Testlauf Crafting“ (Quelle `docs/tests/seiten/ash-testlauf-crafting.html`, gebaut mit "
             "`Tools/build_crafting_testpage.py`). Karte L_AshTests, Play mit 2 Spielern als Listen Server. "
             "Neu am Knopf „Reparieren“: Kosten-Meldung und nur noch das Werkbank-Fach (cf28, cf29).", ""]
    for g, t, h, items in ITEMS:
        lines += [f"## {t} ({h})", ""]
        lines += [f"- [ ] **{i}** {name}: {text}" for i, name, text in items]
        lines.append("")
    lines += ["## Automatische Prüfungen", "",
              "`Tools/check_crafting_all.sh` (alle Teile von `Tools/check_crafting.py`), `Tools/check_inhalte.py alle`, "
              "`Tools/check_crafting_lists.py`, `Tools/check_quality.py`, `python Tools/check_recipe_info.py`; Wasser-Behälter in "
              "`Tools/check_water_all.sh` (behaelter, schlauch_leck, brunnen_knopf, brunnen_knopf_host, krug, benutzen).", ""]
    open(MD, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print(f"{OUT}\n{MD}\n{sum(len(x[3]) for x in ITEMS)} Prüfpunkte")


main()
