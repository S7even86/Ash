# Roadmap Ash

Wohin das Spiel geht und in welcher Reihenfolge. Einzelne offene Punkte stehen nicht hier, sondern in [STAND.md](STAND.md). Gepflegt wird die Datei vom Skill `projekt-aktualisieren` auf Zuruf. Den Kapitel-Stand trägt außerdem jeder Chat an seinem Ende nach (Skill `unterlagen-ablage`).

Übersichtsseite: https://claude.ai/artifact/8An4ebYrMporyn7kJSB477

## Ziel

Der Vertical Slice „Der verschwundene Auftraggeber“: S7even und ein bis drei Freunde spielen die Questkette in zwei bis drei Stunden im Koop durch, in einem Waldtal, und es macht Spaß. Dazu gehören Überleben, Sammeln, Herstellen, Bauen, Kampf gegen Banditen und Tiere, ein General als Gegner und der Prolog der Hauptgeschichte. Fertig ist der Slice, wenn der Freundes-Test gelaufen ist. Vorlage: [Slice-Entwurf v2](superpowers/specs/2026-09-28-ash-slice-v2-design.md).

## Phase 1: Umzug auf UMPS bis zum Gleichstand

Seit 04.11. ist UMPS die Grundlage ([Entscheidung 0011](decisions/0011-umps-als-grundlage.md)). Gebaut wird in `H:\ASH`, die Unterlagen bleiben hier. Reihenfolge, Aufwand und Meilensteine stehen nur im [Entwurf Roadmap spielbar](superpowers/specs/2026-11-05-roadmap-spielbar-umps-design.md) (§5 Reihenfolge, §6 danach). Arbeitsweise nach [Entscheidung 0010](decisions/0010-arbeitsweise-kapitel.md): ein Kapitel baut, kein neues ohne Handtest des vorigen.

| Schritt | Kapitel | Stand | Unterlagen |
|---|---|---|---|
| – | U1 Probe | fertig, Handtest 9/9 (04.11.) | [Bericht](analysis/2026-11-04-umps-u1-bericht.md) |
| – | U2 Aufräumen | fertig, Handtest 10/10 (04.11.) | [Bericht](analysis/2026-11-04-umps-u2-bericht.md) |
| 0 | U3a Gegenstände | fertig, Handtest bestanden (05.11.) | [Bericht](analysis/2026-11-05-umps-u3a-bericht.md) |
| 1 | M0 Koop spielbar | gebaut ohne Packen (05.11.); Packen und Steam offen | [Bericht](analysis/2026-11-05-m0-bericht.md) |
| 2 | U4a Spiel-Fenster | gebaut (06.11.), Handtest und QA-Prüfung bestanden | [Bericht](analysis/2026-11-06-u4a-bericht.md) |
| 3 | U4b Menüs | gebaut (08.11.), Handtest offen; Schritt 11 geht ins Bauen | [Bericht](analysis/2026-11-08-u4b-bericht.md) |
| 3a | U4a-Fenster im Stil A3 nachziehen | offen, direkt nach U4b (S7even 08.11.) | STAND „Läuft gerade“ |
| 3b | Probe der harten Teile (Nahkampf, Kleidung) | offen, nach U4b (S7even 08.11.) | [Übergabe](analysis/2026-11-08-uebergabe-probe-harte-teile.md) |
| 4 | U3b Teil 1 Bauen | offen | [Schritte](superpowers/plans/2026-11-05-u3b-bauen-schritte.md) |
| 5 | U6a Welt ohne Ställe | offen | [Schritte](superpowers/plans/2026-11-05-u6a-schritte.md) |
| 6 | Tester-Karte füllen | offen | Entwurf §5 |
| 7 | M1 Ash-Schleife (intern) | offen; Tor: spätestens rund 21 Bautage nach M0 | Entwurf §1 |
| 8 | U3b Teil 2 Sonderformen | offen | [Schritte](superpowers/plans/2026-11-05-u3b-bauen-schritte.md) |
| 9 | U5 Figur | offen | [Plan](superpowers/plans/2026-11-05-u5-figur.md) |
| 10 | U6b Tiefe (Verderben, Baupläne, Stationsstufen, Pfeilarten, Ställe) | offen | [Plan](superpowers/plans/2026-11-05-u6-ash-eigenes.md) |
| 11 | Schaden, Ash-Nahkampf, Waffenwerte; GASP vor M2 | offen | [Entwurf Schaden](superpowers/specs/2026-11-02-schaden-eine-stelle-design.md) |
| 12 | M2 Gleichstand-Build | offen | [Plan Tester-Build](superpowers/plans/2026-11-05-tester-build.md) |

**Was aus den alten ESRPG-Kapiteln 1–17 wird** (Lesart des Roadmap-Chats 08.11., von S7even noch nicht einzeln bestätigt; alte Tabelle im [Archiv](archiv/2026-11-08-roadmap-esrpg-kapitel.md)):
- In U-Schritte aufgegangen: 1 Bogen (fertig; Pfeilarten → U6b), 2 Schwert und 8 Schaden → Schritt 11, 3 Stein/Erz/Kadaver → U6a, 4 Werkzeuge Teil 2 → U6a/U6b, 6 Bauen und 17 Flagge/Speichern → U3b (Speichern und Koop von UMPS), 10 Figuren → U5, 11 Charakter-Erstellung und 13 Kleidung → U5, 14 Tiere → U6b, 15 Farming → UMPS + U6a, 16 Stationen → U3a/U4a.
- Nach dem Gleichstand: 7 Ausdauer/Müdigkeit (Zustände), 10 Gegner-KI, 12 Wetter (am Schluss).
- Entfällt vorerst: 5 Ernte-Animationen (UMPS fällt und baut ab).
- **Offen, S7even fragen:** 9 Klettern und Überspringen steht in keinem U-Kapitel.

