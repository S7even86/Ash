# Roadmap Ash

Wohin das Spiel geht und in welcher Reihenfolge. Einzelne offene Punkte stehen in [STAND.md](STAND.md), nicht hier. Den Kapitel-Stand trägt jeder Chat an seinem Ende nach (Skill `unterlagen-ablage`), den großen Abgleich macht `projekt-aktualisieren` auf Zuruf. Übersichtsseite: https://claude.ai/artifact/8An4ebYrMporyn7kJSB477

## Auf einen Blick

```
Etappe 1  Umzug auf UMPS   ──►  M0 Koop spielbar ──► M1 Ash-Schleife ──► M2 Gleichstand
Etappe 2  Slice bauen      ──►  Freundes-Test (Tag slice-01)
Etappe 3  Nach dem Slice   ──►  Hauptspiel Kapitel 1, Ausbau, Release auf Steam
```

**Stand 15.11.:** M0 ist erreicht. Menüs (U4b), Figur (U5) und Speicher-Umbau samt Hauptmenü sind gebaut und von Claude selbst geprüft; es fehlen S7evens Handtests (11 Punkte, dazu 17 für zwei Rechner) und das Einschalten der getrennten Charakter-Datei. Danach Schaden und Nahkampf mit GASP, erst dann Bauen und Welt (S7even 09.11.).

**Regel:** Ein Kapitel baut, kein neues ohne Handtest des vorigen ([Entscheidung 0010](decisions/0010-arbeitsweise-kapitel.md)).

## Ziel

Der Vertical Slice „Der verschwundene Auftraggeber“: ein bis vier Spieler spielen die Questkette in zwei bis drei Stunden im Koop durch, in einem Waldtal, und es macht Spaß. Dazu gehören Überleben, Sammeln, Herstellen, Bauen, Kampf gegen Banditen und Tiere, ein General als Gegner und der Prolog der Hauptgeschichte. Vorlage: [Slice-Entwurf v2](superpowers/specs/2026-09-28-ash-slice-v2-design.md).

## Etappe 1: Umzug auf UMPS bis zum Gleichstand

Begründungen, Abhängigkeiten, Aufwand: [Entwurf Roadmap spielbar](superpowers/specs/2026-11-05-roadmap-spielbar-umps-design.md).

### Fertig

| Kapitel | Ergebnis | Bericht |
|---|---|---|
| U1 Probe | UMPS läuft mit zwei Spielern im Editor (Handtest 9/9, 04.11.) | [Bericht](analysis/2026-11-04-umps-u1-bericht.md) |
| U2 Aufräumen | Ash-Ordner statt Paket-Ordner (10/10, 04.11.) | [Bericht](analysis/2026-11-04-umps-u2-bericht.md) |
| U3a Gegenstände | Rohstoffe und Gegenstände mit Ash-Namen (05.11.) | [Bericht](analysis/2026-11-05-umps-u3a-bericht.md) |
| M0 Koop spielbar | zu zweit fällen, sammeln, herstellen, bauen, kämpfen, speichern (05.11.); Packen später, Steam mit echtem Konto ungeprüft | [Bericht](analysis/2026-11-05-m0-bericht.md) |
| U4a Spiel-Fenster | Inventar, Herstellen, Kisten, HUD im Ash-Stil (06.11.) | [Bericht](analysis/2026-11-06-u4a-bericht.md) |
| Fenster im Stil A3 | Rahmen, Ecken, Titel wie die Menüs (09.11., 26 von 29 Punkten passen) | [Bericht](analysis/2026-11-09-u4a-a3-bericht.md) |

### Läuft oder wartet auf Handtest

