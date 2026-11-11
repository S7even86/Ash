# Roadmap Ash

Wohin das Spiel geht und in welcher Reihenfolge. Einzelne offene Punkte stehen nicht hier, sondern in [STAND.md](STAND.md). Den Kapitel-Stand trägt jeder Chat an seinem Ende nach (Skill `unterlagen-ablage`), den großen Abgleich macht der Skill `projekt-aktualisieren` auf Zuruf.

Übersichtsseite: https://claude.ai/artifact/8An4ebYrMporyn7kJSB477

## Auf einen Blick

```
Etappe 1  Umzug auf UMPS      ──►  M0 Koop spielbar ──► M1 Ash-Schleife ──► M2 Gleichstand
Etappe 2  Slice bauen         ──►  Freundes-Test, Tag slice-01
Etappe 3  Nach dem Slice      ──►  Hauptspiel Kapitel 1, danach Ausbau und Release auf Steam
```

- **Wo wir stehen (10.11.):** Etappe 1, M0 erreicht, Spiel-Fenster und Fenster im Stil A3 fertig, Menüs gebaut (Handtest offen). U5 Figur läuft. Danach die Funktionen (Schaden, Nahkampf, Bewegung mit GASP), erst dann Bauen und Welt (S7even 09.11.). Neu im Gespräch: Charakter und Welt getrennt speichern (siehe unter der Tabelle).
- **Regel:** Ein Kapitel baut, kein neues ohne Handtest des vorigen ([Entscheidung 0010](decisions/0010-arbeitsweise-kapitel.md)).

**Begriffe**
- **UMPS:** das gekaufte Survival-Gerüst. Es liefert Technik (Koop, Speichern, Fällen, Bauen), Ash liefert Aussehen und Inhalt ([Entscheidung 0011](decisions/0011-umps-als-grundlage.md)). Gebaut wird in `H:\ASH`, die Unterlagen bleiben hier.
- **U1–U6:** die Umzugs-Kapitel.
- **M0, M1, M2:** Meilensteine, an denen das Spiel als Ganzes geprüft wird.
- **Gleichstand:** Ash 2 kann mindestens alles, was der alte Tester-Build vom 03.11. konnte.
- **Slice:** ein kleines, fertiges Stück des echten Spiels.
- **Bautag:** 8 Stunden Arbeit im Editor, ohne Wartezeit auf Handtests.

## Ziel

Der Vertical Slice „Der verschwundene Auftraggeber“: S7even und ein bis drei Freunde spielen die Questkette in zwei bis drei Stunden im Koop durch, in einem Waldtal, und es macht Spaß. Dazu gehören Überleben, Sammeln, Herstellen, Bauen, Kampf gegen Banditen und Tiere, ein General als Gegner und der Prolog der Hauptgeschichte. Vorlage: [Slice-Entwurf v2](superpowers/specs/2026-09-28-ash-slice-v2-design.md).

## Etappe 1: Umzug auf UMPS bis zum Gleichstand

Genaue Begründungen, Abhängigkeiten und Aufwand: [Entwurf Roadmap spielbar](superpowers/specs/2026-11-05-roadmap-spielbar-umps-design.md).

