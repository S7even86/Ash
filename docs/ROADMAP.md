# Roadmap Ash

Wohin das Spiel geht und in welcher Reihenfolge. Einzelne offene Punkte stehen in [STAND.md](STAND.md), nicht hier. Den Kapitel-Stand trägt jeder Chat an seinem Ende nach (Skill `unterlagen-ablage`), den großen Abgleich macht `projekt-aktualisieren` auf Zuruf. Übersichtsseite: https://claude.ai/artifact/8An4ebYrMporyn7kJSB477

## Auf einen Blick

```
Etappe 1  Umzug auf UMPS   ──►  M0 Koop spielbar ──► M1 Ash-Schleife ──► M2 Gleichstand
Etappe 2  Slice bauen      ──►  Freundes-Test (Tag slice-01)
Etappe 3  Nach dem Slice   ──►  Hauptspiel Kapitel 1, Ausbau, Release auf Steam
```

**Stand 11.11.:** M0 ist erreicht, Spiel-Fenster und Menüs stehen (Menü-Handtest offen). Jetzt läuft **U5 Figur** (MetaHuman, Charakter-Erstellung), parallel der **Speicher-Umbau** (Charakter und Welt getrennt). Danach Schaden und Nahkampf mit GASP, erst dann Bauen und Welt (S7even 09.11.).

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
| U4b Menüs | gebaut (09.11., Prüfung 52/52); **Handtest offen** (22 Punkte) | [Bericht](analysis/2026-11-08-u4b-bericht.md) |
| U5 Figur (MetaHuman) | läuft seit 09.11.; Überwacher-Chat am 11.11. beendet. Abgenommen: Ich-Sicht, Creator-Kern, Aussehen speichern/laden. Offen: übrige Kleidung, Koop-Haare, Mängelliste, Handtest | [Abschluss](analysis/2026-11-11-u5-ueberwacher-abschluss.md), [Plan](superpowers/plans/2026-11-05-u5-figur.md) |
| Speicher-Umbau | Charakter und Welt getrennt speichern; Bau-Chat bei Aufgabe 3 (Einparken) | [Entwurf](superpowers/specs/2026-11-10-charakter-welt-trennung-design.md), [Plan](superpowers/plans/2026-11-10-speicher-umbau.md) |

Zum Speicher-Umbau: mehrere Charaktere je Spieler, erst Charakter, dann Welt; Welt auf Host oder später Server; Quests getrennt in Welt und persönlich; 10 Sicherungen je Welt und Charakter (Vorbild Enshrouded). Betrifft Charakterwahl, Weltwahl und das UMPS-Speichern. Reihenfolge entschieden: MetaHuman, Charakter-Editor, Speicher-Umbau, Hauptmenü.

### Als Nächstes, in dieser Reihenfolge

Jeder Block ist in kleine Kapitel geteilt (etwa ein halber bis ein Bautag). Aufwand in Stunden aus den Plänen, noch nicht neu geschätzt. Handtest je Kapitel nach Regel 0010; ob kleine Kapitel zu einem Handtest zusammenfallen dürfen, entscheidet S7even.

**A. Probe der harten Teile** ([Übergabe](analysis/2026-11-08-uebergabe-probe-harte-teile.md))

| Nr | Kapitel | Was danach geht | Aufwand |
|---|---|---|---|
| A1 | Probe der harten Teile | Beleg, dass Ash-Nahkampf und Kleidung am MetaHuman auf UMPS laufen; Schätzung für GASP | höchstens 2 Bautage |

**B. Schaden, Bewegung und Ash-Nahkampf** (direkt nach U5; Entwurf [Schaden](superpowers/specs/2026-11-02-schaden-eine-stelle-design.md), [Bewegungs-Sichtung](analysis/2026-11-09-bewegung-metahuman-vergleich.md), Aufgaben g11–g15 im [Plan U6](superpowers/plans/2026-11-05-u6-ash-eigenes.md))

| Nr | Kapitel | Was danach geht | Aufwand |
|---|---|---|---|
| B1 | Schaden an einer Stelle | alle Schadens-, Rüstungs- und Haltbarkeitswerte aus einer Tabelle, Schreib- und Prüfskript | offen |
| B2 | Bewegung: GASP als Grundart | Gehen, Laufen, Springen mit GASP am MetaHuman (S7even 10.11.) | Empfehlung gesamt 9–12 Bautage mit B3 bis B8 und Klettern |
| B3 | Kombo-Fenster und schwere Kombo | Ash-Kombos mit Zeitfenster | 8 h |
| B4 | Block und Parade ohne Schild | Parade mit Konter | 6 h |
| B5 | Taumeln mit Kamerastoß | Treffer wirken spürbar | 5 h |
| B6 | Lauf- und Schleich-Angriff | Angriff aus dem Lauf und aus der Hocke | 3 h |
| B7 | Hinrichtung | Hinrichtungen am Boden und stehend | 6 h |
| B8 | Feinschliff der Waffen | Werte und Gefühl der Waffen angleichen | 6 h |
| B9 | Bewegungsarten tauschen | je Bewegungsart die beste Quelle (Klettern, Schwimmen) einsetzen | offen |

