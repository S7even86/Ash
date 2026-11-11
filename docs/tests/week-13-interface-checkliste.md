# Testlauf Interface – HUD „Hexer-Grundriss“ (Paket 13)

> **Stand 10.10.2026:** über die Abnahme-Seite (Blöcke 5–8) geprüft und nachgebessert; offen nur Block 8 (Koop mit zwei Fenstern, Host beendet Welt, Esc im Standalone, Hammer per Klick), danach Tag. Englisch später. Haken unten nicht nachgetragen.

Klick-Seite: „Ash Testlauf Interface“ (baut der Controller). Karte L_AshTests_V2, Play mit 2 Spielern als Listen Server.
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
**Achtung (Review 07.10.):** Actor-Tags werden nicht repliziert – Paket 7e, 8 und 12 müssen die Tags auch auf dem Client setzen (Klassen-Standardwert, oder Client-RPC/OnRep), sonst sieht nur der Host die Marker.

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
§1–§5. Kontrollbilder (1920 × 1080, Task 4): `inventar.png`, `inventar-tooltip.png`, `tagebuch.png`,
`karte.png`, `herstellen-hand.png`, `herstellen-werkbank.png`, `herstellen-lagerfeuer.png` unter `docs/tests/bilder/interface/`;
seit der Inventar-Fassung 2 (08.10.) dazu `inventar-filter.png`, `berufe.png`, `zauberbuch.png` (Vorschau: `docs/archiv/vor-umps/tests/seiten/ash-inventar-vorschau.html`).
Eine Demo-Quest für das Tagebuch startet `ke * AshTestQuest` (Konsole im Play-Fenster).

