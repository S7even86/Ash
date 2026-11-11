"""Werkzeuge Teil 1 (Task 8): baut die Handtest-Seite docs/tests/seiten/ash-testlauf-werkzeuge.html und die Checkliste
docs/tests/werkzeuge-teil1-checkliste.md aus ITEMS. Vorlage für Aussehen und Markier-Speicher (Artifact-Datenbank) ist die Wasser-Seite
docs/tests/seiten/ash-testlauf-wasser.html (wie Tools/build_crafting_testpage.py).
Aufruf: python Tools/build_werkzeug_testpage.py   (danach die Seite als Artifact veröffentlichen)"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs/tests/seiten/ash-testlauf-wasser.html")
OUT = os.path.join(ROOT, "docs/tests/seiten/ash-testlauf-werkzeuge.html")
MD = os.path.join(ROOT, "docs/tests/werkzeuge-teil1-checkliste.md")

HEAD = """<div class="eyebrow">Ash · Werkzeuge Teil 1 · Beil, Spitzhacke, Messer</div>
    <h1>Testlauf Werkzeuge</h1>
    <p class="lede">Neue Animationen aus dem Simple Survival Pack statt Jess: Hiebe, Kombo, Halten, Höhen, Häuten. Markiere jeden Punkt mit <strong>Geht</strong> oder <strong>Problem</strong> und schreib bei Problemen kurz dazu, was nicht passt (beim Griff: Richtung und ungefähr wie viel).</p>
  </header>"""

KEYS = """<details class="keys" id="keys" open>

    <summary>Vorbereitung, Tasten und Test-Kisten</summary>

    <div class="keys-body">
      <p><strong>Karte:</strong> <strong>L_AshTests_V2</strong> (Ash › Dev › Maps). In Hof 4 Rohstoffe stehen Test-Eiche, Test-Fichte und der Kupfer-Brocken, daneben ein Test-Kadaver.</p>
      <p><strong>Werkzeuge:</strong> Test-Kiste Werkzeug (Stein) und Test-Kiste 5 (Kupfer, Eisen, Stahl). Für die Koop-Punkte: Play mit 2 Spielern als Listen Server.</p>
      <div class="keys-grid">
        <span><kbd>Linke Maus</kbd> Klick = ein Hieb</span>
        <span><kbd>Linke Maus</kbd> halten = Schleife</span>
        <span><kbd>Alt</kbd> Ausweichen / Rolle</span>
        <span><kbd>E</kbd> Häuten am Kadaver</span>
        <span><kbd>V</kbd> Ich-Sicht</span>
        <span><kbd>1–9</kbd> Werkzeug wählen</span>
      </div>
      <p class="rule">Der Griff jedes Werkzeugs ist ein erster Vorschlag von Claude – sag, wo die Hand anders sitzen soll.</p>
      <ul class="known">
        <li>Baum zittert, Kerbe im Stamm, Steinstaub und der Kadaver ohne Fell kommen erst im Ressourcen-Kapitel.</li>
        <li>Der Schnitt-Ton beim Häuten ist ein Platzhalter (Fleisch-Treffer des Grundpakets).</li>
        <li>Bessere Messer geben noch nicht mehr Beute (Ressourcen-Kapitel).</li>
        <li>Wechselst du mitten in der Schleife das Werkzeug, sperrt das Grundpaket den Wechsel, bis du loslässt.</li>
        <li>Schaufel, Feldhacke, Hammer, Scharfer Stein, Gießkanne und Angel sind noch die alten Animationen (eigene Runden).</li>
      </ul>
    </div>
  </details>"""

# (Gruppen-ID, Titel, Hinweis, [(ID, Kurzname, was tun / was soll passieren)])
ITEMS = [
    ("g", "Griff und Tragen", "alle Stufen Stein bis Stahl", [
        ("w1", "Griff Beil", "Jedes Beil in die Hand nehmen: sitzt die Hand am Stiel, zeigt die Klinge richtig? Bei Problemen: welches Beil, wohin verschieben/drehen."),
        ("w2", "Griff Spitzhacke", "Wie w1 für alle Spitzhacken, auch beim beidhändigen Abbauen."),
        ("w3", "Griff Messer", "Wie w1 für alle Messer, auch beim Stich."),
        ("w4", "Trage-Haltung", "Mit Beil, Spitzhacke und Messer stehen, gehen, joggen: lockere Einhand-Haltung (Paket-Einhand-Satz). Passt sie zum Werkzeug?"),
        ("w5", "Greifen zur Hüfte", "Beil oder Spitzhacke wählen: kurze Greif-Bewegung zur Hüfte, dann in der Hand; weglegen umgekehrt. Am Körper hängt nichts."),
        ("w6", "Messer ohne Bewegung", "Messer wählen: erscheint einfach in der Hand."),
    ]),
    ("b", "Beil", "Test-Eiche, Test-Fichte", [
        ("w7", "Klick-Kombo", "Mehrmals klicken am Baum: einhändige Hiebe wechseln ab, jeder Treffer gibt Holz, Holz-Ton beim Treffer."),
        ("w8", "Tiefer Hieb", "Vor einem Stumpf oder Stamm am Boden klicken: Hieb nach unten."),
        ("w9", "Geduckt", "Geduckt am Baum klicken: geduckter Hieb."),
        ("w10", "Halten", "Linke Maus halten: nach dem ersten Hieb greift die zweite Hand zu, dann Hack-Schleife (jeder Hieb trifft), loslassen = Ende. Hackt schon das Zugreifen oder erst die Schleife?"),
        ("w11", "Hieb ins Leere", "Ohne Baum davor klicken: Hieb, kostet etwas Ausdauer."),
        ("w12", "Sprint", "Im Sprint klicken: Figur bremst ab und haut normal."),
        ("w13", "Ausweichen", "Mitten im Hieb Alt: Ausweichen/Rolle bricht den Hieb ab, Beil bleibt in der Hand."),
        ("w14", "Wasser", "Im flachen Wasser stehend hacken geht; schwimmend oder tauchend kein Hieb."),
        ("w15", "Beil am Stein", "Am Kupfer-Brocken: Funken, Klirren, nur wenig Ertrag, Beil nutzt sich stärker ab."),
        ("w16", "Beil am Banditen", "Banditen treffen: Schaden, Blut, Kamera-Stoß. Wirkt es wie ein leichter Faustschlag (Reaktion, kleiner Rückstoß)?"),
    ]),
    ("k", "Spitzhacke", "Kupfer-Brocken, Test-Eiche", [
        ("w17", "Hoch und tief", "Am Brocken klicken: Schlag nach unten; an einer Wand/höheren Stelle gerader Schlag (Kombo wechselt ab)."),
        ("w18", "Halten", "Taste halten: Abbau-Schleife, jeder Schlag trifft; loslassen = Ruhepose."),
        ("w19", "Zweihand-Haltung", "Nach einem Hieb hält die Figur die Spitzhacke beidhändig (Oberkörper), bis du losläufst oder 8 s vergehen."),
        ("w20", "Hacke am Baum", "Spitzhacke an der Eiche: dumpfer Holz-Ton, nur wenig Holz, stärkere Abnutzung."),
        ("w21", "Ton und Splitter", "Treffer am Stein: Stein-Ton passend? Splitter/Staub (falls sichtbar)."),
    ]),
    ("m", "Messer und Häuten", "Test-Kadaver", [
        ("w22", "Stich", "Messer in der Hand, klicken: schneller Stich."),
        ("w23", "Geduckter Stich", "Geduckt klicken: geduckter Stich."),
        ("w24", "Häuten mit E", "Messer nur im Inventar (Hand leer oder anderes Werkzeug), E am Kadaver: Figur kniet, Messer erscheint in der Hand, nach dem Häuten öffnet sich die Beute."),
        ("w25", "Abbruch", "Während des Häutens loslaufen: Häuten bricht ab, keine Beute; mit E neu starten."),
        ("w26", "Geduckt häuten", "Aus dem Schleichen E: geduckte Häuten-Animation."),
        ("w27", "Töne und Blut", "Passen die leisen Schnitt-Töne und das bisschen Blut?"),
    ]),
    ("r", "Rückmeldung und Koop", "allgemein", [
        ("w28", "Kamera-Stoß", "Bei jedem Treffer an Baum/Stein ein leichter Kamera-Stoß. Zu stark, zu schwach?"),
        ("w29", "Schwung-Ton und Stimme", "Luftzug beim Schwung, ab und zu ein Anstrengungslaut."),
        ("w30", "Ich-Sicht", "Mit V in die Ich-Sicht: Arme und Werkzeug beim Hieb sichtbar, Kamera folgt leicht."),
        ("w31", "Wechsel in der Schleife", "Während des Haltens auf ein anderes Werkzeug wechseln: erst nach dem Loslassen wechselt es. Ist das in Ordnung?"),
        ("w32", "Zu zweit", "Der Mitspieler sieht Hiebe, Schleifen, Funken, das Messer beim Häuten und die Hacken-Haltung."),
    ]),
    ("n", "Neu am 16.10.", "Griffe, Stiele, linke Hand, Sperre, Häute-Messer", [
        ("w33", "Gleiche Stiele", "Alle Beile 83 cm, alle Spitzhacken 88 cm mit dickerem Stiel; Köpfe wie vorher. Auch auf dem Test-Tisch die neuen Modelle."),
        ("w34", "Dünne Messergriffe", "Kupfer-, Eisen- und Stahlmesser: Griff deutlich dünner, sitzt in der Hand wie das Steinmesser."),
        ("w35", "Halten-Griff", "In Hack- und Abbau-Schleife springt das Werkzeug auf den Halten-Griff, nach dem Loslassen zurück auf den normalen."),
        ("w36", "Linke Hand Spitzhacke", "Nach einem Hacken-Hieb in der Zweihand-Halte-Pose: linke Hand am Stiel. Beim Hieb und Ausholen greift sie frei um."),
        ("w37", "Linke Hand in Schleifen", "Beil-Hack-Schleife und Abbau-Schleife: linke Hand bleibt am Stiel."),
        ("w38", "Sperre in der Schleife", "Taste halten: W/A/S/D und Drehen tun nichts. Loslassen und sofort loslaufen: geht sofort, kein Gleiten über den Boden."),
        ("w39", "Häute-Messer", "Stehend und geduckt häuten: Messer erscheint und verschwindet an den eingestellten Stellen und sitzt richtig in der Hand."),
    ]),
]


def main():
    s = open(SRC, encoding="utf-8").read()
    s = s.replace("<title>Ash Testlauf Wasser</title>", "<title>Ash Testlauf Werkzeuge</title>", 1)
    s = s.replace('"ash-wasser-checks"', '"ash-werkzeuge-checks"')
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
    open(OUT, "w", encoding="utf-8", newline="\n").write(s)
    lines = ["# Testlauf Werkzeuge Teil 1 – Beil, Spitzhacke, Messer", "",
             "Klick-Seite: „Ash Testlauf Werkzeuge“ (Quelle `docs/tests/seiten/ash-testlauf-werkzeuge.html`, gebaut mit "
             "`Tools/build_werkzeug_testpage.py`). Karte L_AshTests_V2.", ""]
    for g, t, h, items in ITEMS:
        lines += [f"## {t} ({h})", ""]
        lines += [f"- [ ] **{i}** {name}: {text}" for i, name, text in items]
        lines.append("")
    lines += ["## Automatische Prüfungen (alle PASSED 16.10.)", "",
              "`Tools/check_gasp_bewegung.py` Teile werkzeug_mess_bew, werkzeug_hieb_bew, werkzeug_hoehe_bew, werkzeug_fremd_bew, werkzeug_gegner_bew, "
              "werkzeug_halten_bew, hacke_halten_bew, werkzeug_wechsel_bew, hacke_haltung_bew, werkzeug_fx_bew, werkzeug_ziehen_bew, haeuten_bew, "
              "messer_stich_bew; Rückfall faust_kombo_bew, kombo_bew, halter_belegung_bew, halter_doppelt_bew, halter_rechts_bew; "
              "`Tools/werkzeug_setup.py pruefen`, `Tools/bewegung_setup.py halterung_pruefen`.", ""]
    open(MD, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print(f"{OUT}\n{MD}\n{sum(len(x[3]) for x in ITEMS)} Prüfpunkte")


main()
