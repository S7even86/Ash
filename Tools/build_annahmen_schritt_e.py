"""Klick-Seite „Annahmen Schritt E“ (10.10.2026): die wichtigsten Annahmen aus den vier Detailplänen 7c/7d/7e/8 zum Bestätigen,
gebaut aus der Fragerunde-Seite Kern-Schleife (gleiches Gerüst, Datenbank „antworten“ der neuen Seite).
Aufruf: python Tools/build_annahmen_schritt_e.py  -> docs/tests/seiten/ash-annahmen-schritt-e.html"""
import json
import re

SRC = "G:/Game/docs/tests/seiten/ash-fragerunde-kernschleife.html"
OUT = "G:/Game/docs/tests/seiten/ash-annahmen-schritt-e.html"
J = "anders (bitte Notiz)"

SECTIONS = [
    ("Paket 7c · 7 Schritte · 13–17 h", "Waffen und Pfeil",
     "Schwert und Kampfaxt bekommen eigene Blueprints wie die Werkzeuge. Pfeile stecken nach dem Schuss und lassen sich aufsammeln. "
     "Herstellen, Abnutzung und Reparatur an der Werkbank, Banditen lassen Waffen fallen. Plan: docs/superpowers/plans/2026-10-10-paket-7c-waffen-pfeil.md"),
    ("Paket 7d · 8 Schritte · 13–17 h", "Wolf",
     "Nachts Rudel aus 2–3 Wölfen, sie greifen Spieler, Banditen und Tiere an. Ein Rudel pro Ort, nach 2 Spieltagen neu. Kadaver mit "
     "dem Messer zerlegen. Plan: docs/superpowers/plans/2026-10-10-paket-7d-wolf.md"),
    ("Paket 7e · 7 Schritte · 14–18 h", "Tod, Grab, Wiederbeleben",
     "Inventar und Schnellleiste kommen ins Grab, die Ausrüstung bleibt. Aufwachen am zuletzt benutzten Bett oder an der Schlafrolle, sonst "
     "am Startpunkt. Im Koop 30 s am Boden, Mitspieler hebt mit E halten auf. Plan: docs/superpowers/plans/2026-10-10-paket-7e-tod-grab.md"),
    ("Paket 8 · 9 Schritte · 22–26 h", "Bauen mit Flagge und Speichern",
     "Bauen nur im 25-m-Gebiet einer Flagge (3 je Spieler, alle Mitspieler dürfen bauen), Speichern nur an Bett, Schlafrolle oder im Dorf, "
     "Koop-Laden, Werte je Spieler. Danach Spielschleifen-Test und Marke slice-loop. Plan: docs/superpowers/plans/2026-10-10-paket-8-bauen-speichern.md"),
]