- [ ] **fe1** Anordnung Inventar (Fassung 2): links Filterzeile + Suchfeld, Raster (5 breit, Symbole kleiner), Knöpfe Fallenlassen · Zerstören · Sortieren, darunter Gewichtsleiste mit Zahl und Münzen; Mitte die Silhouette als dünner Umriss mittig im Fenster, links Kopf/Brust/Hände/Beine/Füße, rechts Halskette/Ring 1/Ring 2 (gedimmt, Tooltip „Kommt mit der Siegelkette.“) und Rucksack; rechts Spielername, Leben/Ausdauer mit Zahl, Werte mit Symbol (ohne Gewicht). Wie die Vorschau?
- [ ] **fe2** Lesbarkeit: Fenstername, Reiter, Werte, Fußzeile auf dem abgedunkelten, unscharfen Hintergrund gut lesbar? Zu dunkel oder zu hell?
- [ ] **fe3** Tasten: Tab öffnet das Inventar und schließt jedes Fenster, K Fertigkeiten, J Tagebuch, M Karte, Esc schließt; I im offenen Inventar schließt es, J aus dem Inventar wechselt direkt. Die Kopfzeile zeigt nur noch den Fenster-Ring (kein Gewicht, keine Münzen, kein Beruf, kein Kreuz). Fühlt sich das natürlich an?
- [ ] **fe4** Fenster-Ring mit Q/E (nur bei offenem Fenster): Inventar · Herstellen · Berufe · Fertigkeiten · Tagebuch · Karte · Zauberbuch, Q/E wechselt zum Nachbarn (Zauberbuch ↔ Inventar läuft rund), Klick auf einen Ring-Reiter springt; Berufe = die drei Berufe mit Stufe und Fortschritt, Fertigkeiten ohne Berufe-Block, Zauberbuch = Zauberliste mit Karte. Auch an Werkbank und Lagerfeuer gibt es keine eigenen Reiter mehr, Q/E geht dort ebenfalls durch den Ring. Kein Emote-Menü dabei.
- [ ] **fe5** Inventar-Logik wie vorher: Stapel ziehen, ausrüsten (Rechtsklick), aus dem Inventar in die Schnellleiste und zurück, nach draußen ziehen = fallen lassen. Enter auf einem überfahrenen Platz benutzt ihn, R lässt ihn fallen. Neu: Entf (oder Knopf Zerstören) fragt „Wirklich zerstören? …“ – Enter zerstört den Stapel, Esc bricht ab; F (oder Knopf) sortiert nach Kategorie und Name, Stapel bleiben; Filter-Symbole (Tooltip zeigt den Namen) und Suche dunkeln nicht passende Fächer ab.
- [ ] **fe6** Bauteile farblich abgesetzt: ein Holzfundament (ocker) und eine Steinwand (schiefer) im Inventar, in der Schnellleiste und in der Rezeptliste – erkennst du sie auf einen Blick?
- [ ] **fe7** Tooltip: über einem Gegenstand erscheint der Tooltip im dunklen Ash-Kasten mit Goldlinie. Passt das?
- [ ] **fe8** Tagebuch: `ke * AshTestQuest`, dann J: links „Nebenquests“ mit der Quest und Rauten (gefüllt = erledigt), Mitte Kennzeile, Ziele, Belohnung (Platzhalter bis Paket 12), Knöpfe Verfolgen · Auf der Karte, rechts Titel und Erzähltext. F schaltet Verfolgen. Vermisst du den Kartenausschnitt?
- [ ] **fe9** Karte als Pergament: M zeigt die Karte in Grün-Sepia mit Vignette; Legende unten links schaltet Orte; unten rechts der Maßstab „500 Schritt“. Gefällt dir das Pergament?
- [ ] **fe10** Orte auf der Karte (im Tal, L_AshValley): unbekannte Orte gedimmt mit „?“, nach einem Besuch mit Namen; Überfahren zeigt unten den Infokasten. (Auf L_AshTests_V2 liegen die Orte außerhalb der Karte.)
- [ ] **fe11** Herstellen von Hand (Tab, dann E): links Filterzeile (Symbole mit Namen beim Überfahren, Suchfeld) über den Rezepten in Gruppen, Statuszeile grün „Alle Teile da“ oder rot „Holz fehlt 2“, rechts Qualität; Mitte „Dein Rucksack“ mit 7 Spalten, die Zutaten des gewählten Rezepts grün umrandet, darunter Gewicht und Münzen; rechts das Rezept mit Bild, Beschreibung, Zutaten „Vorrat / Bedarf“, Menge − / + und Dauer, Knöpfe Herstellen und Anheften, darunter die Werte in einer Zeile. Kein Stationskasten, keine Warteschlange. Passt das zur Vorschau (Bild `herstellen-hand.png`)?
- [ ] **fe12** Herstellen an der Werkbank: unter dem Rucksack der Kasten „Werkbank“ mit den Werkbank-Fächern (7 Spalten) und „… arbeitet hier“ (ohne ESRPG-Knopf „Take all“); rechts zusätzlich der Knopf Reparieren und die Warteschlange (Alle · 10 · Leeren). Beschädigten Gegenstand ins Werkbank-Fach legen, anklicken (Goldrahmen), Maus über Reparieren zeigt die Kosten, R oder Klick repariert ihn. Klappt das so (Bild `herstellen-werkbank.png`)? Ring-Reiter Berufe und zurück: die Werkbank ist wieder da?
- [ ] **fe13** Herstellen am Lagerfeuer: unter dem Rucksack der Kasten „Lagerfeuer“ mit Brennstoffzeile („Brennstoff: Holz 4 · reicht etwa 2 min“ – geschätzt aus Menge × Brennzeit, rechts brennt/aus) und den Feuer-Fächern in Rucksack-Größe (Brennstoff, Asche, Speisen, Zünden); rechts Warteschlange (Leiste über die ganze Breite, Alle · 10 · Leeren darunter), kein Reparieren. Passt das (Bild `herstellen-lagerfeuer.png`)?
- [ ] **fe14** Anheften: Rezept wählen, F (oder Knopf Anheften): rechts im HUD steht „Name · n von m Zutaten“; zweites F (Knopf heißt dann „Lösen“) nimmt es weg. Brauchbar?
- [ ] **fe15** Koop: beim Mitspieler zeigt sein Inventar seine Werte (Hunger, Nässe, Müdigkeit) und sein Rucksack, nicht die des Hosts.
- [ ] **fe16** Behälter-Fenster: Werkbank-Fach, Brunnen („Behälter füllen“) und Wasserfass in Ash-Optik mit deutschem Titel, Knöpfe im Ash-Stil.

## Menüs (Hauptmenü, Figurwahl, Pause, Einstellungen, Koop, Slice-Ende, Ladebildschirm)

Hauptmenü-Karte erst nach dem nächsten Editor-Start als Spielstart (Ash/Config/DefaultEngine.ini: GameDefaultMap = L_AshMainMenu, GameInstanceClass = BP_AshGameInstance). Im Editor: Karte **L_AshMainMenu** öffnen, ▶ (1 Spieler). Slice-Ende auf L_AshTests_V2 über die Konsole: `ke * AshTestSliceEnd`.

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

## Fenster 2 (Fertigkeiten, Dialog und Abstimmung, Handel, Setzen und Hammer, Kiste und Beute, Tod, Zauberbuch, Schlafen, Vision)

Hinweis: Punkte mit „(Verdrahtung)“ gehen erst, wenn der zweite Teil von Task 5 ins HUD eingebaut ist; vorher nur über die Testbefehle.