**C. Bauen** ([Schritte](superpowers/plans/2026-11-05-u3b-bauen-schritte.md))

| Nr | Kapitel | Was danach geht | Aufwand |
|---|---|---|---|
| C1 | Hausteile anlegen | Häuser aus Ash-Teilen, Gruppe für Gruppe | offen |
| C2 | Aufwerten | Bauteile Stufe für Stufe aufwerten | offen |
| C3 | Rückgabe und Fahne | Abriss gibt Material zurück, Fahne als Land-Anspruch | offen |
| C4 | Platzierbares | alle Platzierbaren (Betten, Stationen, Dekoration) | offen |
| C5 | Testkarte und Handtest Bauen | Plätze auf `L_AshTests`, Handtest U3b | offen |

**D. Welt** ([Schritte](superpowers/plans/2026-11-05-u6a-schritte.md))

| Nr | Kapitel | Was danach geht | Aufwand |
|---|---|---|---|
| D1 | Fällen und Abbauen mit Ash-Holzgruppen | Bäume, Felsen, Tierbeute mit Ash-Gruppen | 8 h |
| D2 | Sammelpflanzen | 37 Sammelpflanzen mit Beute | 5 h |
| D3 | Ställe nach UMPS-Züchten | Holzstall, Futtertrog, 15 Nutztiere | 9 h |
| D4 | Tester-Karte füllen | Beute, Pflanzen, Tiere, Gegner auf `L_AshWorld`, nur in Spielernähe | offen (Entwurf §5) |
| M1 | **Ash-Schleife** | der ganze Ablauf von M0 mit Ash-Inhalt, -Fenstern und -Häusern | spätestens rund 21 Bautage nach M0 (Entwurf §1) |

**E. Tiefe nach M1** ([Plan U6](superpowers/plans/2026-11-05-u6-ash-eigenes.md))

| Nr | Kapitel | Was danach geht | Aufwand |
|---|---|---|---|
| E1 | Sonderformen | Dachschrägen, Ecken, übrige 61 Bauteile | offen |
| E2 | Verderben | Essen verdirbt, Vorräte haben Frist | 10 h |
| E3 | Baupläne und gelernte Rezepte | Rezepte durch Pläne freischalten | 10 h |
| E4 | Stationsstufen | Stationen aufwerten | 4 h |
| E5 | Weitere Pfeilarten | Pfeile mit eigenen Wirkungen | 5 h |

**F. Tester-Build** ([Plan](superpowers/plans/2026-11-05-tester-build.md))

| Nr | Kapitel | Was danach geht | Aufwand |
|---|---|---|---|
| F1 | Startkarten und Paketspuren | Kartenliste, Paket-Namen aus dem Spiel entfernt | 6 h |
| F2 | Steam und Koop | Koop über Steam wie im alten Build | 4 h |
| F3 | Packen und Prüfen | Packaging-Einstellungen, Packen, Prüfung im Paket allein | 6 h |
| F4 | Koop mit dem Freund und Weitergabe | Test über Steam, Weitergabe an die Tester | 3 h plus Termin |
| M2 | **Gleichstand** | gepacktes Spiel, erster Koop über Steam | rund 31–37 Bautage nach Start von M0 |

Eigene Runden nach Wunsch von S7even, vor Schaden/Nahkampf möglich: Kisten (drei Truhen aus dem alten Ash) und Übersetzung.

### Was aus den alten ESRPG-Kapiteln 1–17 wird

Lesart vom 08.11., von S7even nicht einzeln bestätigt (alte Tabelle: [Archiv](archiv/2026-11-08-roadmap-esrpg-kapitel.md)).
- **Steckt in Etappe 1:** Bogen (fertig, Pfeilarten in U6b), Schwert und Schaden, Stein/Erz/Kadaver, Werkzeuge, Bauen/Flagge/Speichern (Speichern und Koop liefert UMPS), Figuren/Charaktererstellung/Kleidung, Tiere, Farming, Stationen (schon in U3a/U4a).
- **Steckt in Etappe 2:** Ausdauer und Müdigkeit, Gegner-KI, Klettern und Überspringen (S3), Wetter.
- **Entfällt vorerst:** Ernte-Animationen (UMPS kann Fällen und Abbauen schon).

## Etappe 2: Slice bauen

Startet nach M2. Jedes Kapitel endet mit einem Handtest im Koop. Einzelheiten: [Slice-Entwurf v2](superpowers/specs/2026-09-28-ash-slice-v2-design.md); den Aufwand schätzt jedes Kapitel bei seinem Start.

