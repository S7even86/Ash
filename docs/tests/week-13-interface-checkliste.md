# Testlauf Interface – HUD „Hexer-Grundriss“ (Paket 13)

Klick-Seite: „Ash Testlauf Interface“ (baut der Controller). Karte L_AshTests, Play mit 2 Spielern als Listen Server.
Vorlage: Skizze 19 „Hexer-Grundriss“ der Seite „Ash Interface Runde 3“ (https://claude.ai/artifact/RxBN5sQX6e3k8t2Q1Ci7Yr),
Werte in `docs/proposals/2026-10-06-interface-vorgabe-hud.md`. Kontrollbilder (1920 × 1080, Task 3):

| Bild | zeigt |
|---|---|
| `docs/tests/bilder/interface/hud-voll.png` | Dichte Voll: Medaillon, Leben, Ausdauer, Statuskreise, Kompass, Meldung, Pille, angeheftetes Rezept (Probe), Log, Schnellleiste 9 + Lichtplatz, Werkzeug, Tasten |
| `docs/tests/bilder/interface/hud-schlank.png` | Dichte Schlank: ohne Meldung, Platznamen, Rezeptzeile, inaktive Plätze; Statuskreise nur bei Änderung |
| `docs/tests/bilder/interface/hud-aus.png` | Dichte Aus: nur der Zielpunkt |
| `docs/tests/bilder/interface/hud-kampf.png` | Lock-on auf einen Banditen der Kampfecke: Gegner-Leiste über dem Kopf, Taste „Alt Rolle“ |
| `docs/tests/bilder/interface/hud-nacht-regen.png` | 22 Uhr, Starkregen: Pille „22:03 · Starkregen“ mit Regensymbol |
| `docs/tests/bilder/interface/hud-hinweis.png` | Blick auf eine Kiste: Hinweis „[E] Open Crate“ mit Taste im Kästchen |

Einstellen zum Testen (Konsole im Play-Fenster, Taste ^): `ke * AshSetDensity 1` = Schlank (wird gemerkt), `ke * AshSetDensity 0`
= Voll, `ke * AshPreviewDensity 2` = Aus nur zum Ansehen (wird nicht gemerkt). Den Schalter im Einstellungs-Fenster baut Task 6.
Die Tab-Taste bleibt die Inventar-Taste (Tasten-Entscheidung 07.10.), sie schaltet das HUD nicht aus.

Kompass-Marker über Actor-Tags (Ruling Review Task 3; selbstaktivierend, der Kompass sucht alle 5 s): `AshFlag` = Flagge (vergibt
Paket 8), `AshGrave` + zweiter Tag `AshGraveOf:<Spielername>` = eigenes Grab (Loot-Behälter, 7e), `AshQuestTarget` = Questziel als
gestrichelter Kreis (Paket 12). Mitspieler erscheinen ohne Tag. Ohne getaggte Actors zeigt der Kompass nur Himmelsrichtungen und Mitspieler.

## HUD

- [ ] **hu1** Lesbar am Tag: Leben, Ausdauer, Zahlen, Statuskreise, Kompass, Uhrzeit und Tasten unten rechts sind auf hellem Boden und Himmel gut zu lesen. Wo nicht?
- [ ] **hu2** Lesbar nachts und im Regen: Uhr auf 22 Uhr (`ke * SetTimeOfDay 22`) und Regen (`ke * SetWeatherIndex 2`): alles bleibt lesbar, die Pille zeigt „22:… · Regen“ mit Regensymbol.
- [ ] **hu3** Kompass stimmt: Mit der Karte (M) vergleichen: wohin „N“ zeigt, liegt auf der Karte Norden. Beim Drehen läuft der Streifen flüssig mit.
- [ ] **hu4** Statuskreise ohne Erklärung: Hunger, Durst, Temperatur, Nässe, Müdigkeit – sind die Symbole klar? Ein Kreis leert sich von oben, unter einem Viertel leuchtet er rot (z. B. lange nichts essen).
- [ ] **hu5** Zahlen an den Leisten: „100 / 100“ rechts neben Leben und Ausdauer – willst du die Zahlen behalten oder lieber ohne?
- [ ] **hu6** Schrift: Zahlen und Titel in Oswald, Text in Source Sans – wirkt Oswald „zu modern“ (HUD-Vorgabe §5 Punkt 5)?
- [ ] **hu7** Dichte Schlank: `ke * AshSetDensity 1`: Meldung oben, Platznamen, Rezeptzeile und die leeren Schnellplätze verschwinden, die Statuskreise erscheinen nur kurz bei Änderungen. Angenehm? Nach Play-Neustart bleibt Schlank, `ke * AshSetDensity 0` stellt Voll zurück.
- [ ] **hu8** Dichte Aus: `ke * AshPreviewDensity 2`: nur der Punkt in der Mitte, der Hinweis und die Gegner-Leiste bleiben. Brauchst du dafür eine eigene Taste?
- [ ] **hu9** Gruppe im Koop: Links unter den Statuskreisen steht der Mitspieler mit Namen und grüner Leiste (sein Leben); schläft er, erscheint ein Mond. Beim Mitspieler steht der Host.
- [ ] **hu10** Gegner-Leiste: Über Banditen steht „Name · Stufe“ mit schmaler Leiste, nur bei Lock-on (mittlere Maustaste) oder kurz nach einem Treffer. Stört das, fehlt sie dir sonst?
- [ ] **hu11** Schnellleiste 9 + Lichtplatz: Tasten 1–6 wählen wie bisher; 7, 8, 9 wählen die Plätze 7–9. Die Fackel in den abgesetzten Platz rechts legen: F nimmt sie in die Hand, noch einmal F geht zurück zum vorigen Platz. Leer zeigt der Platz eine blasse Fackel und „Fackel oder Laterne“.
- [ ] **hu12** Log unten links: Steine aufheben: „+ 3× Stone“ mit Symbol (Namen aus ESRPG noch englisch); an der Werkbank etwas herstellen: „+… Erfahrung Holz“. Die Zeilen verschwinden nach einigen Sekunden.
- [ ] **hu13** Hinweise: Eine Kiste anschauen: in der Mitte unter dem Punkt „[E] Open Crate“ im Kasten. Unten rechts: am Bett „E Schlafen · überspringt die Nacht“ (abends) bzw. „E Ausruhen“ (tags), im Wasser „Leer Auftauchen“, mit Lock-on „Alt Rolle“. Passt das?
- [ ] **hu14** 21:9 auf deinem Monitor: Play im Vollbild auf dem Breitbild-Monitor: alles mit gleichem Randabstand, nichts abgeschnitten, die Mitte frei.

## Fenster 1 (Inventar, Tagebuch, Karte, Herstellen)

Vorlage: Vorschläge 17/18/19/20 der Seite „Ash Interface Fenster“, Werte in `docs/proposals/2026-10-06-interface-vorgabe-fenster.md`
§1–§5. Kontrollbilder (1920 × 1080, Task 4): `inventar.png`, `inventar-zauberbuch.png`, `inventar-tooltip.png`, `tagebuch.png`,
`karte.png`, `herstellen-figur.png`, `herstellen-werkbank.png`, `herstellen-lagerfeuer.png` unter `docs/tests/bilder/interface/`.
Eine Demo-Quest für das Tagebuch startet `ke * AshTestQuest` (Konsole im Play-Fenster).

- [ ] **fe1** Anordnung Inventar: links Raster (5 breit) mit Knöpfen Benutzen · Fallenlassen · Herstellen, Mitte Figur mit Kopf/Brust/Hände/Beine/Füße/Rucksack rechts daneben, rechts Beruf, Leben/Ausdauer und Werteliste. Wie Vorschlag 17? Fehlen dir die linken Plätze (Waffe, Werkzeug, Fernwaffe, Köcher – gibt es in ESRPG nicht, Waffen liegen in der Schnellleiste)?
- [ ] **fe2** Lesbarkeit: Fenstername, Reiter, Werte, Fußzeile auf dem abgedunkelten, unscharfen Hintergrund gut lesbar? Zu dunkel oder zu hell?
- [ ] **fe3** Tasten: Tab öffnet das Inventar und schließt jedes Fenster, J Tagebuch, M Karte, Esc schließt; I im offenen Inventar schließt es, J aus dem Inventar wechselt direkt. Fühlt sich das natürlich an?
- [ ] **fe4** Reiter mit Q/E: im Inventar Rucksack ↔ Zauberbuch (Zauberbuch zeigt nur „kommt mit Paket 10“), an der Werkbank Herstellen ↔ Reparieren; auch per Klick. Kein Emote-Menü dabei.
- [ ] **fe5** Inventar-Logik wie vorher: Stapel ziehen, ausrüsten (Rechtsklick), aus dem Inventar in die Schnellleiste und zurück, nach draußen ziehen = fallen lassen. Enter auf einem überfahrenen Platz benutzt ihn, R lässt ihn fallen, C blendet die Werteliste aus/ein.
- [ ] **fe6** Bauteile farblich abgesetzt: ein Holzfundament (ocker) und eine Steinwand (schiefer) im Inventar, in der Schnellleiste und in der Rezeptliste – erkennst du sie auf einen Blick?
- [ ] **fe7** Tooltip: über einem Gegenstand erscheint der Tooltip im dunklen Ash-Kasten mit Goldlinie. Passt das?
- [ ] **fe8** Tagebuch: `ke * AshTestQuest`, dann J: links „Nebenquests“ mit der Quest und Rauten (gefüllt = erledigt), Mitte Kennzeile, Ziele, Belohnung (Platzhalter bis Paket 12), Knöpfe Verfolgen · Auf der Karte, rechts Titel und Erzähltext. F schaltet Verfolgen. Vermisst du den Kartenausschnitt?
- [ ] **fe9** Karte als Pergament: M zeigt die Karte in Grün-Sepia mit Vignette; Legende unten links schaltet Orte; unten rechts der Maßstab „500 Schritt“. Gefällt dir das Pergament?
- [ ] **fe10** Orte auf der Karte (im Tal, L_AshValley): unbekannte Orte gedimmt mit „?“, nach einem Besuch mit Namen; Überfahren zeigt unten den Infokasten. (Auf L_AshTests liegen die Orte außerhalb der Karte.)
- [ ] **fe11** Herstellen an der Figur: Tab, dann Knopf „Herstellen“: Rezepte in Gruppen (Werkzeug, Waffen, … Fundamente, Wände …), Statuszeile grün „Alle Teile da“ oder rot „Holz fehlt 2“, rechts Qualität. Ist der Weg über den Knopf in Ordnung oder willst du eine eigene Taste?
- [ ] **fe12** Herstellen an der Werkbank: Reiter Herstellen · Reparieren; im Reiter Reparieren das Inventar links und das Werkbank-Fach mit den Knöpfen Reparieren / Alle reparieren rechts. Reparieren geht wie vorher?
- [ ] **fe13** Herstellen am Lagerfeuer: Reiter Herstellen · Lager; im Lager Inventar und Brennstoff-/Kochfächer; die Brennstoffleiste zeigt an/aus.
- [ ] **fe14** Anheften: Rezept wählen, F (oder Knopf Anheften): rechts im HUD steht „Name · n von m Zutaten“; zweites F (Knopf heißt dann „Lösen“) nimmt es weg. Brauchbar?
- [ ] **fe15** Koop: beim Mitspieler zeigt sein Inventar seine Werte (Hunger, Nässe, Müdigkeit) und sein Rucksack, nicht die des Hosts.
- [ ] **fe16** Behälter-Fenster: Werkbank-Fach, Brunnen („Behälter füllen“) und Wasserfass in Ash-Optik mit deutschem Titel, Knöpfe im Ash-Stil.

## Menüs (Hauptmenü, Figurwahl, Pause, Einstellungen, Koop, Slice-Ende, Ladebildschirm)

Hauptmenü-Karte erst nach dem nächsten Editor-Start als Spielstart (Ash/Config/DefaultEngine.ini: GameDefaultMap = L_AshMainMenu, GameInstanceClass = BP_AshGameInstance). Im Editor: Karte **L_AshMainMenu** öffnen, ▶ (1 Spieler). Slice-Ende auf L_AshTests über die Konsole: `ke * AshTestSliceEnd`.

- [ ] **me1** Band-Optik: links das dunkle Band (518 px) mit Siegel, „ASH“ und „Arbeitstitel · Slice 0.1“, rechts das Siegelbild, das ganz langsam wandert. Gefällt dir das Bild als Startbild, oder lieber später eine Kamerafahrt (P1)?
- [ ] **me2** Liste: Weiterspielen (gedimmt ohne Spielstand, sonst „letzter Spielstand: …“), Neues Spiel, Laden, Koop beitreten, Einstellungen, Beenden. Beim Überfahren Goldbalken links und Gold-Schrift; Beenden fragt nach.
- [ ] **me3** Figurwahl: Neues Spiel → Kasten „Deine Figur“ mit zwei Kacheln Mann/Frau (Frau trägt vorerst dieselbe Gestalt, „Figur folgt“), gewählt mit Goldrahmen; Zurück · Ins Tal. Reicht dir das für den Slice?
- [ ] **me4** Ins Tal: nach „Ins Tal“ kommt der Ladebildschirm mit einem der drei Bilder (Wald, Archiv, Gebirge) und einem Tipp unten, danach startest du im Tal.
- [ ] **me5** Laden: Laden zeigt die ESRPG-Spielstandliste im Ash-Stil im Band; Zurück führt wieder zur Liste.
- [ ] **me6** Pause allein: Esc im Spiel – Band links ohne Siegel, Chip „Spiel läuft weiter“, die Welt läuft wirklich weiter (Tageszeit, Gegner). Weiter/Esc schließt.
- [ ] **me7** Pause im Koop: Gruppe „2 von 4“ mit euren Namen und dem Ort, zwei Zeilen „Platz frei“; beim Freund sind Speichern und Laden gedimmt mit „nur der Host“. Verständlich?
- [ ] **me8** Pause-Sprünge: Tagebuch, Karte, Fertigkeiten und Berufe öffnen direkt das Fenster; Hauptmenü fragt nach und führt zurück ins Hauptmenü.
- [ ] **me9** Einstellungen „Spiel“: zwölf Zeilen (HUD-Dichte … Lumen) mit ‹ › und Erklärkasten rechts samt „Standard: …“; jede Änderung wirkt sofort (Dichte, Lumen, Sichtfeld beim nächsten Kamerawechsel). Fehlt dir eine Einstellung?
- [ ] **me10** Standardwerte: „Standardwerte“ setzt nur die Zeilen der offenen Seite zurück; Reiter Grafik zeigt Lumen, Wetter-Effekte, Bildschirmtropfen. Die Seiten Anzeige, Ton, Steuerung folgen (Hinweis im Kasten).
- [ ] **me11** Koop beitreten: Kasten „Koop · Welten“ mit der Sitzungsliste; dein Freund sieht deine Welt und kann beitreten (Welt eröffnen und beitreten in unter 2 Minuten?).
- [ ] **me12** Welt eröffnen: Spieler 2–4, Tageslänge 30/60/90, Wetter-Häufigkeit, Sturm; Start eröffnet die Welt als Host. (Welt-Werte werden gemerkt; die Übergabe an das Wetter folgt.)
- [ ] **me13** Verbindungsfehler: Host beendet die Welt → beim Freund Hauptmenü mit Kasten „Der Host hat die Welt beendet.“
- [ ] **me14** Slice-Ende: `ke * AshTestSliceEnd` – Welt abgedunkelt und unscharf, nacheinander Titel „Ende des Slices“, Siegel, Text, „Danke fürs Testen.“, dann Rückmeldung geben · Weiterspielen · Hauptmenü. Passt der Text?
