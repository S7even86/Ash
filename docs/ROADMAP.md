# Roadmap Ash

Wohin das Spiel geht und in welcher Reihenfolge. Einzelne offene Punkte stehen nicht hier, sondern in [STAND.md](STAND.md). Gepflegt wird die Datei vom Skill `projekt-aktualisieren` auf Zuruf. Den Kapitel-Stand trägt außerdem jeder Chat an seinem Ende nach (Skill `unterlagen-ablage`).

Übersichtsseite: https://claude.ai/artifact/8An4ebYrMporyn7kJSB477

## Ziel

Der Vertical Slice „Der verschwundene Auftraggeber“: S7even und ein bis drei Freunde spielen eine Stunde Koop in einem Waldtal, und es macht Spaß. Dazu gehören Überleben, Sammeln, Herstellen, Bauen, Kampf gegen Banditen und Tiere, ein General als Gegner und der Prolog der Hauptgeschichte. Fertig ist der Slice, wenn der Freundes-Test gelaufen ist. Vorlage: [Slice-Entwurf v2](superpowers/specs/2026-09-28-ash-slice-v2-design.md).

## Phase 1: Kapitel

Erst werden die Grundsysteme auf Crimson-Desert-Niveau gebracht, ein Kapitel nach dem anderen ([Entscheidung 0010](decisions/0010-arbeitsweise-kapitel.md)). Ein Kapitel baut im Editor, eins bereitet ohne Editor vor. Kein neues Bau-Kapitel ohne Handtest des vorigen.

| Nr. | Kapitel | Stand | Handtest | Unterlagen |
|---|---|---|---|---|
| 1 | Bogen abschließen (Runde 4 Feuer-/Giftpfeile später, Einzelpunkt 9) | fertig, Handtest abgenommen 21.10. | abgenommen 21.10. | [Abschluss](analysis/2026-10-19-bogen-essential-abschluss.md) |
| 2 | Schwert-Kampf auf Faust-Niveau (erster Lauf des Skills neue-waffe-werkzeug) | Teil 1 (Gegenstände) fertig; **Teil 2 Kampf gebaut 23.10. nachts** (9CG-Paket über AC_AshKampf: Kombo, schwerer Schlag, Strg-Block, Parade/Konter, Lauf-Angriff, Ziehen an der Hüfte) – Handtest und Play-Prüfungen offen → [Nachtbericht](analysis/2026-10-23-schwert-teil2-nachtbericht.md), [Plan Teil 2](superpowers/plans/2026-10-23-schwert-teil2.md) | offen | [Entwurf](superpowers/specs/2026-10-21-schwert-design.md), [Handtest](tests/schwert-handtest.md) |
| 3 | Rohstoffe Stein/Erz und Kadaver | – | – | [Kapitel Ressourcen](analysis/2026-10-16-kapitel-ressourcen.md) |
| 4 | Werkzeuge Teil 2 (Scharfer Stein, Hämmer, Schaufel, Feldhacke, Gießkanne, Angel, Zünder) | – | – | [Kapitel Werkzeuge](analysis/2026-10-15-kapitel-werkzeuge.md) |
| 5 | Ernte-Animationen Axt/Spitzhacke | – | – | [Abschluss 15.10.](analysis/2026-10-15-abschluss-grundgeruest-bewegung-faust.md) §5 |
| 6 | Bauen und Speichern (altes Paket 8) | – | – | – |
| 7 | Ausdauer-Management + Haltung „müde“ | – | – | [Zustands-Haltungen](analysis/2026-10-15-kapitel-zustands-haltungen.md) |
| 8 | Kapitel Schaden (alle Werte an einer Stelle) | – | – | – |
| 9 | Klettern und Überspringen | – | – | [Bewegung Runde B](superpowers/plans/2026-10-15-bewegung-runde-b.md) §9 |
| 10 | Eigene Figuren / MetaHuman-Stufen, danach Gegner-KI | – | – | [KI-Ideen](analysis/2026-10-11-ki-verbesserung-ideen.md) |

Erledigt aus der alten Roadmap (A–E): Sichern, Testkarte, Abnahme bis auf Block 8, Gegenstands-BPs, Pakete 7c–7e. Alte Roadmap: [08.10.](archiv/2026-10-08-gesamtueberblick-roadmap.md)

## Phase 2: Slice zusammensetzen

- Pakete 9 bis 12 aus dem [Plan Teil 2](superpowers/plans/2026-10-06-ash-slice-v2-teil2.md): Fertigkeiten, Welt-Zustand, Dialoge, Prolog.
- Neues Tal. Bis dahin wird auf der Testkarte `L_AshTests` gebaut.
- Wetter-Zwischenlösung für den Slice.
- Politur: Lebensbalken und Lock-on-Markierung im Ash-Stil, ESRPG-Fenster ablösen, sichtbare Low-Poly-Modelle ersetzen.
- Freundes-Test mit ein bis drei Spielern.

## Phase 3: Nach dem Slice

- Himmel und Wetter neu.
- Schild zum Schwert.
- Kirschholz als Endgame-Holz.
- Halterungen auf drei Platz-Sockel am Körper umstellen.
- Englische Übersetzung vollständig.

## Letzte Pflege

- 23.10.2026: Roadmap neu angelegt. Kapitel-Tabelle aus STAND.md übernommen, alte Roadmaps vom 02.10. und 08.10. nach `archiv/` verschoben.