Q = [
    ["A1", 1, "Woher kommt das Pfeil-Modell?", "Du wusstest es nicht mehr – hier der Vorschlag aus dem Plan.",
     ["⭐ Brushify-Pfeil mit passenden Bruchstücken, sonst der Pfeil aus dem MGE-Paket, Blender nur als letzter Weg", "eigener Pfeil in Blender", J]],
    ["A2", 1, "Speer", "Werfen bräuchte eine eigene Animation (kommt erst im Animations-Kapitel).",
     ["⭐ nur stechen", "auch werfen (später, mit Animation)"]],
    ["A3", 1, "Kampfaxt", "Deine Wahl: eigene Kampfaxt, fällt keine Bäume.",
     ["⭐ große Axt aus dem Waffen-Paket, beidhändig, Schaden 24 (Schwert-Niveau +), Holz- und Erzschaden 0", "einhändig und kleiner", J]],
    ["A4", 1, "Wie oft bricht ein Pfeil?", "Steckende Pfeile kann man aufsammeln (deine Wahl).",
     ["⭐ 25 % in Boden/Wand, 50 % in Figuren; sie liegen 10 Minuten und werden nicht gespeichert", "seltener (10 % / 25 %)", J]],
    ["A5", 1, "Waffen als Banditen-Beute", "",
     ["⭐ beschädigt (20–60 % Haltbarkeit) – Reparatur lohnt sich", "heil"]],
    ["A6", 1, "Namen der neuen Waffen", "Die Spieltexte sind heute gemischt deutsch/englisch.",
     ["⭐ englisch, bis wir die Übersetzung entscheiden", "gleich deutsch"]],
    ["W4", 2, "Wer kämpft gegen Wölfe?", "Wölfe greifen alle an (deine Wahl). Wie reagieren die anderen?",
     ["⭐ Banditen und Dorfbewohner wehren sich, Hühner und Schweine fliehen", "alle fliehen außer Spielern", J]],
    ["W5", 2, "Wann sind Wölfe unterwegs?", "",
     ["⭐ nachts 21–5 Uhr; morgens verschwinden Wölfe, die gerade nicht kämpfen", "auch tagsüber, nur seltener", J]],
    ["W6", 2, "Wann kommt ein neues Rudel?", "Deine Wahl: nach 2 Spieltagen.",
     ["⭐ 2 Spieltage, nachdem alle Wölfe des Rudels tot sind", "alle 2 Spieltage, auch wenn noch welche leben"]],
    ["W7", 2, "Wie stark ist ein Wolf?", "Zum Vergleich: ein Bandit hat ähnlich viel Leben.",
     ["⭐ 80 Leben, Biss 20 alle 3 s; im Rudel höchstens ein Biss je 0,8 s", "schwächer (Biss 12)", "stärker (Biss 30)"]],
    ["W8", 2, "Was bleibt vom Wolf?", "Beute nach deiner Wahl: Fleisch, Fell, Knochen, Sehne.",
     ["⭐ der tote Wolf bleibt liegen: Fleisch 2–3, Fell 1–2, Knochen 2–3, Sehne 1–2", "ein Beutesack statt des Körpers"]],
    ["W9", 2, "Wo werden Wölfe auf dem Testgelände getestet?", "Das Tal kommt erst am Schluss.",
     ["⭐ neues Wolfsfeld nördlich der Kampfecke + ein Einzelwolf im Raum „Später: Tiere“", J]],
    ["T5", 3, "Wie sieht ein Grab aus?", "",
     ["⭐ Jutesack am Todesort", "Grabhügel (Megascans)", J]],
    ["T6", 3, "Wie lange bleibt ein Grab?", "",
     ["⭐ bis es leer ist", "nach einigen Spieltagen verschwindet es"]],
    ["T7", 3, "Ab wann zählt Bett oder Schlafrolle als Aufwachpunkt?", "",
     ["⭐ erst, wenn man darin geschlafen hat", "schon beim Aufstellen"]],
    ["T8", 3, "Was passiert am Boden (Koop)?", "",
     ["⭐ kein weiterer Schaden, Gegner lassen ab", "Gegner können dich am Boden töten"]],
    ["T9", 3, "Wann stirbt man sofort statt am Boden zu liegen?", "",
     ["⭐ beim Schwimmen oder wenn kein Mitspieler mehr steht", "nie – immer erst am Boden"]],
    ["T10", 3, "Aufheben abgebrochen", "Aufheben mit E halten (deine Wahl), Reichweite 2,5 m.",
     ["⭐ wer loslässt, fängt von vorn an", "der Fortschritt bleibt kurz erhalten"]],
    ["B3", 4, "Testgelände mit Speichern starten",
     "ESRPG speichert nur, wenn die Welt über das Hauptmenü (Welt eröffnen) gestartet wurde – und das lädt immer das Tal. Drückst du auf "
     "der Testkarte Play, gibt es kein Speichern. Für Paket 8 (Speichern am Bett, Koop-Laden) müssen wir aber genau das auf der Testkarte testen.",
     ["⭐ eigener Knopf „Testgelände“ im Hauptmenü, nur im Editor sichtbar", "Kartenwahl unter „Welt eröffnen“", "Konsolenbefehl"]],
    ["B6", 4, "An welchem Bett darf man speichern?", "",
     ["⭐ an jedem Bett und jeder Schlafrolle im Umkreis von 3 m, auch an fremden", "nur an eigenen"]],
    ["B7", 4, "Flagge wird abgerissen – was passiert mit dem Haus?", "",
     ["⭐ die Hausteile bleiben stehen (nur Neubau geht nicht mehr)", "die Hausteile verfallen nach und nach"]],
    ["B8", 4, "Flaggen auf dem Kompass", "",
     ["⭐ alle Flaggen der Sitzung", "nur die eigenen"]],
]

s = open(SRC, encoding="utf-8").read()
s = s.replace("<title>Ash Fragerunde Kern-Schleife</title>", "<title>Ash Annahmen Schritt E</title>")
s = s.replace("/* Fragerunde Kern-Schleife (10.10.)", "/* Annahmen Schritt E (10.10.)")
s = s.replace("<h1>Kern-Schleife</h1>", "<h1>Annahmen für Schritt E</h1>")
s = s.replace('''Die Kern-Schleife macht den Slice spielbar: Waffen und Pfeil, Wolf, Tod mit Grab und Wiederbeleben, Bauen mit Flagge und
  Speichern im Koop (Roadmap Schritt E). Diese Runde klärt die offenen Fragen, damit ich danach die Detailpläne schreiben kann.''',
              '''Die vier Baupläne für die Kern-Schleife sind geschrieben (zusammen rund 62–78 Stunden). Wo deine Antworten nicht reichten, steht
  im Plan eine Annahme – hier die wichtigsten 22 zum Bestätigen. Was du hier änderst, trage ich in die Pläne ein, bevor gebaut wird.''')
a, b = s.index('<section id="s1">'), s.index("</main>")
secs = "".join(f'''<section id="s{i}">
  <div class="sec-head">
    <div class="eyebrow">{e}</div>
    <h2>{h}</h2>
    <p class="mute">{p}</p>
  </div>
</section>
''' for i, (e, h, p) in enumerate(SECTIONS, 1))
s = s[:a] + secs + s[b:]
a = s.index("const Q = [")
b = s.index("];", a) + 2
s = s[:a] + "const Q = " + json.dumps(Q, ensure_ascii=False, indent=1) + ";" + s[b:]
open(OUT, "w", encoding="utf-8", newline="\n").write(s)
print(len(Q), "Fragen ->", OUT)
print("Reste alter Texte:", [m for m in ("Fragerunde Kern-Schleife", 'id="s5"') if m in s])
print("Kopf/Intro:", re.findall(r"<h1[^>]*>.*?</h1>", s, re.S)[:1])