| Nr | Kapitel | Was danach geht | Stand | Unterlagen |
|---|---|---|---|---|
| 1 | U1 Probe | UMPS läuft mit zwei Spielern im Editor | fertig, Handtest 9/9 (04.11.) | [Bericht](analysis/2026-11-04-umps-u1-bericht.md) |
| 2 | U2 Aufräumen | Ordnung im Projekt, Ash-Ordner statt Paket-Ordner | fertig, Handtest 10/10 (04.11.) | [Bericht](analysis/2026-11-04-umps-u2-bericht.md) |
| 3 | U3a Gegenstände | Rohstoffe und Gegenstände tragen Ash-Namen | fertig, Handtest bestanden (05.11.) | [Bericht](analysis/2026-11-05-umps-u3a-bericht.md) |
| 4 | **M0 Koop spielbar** | zu zweit fällen, sammeln, herstellen, eine Wand setzen, kämpfen, speichern | gebaut (05.11.); Packen später, Steam mit echtem Konto ungeprüft | [Bericht](analysis/2026-11-05-m0-bericht.md) |
| 5 | U4a Spiel-Fenster | Inventar, Herstellen, Kisten und HUD sehen nach Ash aus | fertig, Handtest und QA bestanden (06.11.) | [Bericht](analysis/2026-11-06-u4a-bericht.md) |
| 6 | U4b Menüs | Hauptmenü, Lobby „Lager vor dem Aufbruch“, Pause im Ash-Stil | gebaut (09.11., mit Klängen, Prüfung 52/52), Handtest offen (22 Punkte) | [Bericht](analysis/2026-11-08-u4b-bericht.md) |
| 7 | Fenster im Stil A3 nachziehen | Spiel-Fenster mit Rahmen, Ecken und Titeln wie die Menüs | **fertig** 09.11., Handtest bestanden (26/29 passt, Rest später) | [Bericht](analysis/2026-11-09-u4a-a3-bericht.md) |
| 8 | Probe der harten Teile | Beleg, dass der Ash-Nahkampf und die Kleidung am MetaHuman auf UMPS laufen; Schätzung für GASP | offen, höchstens 2 Bautage; Schrittliste GASP-Puppe in Vorbereitung (Chat „Packs“, 09.11.) | [Übergabe](analysis/2026-11-08-uebergabe-probe-harte-teile.md) |
| 9 | U5 Figur (MetaHuman) | Ash-Figur mit Charaktererstellung und Kleidung | läuft seit 09.11. abends: u1–u4 (Figur, Vorlagen, Ich-Sicht) und Creator-Kern u6.1–u6.4 gebaut und abgenommen, Kleidung erst als Mechanik (ein Stück); offen übrige Kleidung, Koop-Haare, Mängelliste des Überwachers ([Abschluss 11.11.](analysis/2026-11-11-u5-ueberwacher-abschluss.md)), u7 Handtest; Regel 0010 für U5 ausgesetzt | [Plan](superpowers/plans/2026-11-05-u5-figur.md) |
| 10 | Schaden und Ash-Nahkampf (im Entwurf Schritt 11) | Kombo, Block, Parade, Hinrichtung, Waffenwerte aus einer Tabelle; Bewegung mit GASP | offen; vorgezogen direkt nach U5 (S7even 09.11.); Bewegung: eine Grundart GASP, dann je Bewegungsart tauschen (S7even 10.11.) | [Entwurf Schaden](superpowers/specs/2026-11-02-schaden-eine-stelle-design.md), Bewegungs-Sichtung 09.11. [Bericht](analysis/2026-11-09-bewegung-metahuman-vergleich.md) (Empfehlung: GASP-Fortbewegung + AAMS-Klettern + Ash-Kampf, 9–12 Bautage) |
| 11 | U3b Teil 1 Bauen | Häuser aus Ash-Teilen, Fahne, alle Platzierbaren | offen | [Schritte](superpowers/plans/2026-11-05-u3b-bauen-schritte.md) |
| 12 | U6a Welt ohne Ställe | jeder Rohstoff hat eine Quelle: Holzarten, Felsen, Tierbeute, Pflanzen, Brennstoff | offen | [Schritte](superpowers/plans/2026-11-05-u6a-schritte.md) |
| 13 | Tester-Karte füllen | Beute, Pflanzen, Tiere und Gegner auf `L_AshWorld`; sie erscheinen nur in Spielernähe | offen | Entwurf §5 |
| 14 | **M1 Ash-Schleife** | der ganze Ablauf von 4 mit Ash-Inhalt, Ash-Fenstern und Ash-Häusern | offen; spätestens rund 21 Bautage nach M0 | Entwurf §1 |
| 15 | U3b Teil 2 Sonderformen | Dachschrägen, Ecken und die übrigen 61 Bauteile | offen | [Schritte](superpowers/plans/2026-11-05-u3b-bauen-schritte.md) |
| 16 | U6b Tiefe | Verderben, Baupläne, Stationsstufen, Pfeilarten, Ställe mit Schaf | offen | [Plan](superpowers/plans/2026-11-05-u6-ash-eigenes.md) |
| 17 | **M2 Gleichstand** | gepacktes Spiel, erster Koop über Steam, danach Weitergabe an die Tester | offen; rund 31–37 Bautage nach Start von M0 | [Plan Tester-Build](superpowers/plans/2026-11-05-tester-build.md) |