| Nr | Kapitel | Was danach geht |
|---|---|---|
| S1 | Gegner und Wildtiere | Banditen (drei Arten), Wolf, Bär, Hirsch jagen, fliehen, kämpfen; nur in Spielernähe |
| S2 | Zustände | Kälte durch Kleidung, Wetter, Feuer; Ausdauer und Müdigkeit spürbar |
| S3 | Klettern und Überspringen | über Zäune, Mauern, Felsen im Koop; baut auf GASP auf, kommt vor Ruine und Tal (S7even 08.11.) |
| S4 | Fertigkeiten durch Nutzung | Nahkampf, Fernkampf, Überleben, Handwerk steigen beim Tun; je zwei bis drei Vorteile |
| S5 | Weltzustand, Siegel, Mana | Siegel reparieren, Mana-Sicht nach dem Erwachen, Heilung als einziger Zauber |
| S6 | Ruine und General | Ruine als eigener Bereich, Skelett-Wache, General als Boss mit zwei Phasen |
| S7 | Questkette, Dialoge, Dorf | „Der verschwundene Auftraggeber“ in acht Schritten, vier Dorf-NPCs, Journal, Koop-Abstimmung |
| S8 | Tal, Wetter, Politur | Waldtal statt Tester-Karte, Himmel und Wetter neu, 60 Bilder/s, Abspann mit Lizenzen |
| S9 | Freundes-Test | Fehler beheben, Tag `slice-01` |

Nur bei Bedarf: Werkzeuge Teil 2, Wasser, Schild, Kirschholz.

**Der Slice ist fertig, wenn** ein bis vier Spieler die Questkette in zwei bis drei Stunden ohne Absturz durchspielen, mit Speichern und Laden im Koop; der Kampf fordernd, aber fair ist; Siegel und Mana ohne Erklärung von außen verständlich sind; das Spiel mit 60 Bildern pro Sekunde läuft.

## Etappe 3: Nach dem Slice

Ziel: Hauptstory von etwa 40 bis 70 Stunden plus Sandbox, Steam, PC, allein vollständig spielbar, Koop mit gemeinsamer Welt. Der Release-Ablauf wird nach dem Freundes-Test entschieden. Grundlage: [Konzept V1](konzept/2026-09-28-ash-konzept-v1.md).

**Stufe P1: Hauptspiel Kapitel 1** (nach Nutzen)

| Nr | Kapitel | Was danach geht |
|---|---|---|
| P1.1 | Ordensruine als Sitz | eigene Basis mit Ausbaustufen |
| P1.2 | Kleine Siedlung | Bewohner mit Berufen, Wachen, Bauhilfe |
| P1.3 | Jahreszeiten | sichtbare Jahreszeiten, danach Anbau und Tierhaltung |
| P1.4 | Ruf und Dialoge | Ruf bestimmt, was NPCs sagen und anbieten |
| P1.5 | Ausrüstung in der Tiefe | Qualitätsstufen, Nebenhand, Kleidungsschichten, alle Stationen |
| P1.6 | Reittiere | reiten statt laufen |
| P1.7 | Zweite Region | Hochland und Schnee, mit Verderbnis |
| P1.8 | Weltreaktion | Bedrohungsstufe reagiert auf die Spieler |
| P1.9 | Reisen und Karte | Kutsche als Schnellreise, Karte aufdecken |
| P1.10 | Schwierigkeitsgrade | leicht bis schwer wählbar |
| P1.11 | Quests Kapitel 1 | weitere Generäle, der Verräter tritt auf |

**Stufe P2: Ausbau:** weitere Regionen (Sumpf, Küste, Inseln, Unterwelt), Boote, Karren/Packtiere, Schleichen/Diebstahl/Recht, weitere Völker auf MetaHuman-Grundlage, dedizierte Server, Gamepad und Konsolen, Storymitte/Finale/mehrere Enden, Hardcore-Modus, Vertonung.

**Begleitend, ohne feste Stelle:** Schild zum Schwert, Kirschholz, Halterungen auf drei Sockeln, vollständige englische Übersetzung. Kleinere Ideen: `brainstorming/`.

**Im Konzept noch offen** (V1 §48): Zahl der Siegel, alle Namen, maximale Koop-Zahl, Zauberliste, Berufe-Liste, Zahl der Völker, Endgame, Zahl der Story-Kapitel.

## Begriffe

- **UMPS:** das gekaufte Survival-Gerüst, liefert Technik (Koop, Speichern, Fällen, Bauen); Ash liefert Aussehen und Inhalt ([Entscheidung 0011](decisions/0011-umps-als-grundlage.md)). Gebaut wird in `H:\ASH`, die Unterlagen bleiben hier.
- **U1–U6:** Umzugs-Kapitel. **M0, M1, M2:** Meilensteine, an denen das Spiel als Ganzes geprüft wird.
- **Gleichstand:** Ash 2 kann mindestens alles, was der alte Tester-Build vom 03.11. konnte.
- **Slice:** kleines, fertiges Stück des echten Spiels. **Bautag:** 8 Stunden Editor-Arbeit ohne Wartezeit auf Handtests.

## Letzte Pflege

- 11.11.2026: „Als Nächstes“ in kleine Kapitel A1 bis F4 geteilt (aus den Aufgaben der Pläne); Roadmap neu gegliedert, Speicher-Umbau als eigene Zeile.
- 10.11.2026: U5-Stand nachgetragen, Bewegungs-Entscheidung (GASP als Grundart), Charakter-Welt-Trennung als neues Thema.
- 09.11.2026 abends (S7even): Reihenfolge geändert, nach der Probe der harten Teile zuerst U5 und Schaden/Nahkampf mit GASP, dann Bauen und Welt.