| Kapitel | Stand | Unterlagen |
|---|---|---|
| U4b Menüs | gebaut (09.11.), nach Profi-Prüfung nachgebessert (14.11., ed64–ed75, 52/52), Tests abgearbeitet und Fehler behoben (15.11., pt4–pt8); Handtest: 11 Punkte für S7even, 17 für zwei Rechner Aus dem Feinschliff 17.11. übernommen (Übersetzungsrunde): Begriffe vereinheitlichen (Host/Gastgeber, Können/Fertigkeiten, Quest/Aufgabe, ABBRECHEN/NEIN, kg/KG), „Truhe“/„Lager öffnen“ → „Kiste“ nach S7evens Ja, Tippfehler „Night Vission“/„Medieval water Bag“, fest eingebaute Rückfrage „Repair all damaged items?“ ([Prüfbericht](analysis/2026-11-16-oberflaeche-feinschliff-pruefbericht.md)). | [Bericht](analysis/2026-11-08-u4b-bericht.md), [Übergabe 14.11.](analysis/2026-11-14-uebergabe-tests-offen.md), [Tests 15.11.](analysis/2026-11-15-pruefung-tests-menue-figur.md) |
| U5 Figur (MetaHuman) | gebaut (09.–14.11.), Bau-Chat am 14.11. beendet; Kleidung, Inventar-Vorschau und Lager-Figur nachgebessert, Lobby-Aussehen am 15.11. geprüft. Offen: Ich-Sicht ohne Kopfschatten (gesperrte Datei), Koop-Haare auf zwei Rechnern, Handtest Aus dem Feinschliff 17.11. übernommen: Handtests 125–128 (Kamera Ich-Sicht, Kopf nach Backpack, Kleidung braucht S7evens Beschreibung, Kamera nach Tod in Dritter Person) auf der [Handtest-Seite](https://claude.ai/artifact/SgTFrrkkXQ5sgTzCgcfkUp); V-Sprung: Kamera kurz bis 39 cm daneben; V halten wechselt im Standalone die Ansicht nicht; Standalone startet in Dritter Person. | [Abschluss](analysis/2026-11-11-u5-ueberwacher-abschluss.md), [Plan](superpowers/plans/2026-11-05-u5-figur.md) |
| Speicher-Umbau und Hauptmenü | Charakter und Welt getrennt speichern, Sicherungen, atomares Speichern, Kopf-Slot, Höchstzahl, Sichtbarkeit je Welt gebaut (10.–13.11.); Hauptmenü mit Worlds, Characters, Lager, Aussehen, Join Co-op, Landing gebaut (11.–14.11.). Offen: Schalter `AshCharakterDateiAn` einschalten (S7even), Handtest, zwei Rechner ([Plan Hauptmenü](superpowers/plans/2026-11-10-hauptmenue-umbau.md), [Plan Anschluss](superpowers/plans/2026-11-11-menue-speicher-anschluss.md)) | [Entwurf](superpowers/specs/2026-11-10-charakter-welt-trennung-design.md), [Plan](superpowers/plans/2026-11-10-speicher-umbau.md) |

Zum Speicher-Umbau: mehrere Charaktere je Spieler, erst Charakter, dann Welt; Welt auf Host oder später Server; Quests getrennt in Welt und persönlich; 10 Sicherungen je Welt und Charakter (Vorbild Enshrouded). Betrifft Charakterwahl, Weltwahl und das UMPS-Speichern. Reihenfolge entschieden: MetaHuman, Charakter-Editor, Speicher-Umbau, Hauptmenü.

### Als Nächstes

Ideen aus der ReaAnalyse (Enshrouded, Crimson Desert) sind je Kapitel eingeplant; der Bau-Chat liest beim Start die [Einplanung](analysis/2026-11-15-reaanalyse-einplanung.md) (betrifft Schaden an einer Stelle, Block und Parade, Taumeln, S2, S3, S4, Tiefe nach M1, P1.5, P1.9).

**Werte-Formeln (S7even 15.11., entschieden):** Jeder Wert kommt aus einer Formel mit Parametern ([Entwurf](superpowers/specs/2026-11-15-werte-formeln-design.md), Rechner `Tools/ash_tables/formeln_pruefung.py`). Schadensweg wie Crimson Desert, Krit 5 % / +150 %, Rüstung als Minderung in % (Leinen 10 bis Platte 55 %), Waffen und Gegner +18 % je Stufe, Gegner fest je Ort, Koop mit mehr Leben und mehr Gegnern, Erfahrung 1000 × (1 + 0,25 × (Stufe − 1)). Die Zuordnung aller Ideen 1–60 steht dort in Abschnitt 10 und unten an den Kapiteln.

Nach Spielgefühl gegliedert, jedes Kapitel etwa ein halber bis ein Bautag und mit eigenem Handtest (S7even 11.11.) (Stunden aus den Plänen, noch nicht neu geschätzt). Reihenfolge der Gruppen: Kämpfen, Bewegen, Bauen, Welt, dann **M1**; danach Tiefe, Tester-Build, **M2**. Handtest je Kapitel nach Regel 0010; ob kleine Kapitel einen Handtest teilen dürfen, entscheidet S7even.

**Oberfläche** (eigenes Kapitel, S7even 15.11.; Platz in der Reihenfolge legt S7even fest): Schriftgrößen der Menüs neu festlegen (am 15.11. ×1,35, „schon fast zu groß“), „Text size“ auch für Menüs, Layout je Auflösung anhand der Bilderseite (1280×720 bis 3440×1440, Urteile von S7even), Rucksack-Fächerzahl passend zur Spaltenzahl, Controller in Menüs vor Steam Deck. [Plan Feinschliff](superpowers/plans/2026-11-16-oberflaeche-feinschliff.md) (16.11., 8 Aufgaben aus der Bildschirm-Probe). S7even 16.11.: Knöpfe und Schrift generell zu groß. Alles dafür gesammelt in der [UI-Feintuning-Sammlung](analysis/2026-11-16-ui-feintuning-sammlung.md) (Bilder aller Fenster in 8 Auflösungen, 4 Prüferberichte, offene Punkte).

**Kämpfen** ([Schaden](superpowers/specs/2026-11-02-schaden-eine-stelle-design.md), Aufgaben g11–g15 im [Plan U6](superpowers/plans/2026-11-05-u6-ash-eigenes.md), [Übergabe Probe](analysis/2026-11-08-uebergabe-probe-harte-teile.md))
- Probe der harten Teile: Beleg, dass Ash-Nahkampf und Kleidung am MetaHuman auf UMPS laufen (höchstens 2 Bautage)
- Schaden an einer Stelle: alle Schadens-, Rüstungs- und Haltbarkeitswerte aus einer Tabelle; dazu `AC_AshVorteile` (vorgezogen aus S4), Schadensweg, Waffenleiter, Rüstung in %, Krit, Gegner nach Stufe, Rang und Spielerzahl, Reparatur; Spieler-Werte: Leben und Ausdauer mit +3 % je Stufe, Ausdauer-Kosten, -Erholung und Pausen, Leben-Erholung nur satt (Ideen 2–6, 8, 9, 21, 22, 46)
- Kombo-Fenster und schwere Kombo (8 h); Kombo-Bonus als Boni-Quelle
- Block und Parade ohne Schild (6 h); Ereignisse für Vorteile (7), unsichtbarer Wucht-Balken (42)
- Taumeln mit Kamerastoß (5 h)
- Lauf- und Schleich-Angriff (3 h); Schleichangriff +900 %
- Hinrichtung (6 h); bei vollem Wucht-Balken, +500 %
- Feinschliff der Waffen (6 h)

**Bewegen** ([Bewegungs-Sichtung](analysis/2026-11-09-bewegung-metahuman-vergleich.md), Empfehlung 9–12 Bautage mit dem Kampf)
- GASP als Grundart: Gehen, Laufen, Springen am MetaHuman (S7even 10.11.); dazu Fuß-Ausgleich am Hang (S7even 15.11.)
- Bewegungsarten tauschen: je Art die beste Quelle einsetzen (Klettern, Schwimmen); Ausdauer-Kosten kommen aus Kapitel Schaden

**Bauen** ([Schritte](superpowers/plans/2026-11-05-u3b-bauen-schritte.md))
- Hausteile anlegen: Häuser aus Ash-Teilen, Gruppe für Gruppe
- Aufwerten der Bauteile
- Rückgabe beim Abriss und Fahne als Land-Anspruch
- Platzierbares: Betten, Stationen, Dekoration
- Bauen mit Ergebnis und Grund, Sperrzonen, Vorschau in drei Farben, Grenzen je Basis, Anbindung (Ideen 53–57)
- Testkarte und Handtest Bauen

**Welt** ([Schritte](superpowers/plans/2026-11-05-u6a-schritte.md))
- Fällen und Abbauen mit Ash-Holzgruppen: Bäume, Felsen, Tierbeute (8 h)
- Sammelpflanzen: 37 Pflanzen mit Beute (5 h)
- Ställe nach UMPS-Züchten: Holzstall, Futtertrog, 15 Nutztiere (9 h)
- Tester-Karte füllen: Beute, Pflanzen, Tiere, Gegner auf `L_AshWorld`, nur in Spielernähe
- **M1 Ash-Schleife:** der ganze Ablauf von M0 mit Ash-Inhalt, -Fenstern und -Häusern, spätestens rund 21 Bautage nach M0

**Tiefe nach M1** ([Plan U6](superpowers/plans/2026-11-05-u6-ash-eigenes.md))
- Sonderformen: Dachschrägen, Ecken, übrige 61 Bauteile
- Verderben (10 h)
- Baupläne und gelernte Rezepte (10 h); Kartennebel und Rezepte reisen mit dem Charakter, Rezepte ab Berufsstufe, Rezept zeigt Fundort (Ideen 11, 12, 28)
- Traglast: über der Grenze langsamer, nie gesperrt (Idee 18)
- Stationsstufen (4 h)
- Weitere Pfeilarten (5 h)

**Tester-Build** ([Plan](superpowers/plans/2026-11-05-tester-build.md))
- Startkarten und Paketspuren entfernen (6 h)
- Steam und Koop wie im alten Build (4 h)
- Packen und Prüfen im Paket allein (6 h)
- Koop mit dem Freund über Steam, Weitergabe an die Tester (3 h plus Termin)
- Sitzungsrollen beim Beitreten zusammen mit „Rechte an Bauten“ (Idee 50)
- **M2 Gleichstand:** gepacktes Spiel, erster Koop über Steam, rund 31–37 Bautage nach Start von M0

Eigene Runden nach Wunsch von S7even, vor Schaden/Nahkampf möglich: Kisten (drei Truhen aus dem alten Ash) und Übersetzung.
- **U4b Nachtrag Einstellungen** (Idee 39): Stärke des Bildschirmschüttelns, Schadenszahlen an/aus (Standard aus), Helm verstecken, Textgröße, Spinnen verstecken, Stimme und Text getrennt.
- **Übersetzung Deutsch nachziehen** (S7even 14.11., später): Game.locres ist vom 09.11., fast alle neueren Menütexte bleiben auf Deutsch englisch. Ablauf: Gather, `Tools/po_fuellen.py`, Import, Compile; danach deutsche Bögen aller Fenster prüfen (Werkzeuge `Tools/ed57_*`/`ed58_run.py`) und fest eingetippte Texte finden, die nicht über ST_AshUI laufen.

### Was aus den alten ESRPG-Kapiteln 1–17 wird

Lesart vom 08.11., von S7even nicht einzeln bestätigt (alte Tabelle: [Archiv](archiv/2026-11-08-roadmap-esrpg-kapitel.md)).
- **Steckt in Etappe 1:** Bogen (fertig, Pfeilarten in U6b), Schwert und Schaden, Stein/Erz/Kadaver, Werkzeuge, Bauen/Flagge/Speichern (Speichern und Koop liefert UMPS), Figuren/Charaktererstellung/Kleidung, Tiere, Farming, Stationen (schon in U3a/U4a).
- **Steckt in Etappe 2:** Ausdauer und Müdigkeit, Gegner-KI, Klettern und Überspringen (S3), Wetter.
- **Entfällt vorerst:** Ernte-Animationen (UMPS kann Fällen und Abbauen schon).

## Etappe 2: Slice bauen

Startet nach M2. Jedes Kapitel endet mit einem Handtest im Koop. Einzelheiten: [Slice-Entwurf v2](superpowers/specs/2026-09-28-ash-slice-v2-design.md); den Aufwand schätzt jedes Kapitel bei seinem Start.

| Nr | Kapitel | Was danach geht |
|---|---|---|
| S1 | Gegner und Wildtiere | Banditen (drei Arten), Wolf, Bär, Hirsch jagen, fliehen, kämpfen; nur in Spielernähe; feste Gegnerstufe je Ort, Koop-Anzahl ([Formeln](superpowers/specs/2026-11-15-werte-formeln-design.md) §5) |
| S2 | Zustände | Kälte durch Kleidung, Wetter, Feuer; Ausdauer und Müdigkeit spürbar; Kälte als Vorrat, Nässe, Ausgeruht mit Bedingungen, drei Nahrungsplätze, Status-Fenster, Wiederbeleben, Tod mit Rucksack im Grab (Ideen 10, 13, 16, 31–33, 35, 44; Formeln §7) |
| S3 | Klettern und Überspringen | über Zäune, Mauern, Felsen im Koop; baut auf GASP auf, kommt vor Ruine und Tal (S7even 08.11.); markierte Kletterflächen, Aussichtspunkte (Ideen 34, 38) |
| S4 | Fertigkeiten durch Nutzung | Berufe (Holzfäller, Bergmann, Jäger, Zimmermann, Schneider, Schmied) steigen beim Tun und schalten Ertrag und Rezepte frei; Quests und Töten heben die Spielerstufe, jede Stufe gibt Fähigkeitspunkte für den Baum (vier Bereiche mit je drei Richtungen: Nahkampf, Fernkampf, Allgemein, Weben/Mana ab dem Erwachen; [Vorschau](https://claude.ai/artifact/Gyc9wmKBPTmkVB9hqx5af1)) ([Entwurf](superpowers/specs/2026-11-15-fertigkeiten-mischmodell-design.md) 15.11., für den Slice entschieden; nächster Schritt Fähigkeiten-Tabelle ohne Editor); Erfahrungsformeln, Berufe 100 × 3^(Stufe − 1) (Ideen 1, 20, 24; Formeln §6, §8) |
| S5 | Weltzustand, Siegel, Mana | Siegel reparieren, Mana-Sicht nach dem Erwachen, Heilung als einziger Zauber; Fähigkeitspunkt am Siegel (Idee 23) |
| S6 | Ruine und General | Ruine als eigener Bereich, Skelett-Wache, General als Boss mit zwei Phasen; Dietriche für eine verschlossene Truhe (Idee 49) |
| S7 | Questkette, Dialoge, Dorf | „Der verschwundene Auftraggeber“ in acht Schritten, vier Dorf-NPCs, Journal, Koop-Abstimmung; Sammel-Sets, Journal Welt/persönlich, Quest-Fenster (Ideen 25–27) |
| S8 | Tal, Wetter, Politur | Waldtal statt Tester-Karte, Himmel und Wetter neu, 60 Bilder/s, Abspann mit Lizenzen |
| S9 | Freundes-Test | Fehler beheben, Tag `slice-01` |

Nur bei Bedarf: Werkzeuge Teil 2, Wasser, Schild, Kirschholz.

**Der Slice ist fertig, wenn** ein bis vier Spieler die Questkette in zwei bis drei Stunden ohne Absturz durchspielen, mit Speichern und Laden im Koop; der Kampf fordernd, aber fair ist; Siegel und Mana ohne Erklärung von außen verständlich sind; das Spiel mit 60 Bildern pro Sekunde läuft.

## Etappe 3: Nach dem Slice

Ziel: Hauptstory von etwa 40 bis 70 Stunden plus Sandbox, Steam, PC, allein vollständig spielbar, Koop mit gemeinsamer Welt. Der Release-Ablauf wird nach dem Freundes-Test entschieden. Grundlage: [Konzept V1](konzept/2026-09-28-ash-konzept-v1.md).

**Stufe P1: Hauptspiel Kapitel 1** (nach Nutzen)

| Nr | Kapitel | Was danach geht |
|---|---|---|
| P1.1 | Ordensruine als Sitz | eigene Basis mit Ausbaustufen; Gebäude als Bauplan speichern (Idee 58) |
| P1.2 | Kleine Siedlung | Bewohner mit Berufen, Wachen, Bauhilfe; glücklich mit Nahrung und geschütztem Bett (Idee 30) |
| P1.3 | Jahreszeiten | sichtbare Jahreszeiten, danach Anbau und Tierhaltung; Tiere zähmen, Gießkanne (Ideen 29, 47) |
| P1.4 | Ruf und Dialoge | Ruf bestimmt, was NPCs sagen und anbieten |
| P1.5 | Ausrüstung in der Tiefe | Qualitätsstufen, Nebenhand, Kleidungsschichten, alle Stationen; Eigenschaften (gut 1, meisterhaft 2, zufällig aus kleiner Liste), Beute-Chance (Ideen 15, 17) |
| P1.6 | Reittiere | reiten statt laufen |
| P1.7 | Zweite Region | Hochland und Schnee, mit Verderbnis |
| P1.8 | Weltreaktion | Bedrohungsstufe reagiert auf die Spieler |
| P1.9 | Reisen und Karte | Kutsche als Schnellreise, Karte aufdecken; Karte mit Nebel, Legende, Wegpunkt, Aussichtspunkte (Ideen 37, 38) |
| P1.10 | Schwierigkeitsgrade | leicht bis schwer wählbar; Welt-Regeln je Spielstand als letzter Formel-Faktor (Idee 36, Formeln §9) |
| P1.11 | Quests Kapitel 1 | weitere Generäle, der Verräter tritt auf |

**Stufe P2: Ausbau:** weitere Regionen (Sumpf, Küste, Inseln, Unterwelt), Boote, Karren/Packtiere, Schleichen/Diebstahl/Recht, weitere Völker auf MetaHuman-Grundlage, dedizierte Server, Gamepad und Konsolen, Storymitte/Finale/mehrere Enden, Hardcore-Modus, Vertonung.

**Nach dem Slice, ohne feste Stelle:** Fokus und Waffen-Spezialangriffe (Idee 43), Angeln als eigenes Werkzeug-Kapitel (Idee 48).

**Begleitend, ohne feste Stelle:** Schild zum Schwert, Kirschholz, Halterungen auf drei Sockeln, vollständige englische Übersetzung. Kleinere Ideen: `brainstorming/`.

**Im Konzept noch offen** (V1 §48): Zahl der Siegel, alle Namen, maximale Koop-Zahl, Zauberliste, Berufe-Liste, Zahl der Völker, Endgame, Zahl der Story-Kapitel.

## Begriffe

- **UMPS:** das gekaufte Survival-Gerüst, liefert Technik (Koop, Speichern, Fällen, Bauen); Ash liefert Aussehen und Inhalt ([Entscheidung 0011](decisions/0011-umps-als-grundlage.md)). Gebaut wird in `H:\ASH`, die Unterlagen bleiben hier.
- **U1–U6:** Umzugs-Kapitel. **M0, M1, M2:** Meilensteine, an denen das Spiel als Ganzes geprüft wird.
- **Gleichstand:** Ash 2 kann mindestens alles, was der alte Tester-Build vom 03.11. konnte.
- **Slice:** kleines, fertiges Stück des echten Spiels. **Bautag:** 8 Stunden Editor-Arbeit ohne Wartezeit auf Handtests.

## Letzte Pflege

- 15.11.2026 abends: Werte-Formeln entschieden, alle Ideen 1–60 aus der ReaAnalyse den Kapiteln zugeordnet.
- 15.11.2026: Stand auf 15.11. (Menüs, Figur, Speicher gebaut und selbst geprüft, Handtests offen); U5 und Speicher-Umbau nachgetragen; STAND gekürzt.
- 11.11.2026: „Als Nächstes“ in kleine Kapitel geteilt und nach Spielgefühl gegliedert (Kämpfen, Bewegen, Bauen, Welt, Tiefe, Tester-Build); Roadmap neu gegliedert, Speicher-Umbau als eigene Zeile.
- 10.11.2026: U5-Stand nachgetragen, Bewegungs-Entscheidung (GASP als Grundart), Charakter-Welt-Trennung als neues Thema.