- [ ] **fz1** Fertigkeiten: K öffnet das Fenster „Fertigkeiten“ (Verdrahtung). Links drei Fertigkeiten gedimmt „kommt mit Paket 9“, darunter „Berufe“ mit deinen drei Berufen (Stufe rechts, grüne Leiste). Klick auf einen Beruf zeigt rechts die Karte „Stufe 3 von 10 · 45 / 70 Erfahrung“. Gut lesbar?
- [ ] **fz2** Fertigkeiten schließen: Esc schließt, K aus einem anderen offenen Fenster wechselt zu Fertigkeiten (Verdrahtung).
- [ ] **fz3** Dialog: Gespräch mit einem Händler oder Dorfbewohner – Balken oben und unten, Welt etwas dunkler, Kamera fährt in 0,6 s vor das Gesicht und beim Ende zurück (Verdrahtung). Angenehm oder zu viel Bewegung?
- [ ] **fz4** Dialog-Antworten: Nummern 1–6, gewählte Antwort gold mit Pfeil; Bedingungen klein in Versalien (z. B. „NAHKAMPF 3“), Etikett „Abstimmung“ bei Gruppen-Antworten (Verdrahtung).
- [ ] **fz5** Abstimmung (zu zweit): Kasten oben rechts „Abstimmung · einstimmig“, je Spieler eine Zeile mit grün/rot/grau, Sanduhr „noch 42 s“, zwei Knöpfe, Mauszeiger frei; die Tasten 1–6 wechseln weiter die Schnellleiste. Verständlich und fair? Test: `ke * AshTestVote` (Verdrahtung).
- [ ] **fz6** Handel: Fenster „Handel“, links dein Rucksack, rechts der Händler mit Münzen und „Albrecht · Händler“; Fußzeile „Leer Verkaufen · Enter Kaufen · F Sortieren · Esc Zurück“. Kaufen verringert die Münzen (Verdrahtung).
- [ ] **fz7** Setzen aus der Schnellleiste: Holzfundament auf einen Platz legen und benutzen – Mitte unten Name, „noch 5 im Stapel“, Tasten Leer Setzen · R Drehen · Esc Abbrechen. Fühlt sich das wie in ARK an?
- [ ] **fz8** Bauteile farblich erkennbar: Bauteil-Plätze in Inventar und Schnellleiste getönt (Holz bräunlich, Stein grau). Auf einen Blick zu sehen?
- [ ] **fz9** Ohne Flagge: roter Satz „Ohne Flagge nur Bettrolle und Lagerfeuer“ und Setzen gesperrt (kommt mit Paket 8; bis dahin erscheint der Satz nicht).
- [ ] **fz10** Hammer-Menü: Hammer auf ein gebautes Holzfundament – Kasten mit Aufheben · Zerstören · Aufwerten · Reparieren und „gibt zurück: 8 Holz“ (Verdrahtung).
- [ ] **fz11** Truhe: zwei Kästen (links Rucksack, rechts Truhe), „Alles nehmen“ gold leert die Truhe (Verdrahtung).
- [ ] **fz12** Grab: nach dem Tod am eigenen Grab „Dein Grab · …“, Kopfzeile „Inventar + Schnellleiste“, Restzeit nur wenn das Grab zerfällt; „Alles nehmen“ holt alles zurück.
- [ ] **fz13** Tod allein: Bild wird grau, Band in der Mitte, „GEFALLEN“ rot, Grabzeile mit Ort, Knopf „Aufwachen · Bettrolle“ mit „in 10 s“; nach 10 s wachst du ohne Klick auf, das Grau ist weg (Verdrahtung: Todesmenü-Klasse). Zu lang oder passend?
- [ ] **fz14** Am Boden (zu zweit): kommt mit Paket 7e – bis dahin darf der Kasten „noch 24 s · Ein Mitspieler kann dich aufhelfen“ nie erscheinen.
- [ ] **fz15** Zauberbuch: im Inventar mit Q/E auf den Reiter „Zauberbuch“ (Verdrahtung) – Heilung mit Siegel (Stufe 1, Welt-Mana 10, 5 s), fünf Zeilen „unbekannt“ gedimmt mit Schloss; rechts die Karte mit „Zieht aus der Gegend: 0,3“. Macht „unbekannt“ neugierig?
- [ ] **fz16** Schlafen: an der Bettrolle schlafen – Hinweis mit Zähler beim Schläfer, Meldung „Mara schläft · 1 von 2“ beim anderen, Blende mit Schrift „Die Nacht vergeht …“ und danach Uhrzeit-Meldung. Klar?
- [ ] **fz17** Vision: `ke * AshTestVision` – Balken, schwarz ein, drei Sätze nacheinander unten in der Mitte, HUD aus; danach HUD wieder da und Meldung „Neuer Eintrag im Tagebuch“ (Verdrahtung).
- [ ] **fz18** Englisch: Spiel auf Englisch – kein Text in diesen Fenstern läuft über seinen Kasten hinaus.