**Neu im Gespräch (10.11.): Charakter und Welt getrennt speichern.** Mehrere Charaktere je Spieler, erst Charakter, dann Welt; Welt auf Host oder später Server; Quests getrennt in Welt und persönlich; 10 Sicherungen je Welt und Charakter. Vorbild Enshrouded. Betrifft U4b (Charakterwahl, Weltwahl) und das UMPS-Speichern. Platz in der Reihenfolge wird mit S7even geplant. [Entwurf](superpowers/specs/2026-11-10-charakter-welt-trennung-design.md)

**Was aus den alten Kapiteln 1–17 vor UMPS wird** (Lesart vom 08.11., von S7even noch nicht einzeln bestätigt; alte Tabelle im [Archiv](archiv/2026-11-08-roadmap-esrpg-kapitel.md)):
- **Steckt in Etappe 1:**
  - Bogen (fertig; Pfeilarten kommen in 16)
  - Schwert und Schaden (10)
  - Stein, Erz und Kadaver (12)
  - Werkzeuge Teil 2 (12 und 16)
  - Bauen, Flagge und Speichern (11 und 15; Speichern und Koop liefert UMPS)
  - Figuren, Charaktererstellung und Kleidung (9)
  - Tiere (16)
  - Farming (UMPS und 12)
  - Stationen (schon in U3a und U4a)
- **Steckt in Etappe 2:** Ausdauer und Müdigkeit, Gegner-KI, Klettern und Überspringen (S3, S7even 08.11.), Wetter.
- **Entfällt vorerst:** Ernte-Animationen, weil UMPS das Fällen und Abbauen schon kann.

## Etappe 2: Slice bauen

Startet nach M2. Jedes Kapitel endet mit einem Handtest im Koop. Inhalt im Einzelnen: [Slice-Entwurf v2](superpowers/specs/2026-09-28-ash-slice-v2-design.md). Den Aufwand schätzt jedes Kapitel bei seinem Start.

| Nr | Kapitel | Was danach geht |
|---|---|---|
| S1 | Gegner und Wildtiere | Banditen (drei Arten), Wolf, Bär und Hirsch jagen, fliehen und kämpfen; sie erscheinen nur in Spielernähe |
| S2 | Zustände | Kälte durch Kleidung, Wetter und Feuer; Ausdauer und Müdigkeit spürbar |
| S3 | Klettern und Überspringen | über Zäune, Mauern und Felsen springen und klettern, im Koop; baut auf der GASP-Bewegung aus Kapitel 10 auf und kommt vor Ruine und Tal, damit die Orte dafür gebaut werden (S7even 08.11.) |
| S4 | Fertigkeiten durch Nutzung | Nahkampf, Fernkampf, Überleben und Handwerk steigen beim Tun; je zwei bis drei Vorteile |
| S5 | Weltzustand, Siegel, Mana | ein beschädigtes Siegel reparieren, Mana-Sicht nach dem Erwachen, Heilung als einziger Zauber |
| S6 | Ruine und General | Ruine als eigener Bereich, Skelett-Wache, General als Boss mit zwei Phasen |
| S7 | Questkette, Dialoge, Dorf | „Der verschwundene Auftraggeber“ in acht Schritten, vier Dorf-NPCs, Journal, Koop-Abstimmung |
| S8 | Tal, Wetter, Politur | echtes Waldtal statt Tester-Karte, Himmel und Wetter neu, 60 Bilder pro Sekunde, Abspann mit Lizenzen |
| S9 | Freundes-Test | Fehler beheben, Tag `slice-01` |

Nicht auf dem Weg zum Slice, nur bei Bedarf: Werkzeuge Teil 2, Wasser, Schild, Kirschholz.

**Der Slice ist fertig, wenn:** ein bis vier Spieler die Questkette in zwei bis drei Stunden durchspielen, ohne Absturz und mit Speichern und Laden im Koop. Der Kampf ist fordernd, aber fair. Siegel und Mana versteht man ohne Erklärung von außen. Das Spiel läuft mit 60 Bildern pro Sekunde.