## Phase 2: Slice zusammensetzen

Nach dem Gleichstand in der Reihenfolge aus [Entwurf Roadmap spielbar §6](superpowers/specs/2026-11-05-roadmap-spielbar-umps-design.md): Gegner und Wildtiere, Zustände, Fertigkeiten, Weltzustand/Siegel/Mana, Ruine und General, Questkette mit NPCs, dann Tal, Wetter, Politur und Freundes-Test. Inhalt der Pakete: [Slice-Entwurf v2](superpowers/specs/2026-09-28-ash-slice-v2-design.md); die alte Paket-Tabelle liegt im [Archiv](archiv/2026-11-08-roadmap-esrpg-kapitel.md).

**Abnahme des Slice:** Ein bis vier Spieler spielen die Questkette in zwei bis drei Stunden durch, ohne Absturz und mit Speichern und Laden im Koop. Der Kampf ist fordernd, aber fair. Siegel und Mana sind ohne Erklärung von außen verständlich. Das Spiel läuft mit 60 Bildern pro Sekunde.

## Phase 3: Nach dem Slice

Grundlage sind [Konzept V1](konzept/2026-09-28-ash-konzept-v1.md) und die Stufen P1 und P2 aus Abschnitt G der [Ist-Soll-Analyse](analysis/2026-09-28-konzept-v1-ist-soll-analyse.md). Ziel des ganzen Spiels: eine Hauptstory von etwa 40 bis 70 Stunden, dazu Sandbox-Spielzeit. Ash erscheint auf Steam für PC, ist solo vollständig spielbar und im Koop mit gemeinsamer Welt. Wie der Release abläuft, wird nach dem Freundes-Test entschieden.

**Stufe P1: Hauptspiel Kapitel 1** (Reihenfolge nach Nutzen)
1. Ordensruine als Sitz, mit Ausbaustufen.
2. Kleine Siedlung mit Bewohnern, Berufen, Wachen und Bauhilfe.
3. Sichtbare Jahreszeiten, dazu Landwirtschaft und Tierhaltung nach Jahreszeit (Grundlagen aus U6a und U6b).
4. Ruf und Dialog-Bedingungen vollständig.
5. Qualitätsstufen, Nebenhand, Kleidungsschichten, alle Herstell-Stationen.
6. Reittiere.
7. Zweite Region Hochland und Schnee, mit Verderbnis-Zuständen.
8. Weltreaktion mit Bedrohungsstufe.
9. Schnellreise per Kutsche, Karte aufdecken.
10. Schwierigkeitsgrade.
11. Quests für Kapitel 1, weitere Generäle, Einführung des Verräters.

**Stufe P2: Ausbau**
- Weitere Regionen: Sumpf, Küste, Inseln, Unterwelt.
- Boote, dazu Karren oder Packtiere.
- Schleichen, Diebstahl und Recht in einfacher Form.
- Weitere spielbare Völker auf MetaHuman-Grundlage.
- Dedizierte Server.
- Gamepad-Steuerung, danach Konsolen.
- Storymitte, Finale und mehrere Enden.
- Hardcore-Modus und Vertonung.

**Begleitend, ohne feste Stelle**
- Himmel und Wetter neu, ganz am Schluss (S7even 07.10.). Ultra Dynamic Sky, Phase 2 am Schluss.
- Schild zum Schwert, Kirschholz als Endgame-Holz, Halterungen auf drei Platz-Sockel am Körper, englische Übersetzung vollständig.
- Kleinere Ideen und Wünsche stehen in STAND unter „Später / geparkt“ und im Ordner `brainstorming/`.

**Im Konzept noch offen** (Konzept V1 §48): Zahl der Siegel, alle Namen, maximale Koop-Zahl, Zauberliste, Berufe-Liste, Anzahl der Völker, Endgame, Zahl der Story-Kapitel.

## Letzte Pflege

- 08.11.2026: Phase 1 auf den UMPS-Weg umgestellt (U-Schritte mit Stand, Verweis auf Entwurf Roadmap spielbar), alte ESRPG-Kapitel und Slice-Pakete ins Archiv, Zuordnung der alten Kapitel ergänzt, ESRPG-Abbau gestrichen.
- 23.10.2026 abends: Phase 2 nach Slice-Entwurf v2 ergänzt (Pakete 9–15, Abnahme), Phase 3 nach Konzept V1 und Ist-Soll-Analyse (Stufen P1 und P2, Vision), Ziel auf zwei bis drei Stunden korrigiert.
- 23.10.2026: Roadmap neu angelegt. Kapitel-Tabelle aus STAND.md übernommen, alte Roadmaps vom 02.10. und 08.10. nach `archiv/` verschoben.