## Etappe 3: Nach dem Slice

Ziel des ganzen Spiels: eine Hauptstory von etwa 40 bis 70 Stunden, dazu Sandbox-Spielzeit. Ash erscheint auf Steam für PC, ist allein vollständig spielbar und im Koop mit gemeinsamer Welt. Wie der Release abläuft, wird nach dem Freundes-Test entschieden. Grundlage: [Konzept V1](konzept/2026-09-28-ash-konzept-v1.md) und Abschnitt G der [Ist-Soll-Analyse](analysis/2026-09-28-konzept-v1-ist-soll-analyse.md).

**Stufe P1: Hauptspiel Kapitel 1** (Reihenfolge nach Nutzen)

| Nr | Kapitel | Was danach geht |
|---|---|---|
| P1.1 | Ordensruine als Sitz | eigene Basis mit Ausbaustufen |
| P1.2 | Kleine Siedlung | Bewohner mit Berufen, Wachen und Bauhilfe |
| P1.3 | Jahreszeiten | sichtbare Jahreszeiten, Anbau und Tierhaltung danach |
| P1.4 | Ruf und Dialoge | Ruf entscheidet, was NPCs sagen und anbieten |
| P1.5 | Ausrüstung in der Tiefe | Qualitätsstufen, Nebenhand, Kleidungsschichten, alle Stationen |
| P1.6 | Reittiere | reiten statt laufen |
| P1.7 | Zweite Region | Hochland und Schnee, mit Verderbnis |
| P1.8 | Weltreaktion | die Welt reagiert mit einer Bedrohungsstufe auf die Spieler |
| P1.9 | Reisen und Karte | Kutsche als Schnellreise, Karte aufdecken |
| P1.10 | Schwierigkeitsgrade | leicht bis schwer wählbar |
| P1.11 | Quests Kapitel 1 | weitere Generäle, der Verräter tritt auf |

**Stufe P2: Ausbau**
- Weitere Regionen: Sumpf, Küste, Inseln, Unterwelt.
- Boote, dazu Karren oder Packtiere.
- Schleichen, Diebstahl und Recht in einfacher Form.
- Weitere spielbare Völker auf MetaHuman-Grundlage.
- Dedizierte Server.
- Gamepad, danach Konsolen.
- Storymitte, Finale und mehrere Enden.
- Hardcore-Modus und Vertonung.

**Begleitend, ohne feste Stelle**
- Schild zum Schwert.
- Kirschholz als Endgame-Holz.
- Halterungen auf drei Platz-Sockeln am Körper.
- Englische Übersetzung vollständig.
- Kleinere Ideen stehen in STAND unter „Später / geparkt“ und im Ordner `brainstorming/`.

**Im Konzept noch offen** (Konzept V1 §48): Zahl der Siegel, alle Namen, maximale Koop-Zahl, Zauberliste, Berufe-Liste, Anzahl der Völker, Endgame, Zahl der Story-Kapitel.

## Letzte Pflege

- 11.11.2026: Aufräumen: ESRPG-Unterlagen nach `archiv/esrpg/` (später gelöscht), Lehren in `reference/esrpg-lehren.md`; STAND gekürzt, U5-Abschluss und Speicher-Umbau-Stand nachgetragen.
- 10.11.2026: U5-Stand nachgetragen, Bewegungs-Entscheidung (GASP als Grundart) bei Kapitel 10, Charakter-Welt-Trennung als neues Thema vermerkt; STAND entschlackt (12 lange Einträge in U5-Plan, Bewegungs-Sichtung, Archiv); Abgleich-Skript zählt jetzt auch Commits des Pflegetags.
- 09.11.2026 abends (S7even): Reihenfolge geändert – nach der Probe der harten Teile zuerst U5 Figur (MetaHuman) und Schaden/Nahkampf mit GASP (jetzt 9 und 10), danach Bauen und Welt.
- 09.11.2026: Kapitel 7 (Fenster im Stil A3) fertig, Handtest bestanden; U4b wartet auf Handtest; nach S7even zwei eigene Runden vor Kapitel 8 möglich: Kisten (drei Truhen aus dem alten Ash) und Übersetzung; STAND gekürzt (33 lange Einträge in Berichte/Archiv).
