# Roadmap Ash

Wohin das Spiel geht und in welcher Reihenfolge. Einzelne offene Punkte stehen nicht hier, sondern in [STAND.md](STAND.md). Gepflegt wird die Datei vom Skill `projekt-aktualisieren` auf Zuruf. Den Kapitel-Stand trägt außerdem jeder Chat an seinem Ende nach (Skill `unterlagen-ablage`).

Übersichtsseite: https://claude.ai/artifact/8An4ebYrMporyn7kJSB477

## Ziel

Der Vertical Slice „Der verschwundene Auftraggeber“: S7even und ein bis drei Freunde spielen die Questkette in zwei bis drei Stunden im Koop durch, in einem Waldtal, und es macht Spaß. Dazu gehören Überleben, Sammeln, Herstellen, Bauen, Kampf gegen Banditen und Tiere, ein General als Gegner und der Prolog der Hauptgeschichte. Fertig ist der Slice, wenn der Freundes-Test gelaufen ist. Vorlage: [Slice-Entwurf v2](superpowers/specs/2026-09-28-ash-slice-v2-design.md).

## Phase 1: Kapitel

**Seit 04.11. Umzug auf UMPS ([Entscheidung 0011](decisions/0011-umps-als-grundlage.md)):** Vor den Kapiteln unten kommen die Umzugs-Kapitel U1–U6 (Probe, Aufräumen, Gegenstände und Bauen, Fenster, Figur, Gleichstand) laut [Entwurf Umzug](superpowers/specs/2026-11-04-umps-umzug-design.md). Stand 04.11.: U1 fertig, U2 fertig (Handtest 10/10, [Bericht](analysis/2026-11-04-umps-u2-bericht.md)), U3 vorbereitet und in U3a Gegenstände und U3b Bauen geteilt ([Plan](superpowers/plans/2026-11-05-u3-umrechnung.md)); 05.11.: U3a fertig, Handtest bestanden ([Bericht](analysis/2026-11-05-umps-u3a-bericht.md)). **Vorschlag neue Reihenfolge (05.11., wartet auf S7even):** [Roadmap zum spielbaren Stand](superpowers/specs/2026-11-05-roadmap-spielbar-umps-design.md) mit Meilensteinen M0 Koop spielbar, M1 Ash-Schleife, M2 Gleichstand. **S7even 05.11. abends:** U4a Spiel-Fenster kommt direkt nach M0, vor U3b Teil 1, danach sofort U4b Menüs (M1 dadurch rund 16,5 statt 9,5 Bautage, M2 unverändert); Lebensanzeige entschieden ([HUD-Vorgabe §1a](proposals/2026-10-06-interface-vorgabe-hud.md)); am selben Abend alle Bildrunden für U4a und U4b fertig (Ergebnisse in den U4a- und U4b-Schritten). **S7even 06.11.: U4a vorgezogen, kommt vor M0.** 06.11. nachts: U4a gebaut, Handtest offen ([Bericht](analysis/2026-11-06-u4a-bericht.md)). Die Kapitel-Tabelle unten gilt ab dem Gleichstand und wird dann für das neue Projekt neu sortiert. **08.11. (S7even):** Vor U4b kommt eine Probe der harten Teile, Nahkampf und Kleidung, 1–2 T ([Übergabe](analysis/2026-11-08-uebergabe-probe-harte-teile.md)). **08.11. nachts umentschieden (S7even): erst U4b Menüs, danach die Probe.** 08.11.: U4b gebaut und vom Überwacher abgenommen bis auf Schritt 11 (wartet auf U3b), Handtest offen ([Liste](tests/2026-11-08-u4b-handtest.md), [Bericht](analysis/2026-11-08-u4b-bericht.md)). GASP (Motion Matching) kommt vor M2. Tor: M1 spätestens rund 21 Bautage nach M0 (nachträgliche Umstellungen herausgerechnet), sonst neu entscheiden.

Erst werden die Grundsysteme auf Crimson-Desert-Niveau gebracht, ein Kapitel nach dem anderen ([Entscheidung 0010](decisions/0010-arbeitsweise-kapitel.md)). Ein Kapitel baut im Editor, eins bereitet ohne Editor vor. Kein neues Bau-Kapitel ohne Handtest des vorigen.

| Nr. | Kapitel | Stand | Handtest | Unterlagen |
|---|---|---|---|---|
| 1 | Bogen abschließen (Runde 4 Feuer-/Giftpfeile später, Einzelpunkt 9) | fertig, Handtest abgenommen 21.10. | abgenommen 21.10. | [Abschluss](analysis/2026-10-19-bogen-essential-abschluss.md) |
| 2 | Schwert-Kampf auf Faust-Niveau (erster Lauf des Skills neue-waffe-werkzeug) | Teil 1 (Gegenstände) fertig; **Teil 2 Kampf gebaut 23.10. nachts** (9CG-Paket über AC_AshKampf: Kombo, schwerer Schlag, Strg-Block, Parade/Konter, Lauf-Angriff, Ziehen an der Hüfte) – Handtest und Play-Prüfungen offen; 24.10. Test-Figur mit 18 Animationssätzen zum Auswählen (Handtest [Liste](tests/2026-10-24-anim-testfigur-handtest.md)); 25.10. S7even wählt die Lager-Figur Powerful Sword als Schwert-Steuerung für Ash → [Plan](superpowers/plans/2026-10-25-schwert-ps-bewegung.md), **gebaut 25.10.** (Bewegung, Steuergefühl, Kombos A1–A4 und C1–C4, Play-Prüfungen grün, [Handtest](tests/2026-10-25-schwert-ps-handtest.md) offen); **25.10. früh Faustkampf auf Combat Master Hand-to-Hand umgestellt** (Chat „Kampfsteuerung Nahkampf“, Play-Prüfungen grün, [Handtest](tests/2026-10-25-faust-handtohand-handtest.md) offen) → [Nachtbericht](analysis/2026-10-23-schwert-teil2-nachtbericht.md), [Plan Teil 2](superpowers/plans/2026-10-23-schwert-teil2.md) | offen | [Entwurf](superpowers/specs/2026-10-21-schwert-design.md), [Handtest](tests/schwert-handtest.md) |
| 3 | Rohstoffe Stein/Erz und Kadaver | – | – | [Kapitel Ressourcen](analysis/2026-10-16-kapitel-ressourcen.md) |
| 4 | Werkzeuge Teil 2 (Scharfer Stein, Hämmer, Schaufel, Feldhacke, Gießkanne, Angel, Zünder) | – | – | [Kapitel Werkzeuge](analysis/2026-10-15-kapitel-werkzeuge.md) |
| 5 | Ernte-Animationen Axt/Spitzhacke | – | – | [Abschluss 15.10.](analysis/2026-10-15-abschluss-grundgeruest-bewegung-faust.md) §5 |
| 6 | Bauen und Speichern (altes Paket 8) | Teil Bauteile **gebaut 28.10.** (House Forge, Stroh/Holz/Stein, jetzt 125 Teile, 61 Klassen); **alle Prüfungen grün 02.11.** (Kette je Stufe, jede Form, Aufwerten, Rückgabe, Koop, Laden im Spiel, Läden mit E, Leistung); Handtest Einrasten abgeschlossen 02.11. (7 passt, 3 falsch, alle drei behoben). Handtest Bauteile 02.11.: 2 passt, 3 falsch behoben, Rest offen. **Es fehlt nur der Rest des Handtests, danach schließen.** Flagge, Speichern, Koop-Laden: Kapitel 17 | offen ([Seite 28.10.](https://claude.ai/artifact/SnkaqbGNpuwCwb2HYZbRQR) 6 von 23 Urteilen; [Seite 01.11.](https://claude.ai/artifact/D6ihcY8XqHS3YVAXSW1Zfp) fertig). Fertighäuser wieder begehbar 04.11. (Treppen der Testkarte bis 50°, Prüfung `durchgang` grün) | [Bericht](analysis/2026-11-02-bauteile-abschluss.md), [Entwurf](superpowers/specs/2026-10-27-bauteile-house-forge-design.md), [Plan](superpowers/plans/2026-10-27-bauteile-house-forge.md), [Handtest](tests/2026-10-28-bauteile-handtest.md) |
| 7 | Ausdauer-Management + Haltung „müde“ | – | – | [Zustands-Haltungen](analysis/2026-10-15-kapitel-zustands-haltungen.md) |
| 8 | Kapitel Schaden (alle Werte an einer Stelle) | – | – | – |
| 9 | Klettern und Überspringen | – | – | [Bewegung Runde B](superpowers/plans/2026-10-15-bewegung-runde-b.md) §9 |
| 10 | Eigene Figuren / MetaHuman-Stufen, danach Gegner-KI | – | – | [KI-Ideen](analysis/2026-10-11-ki-verbesserung-ideen.md) |
| 11 | Charakter-Erstellung vor Spielbeginn (Fenster „Deine Figur“, Figur-Datei, Koop; Frau als eigener Abend) | Mann fertig, Teil 1 + 2 (13 Zeilen, Name, Kulisse, Server-Ereignis), Skript-Prüfungen grün 26.10.; 27.10. verfeinert (Tattoos inkl. Arme, Hals-Schmutz, Licht, Kamera, Maus-Drehen; Alter geparkt); Frau: Grundfigur gebacken, Rest offen | offen (29 Punkte, [Seite](tests/seiten/figur-handtest.html)) | [Übergabe](analysis/2026-10-26-charakter-erstellung-uebergabe.md), [Entwurf](superpowers/specs/2026-10-25-charakter-erstellung-design.md), [Frau](superpowers/specs/2026-10-26-charakter-erstellung-frau-design.md) |
| 12 | Himmel und Wetter mit Ultra Dynamic Sky (Wettermanager führt, UDS liefert Bild und Ton; 12 Aufgaben) | Bau seit 27.10.: Aufgabe 0 (Probe, Messung) und 1 (Treiber, Koop-Prüfung bestanden) fertig, 2 zum Teil (echte Sonne, Tag und Nacht im Wettermanager), wartet auf Urteil zu den Bildern | – | [Plan](superpowers/plans/2026-10-27-himmel-wetter-uds.md) |
| 13 | Kleidung am MetaHuman (Körper, Beine, Füße, Kopf; Masken im Körpermaterial, Koop) | Standard-Unterhose abgenommen 27.10.; acht Stücke + Test-Leinenhaube im Spiel, 27.10. Leinen aus Teil 650 und Wolle aus ROG 052/081 auf den MetaHuman umgesetzt, Prüfungen grün (alle, Koop, Wiederbeleben, Laden) | offen ([Handtest](tests/seiten/kleidung-handtest.html) läuft, [Im Spiel](tests/seiten/kleidung-im-spiel.html) wartet auf Urteil) | [Plan](superpowers/plans/2026-10-25-kleidung.md), [Entwurf](superpowers/specs/2026-10-25-kleidung-design.md) |
| 14 | Tiere (Hühner, Schweine und weitere Nutztiere, Ställe, Futtertröge, Füttern und Vermehren) | eigenes Kapitel seit 28.10. (S7even), kommt vor Farming (S7even 28.10.: „Tiere zuerst“); Futtertröge aus dem Essen-Umzug gebaut, Ställe und Tiere noch ESRPG, Tiere mit Beute, KI-Gruppen und Zucht gebaut 30.10. (Handtest offen) | Futtertröge mit Tieren offen (Essen-Handtest G4) | [Bericht Essen-Umzug](analysis/2026-10-28-essen-umzug-bericht.md) |
| 15 | Farming (Anbau: Beete, Samen, Gießen, Dünger, Wachsen und Ernte der Feldpflanzen, wilde Feldfrüchte) | eigenes Kapitel seit 28.10. (S7even: „Tiere und Farming separat“); Vorarbeit aus dem Essen-Umzug 27./28.10. gebaut (Beete aus Ultimate Farming, Samen, Dünger, Pflanzenstufen, wilde Feldfrüchte, Ordner `Ash/Items/Farming`); **Entwurf 28.10. (Chat „Farming“): drei Teile Kern / Ash-Tiefe / neue Pflanzen, Wachstum in Spieltagen, Welken und Tod, Kompost-Dünger, Beruf Landwirtschaft, Weizen, Flachs, Karotte, Zwiebel, Knoblauch; Ash-Kindklassen**; **Teil 1 Kern gebaut 28.10. (fd951a8cd), Prüfung grün** | Teil 1 offen ([Seite](https://claude.ai/artifact/L9Gr9ehhM85xXWncSXgtcY)) | [Entwurf](superpowers/specs/2026-10-28-farming-design.md), [Bericht Essen-Umzug](analysis/2026-10-28-essen-umzug-bericht.md) |
| 16 | Crafting-Stationen (eigene Modelle für Alchemie-Kessel, Pressfass, Mühlstein, Vorratskiste, Wasserspeicher, Mörser; Muster Gegenstands-BPs). **Neu 28.10. (S7even):** Brunnen (ESRPG `BP_Well`, wird in die Karte gestellt), Vorrat statt ESRPG-Kühlschrank, Gerbgestell, Steinmetzbank, **Schneiderbank = Rüstungsbank** (eine Station), **Köhlerplatz** (bisher stellt kein Rezept Holzkohle her, Esse und Stahl brauchen sie), **Bienenstock**; bestehende Stationen (Werkbank, Lagerfeuer, Schmelzofen, Amboss, Löschtrog, Blasebalg, Esse, Schleifstein) dürfen ein anderes Modell bekommen, Wahl in der Fragerunde | eigenes Kapitel seit 28.10. (S7even: „die Stationen fallen unter das Kapitel Crafting-Stationen“); Kandidaten Lager-Karte Essen 778–786, Mörser `SM_Mortar_001` aus „Medieval Alchemist“ (Downloads), Brunnen Brushify `S_StoneWell_01` | Stationen gebaut, Handtests offen; Kessel, Mühlstein und Pressfass warten auf Entscheidung (31.10.) | [Bericht Essen-Umzug](analysis/2026-10-28-essen-umzug-bericht.md), [Bericht Truhen und Puppe](analysis/2026-10-31-truhen-puppe-bericht.md) |
| 17 | Flagge, Speichern, Koop-Laden (Rest von Paket 8, Entwurf Bauteile nennt es eigenes Kapitel) | – | – | [Plan 10.10.](superpowers/plans/2026-10-10-paket-8-bauen-speichern.md) |

Erledigt aus der alten Roadmap (A–E): Sichern, Testkarte, Abnahme bis auf Block 8, Gegenstands-BPs, Pakete 7c–7e. Alte Roadmap: [08.10.](archiv/2026-10-08-gesamtueberblick-roadmap.md)

## Phase 2: Slice zusammensetzen

Nach den Kapiteln kommen die übrigen Pakete des [Slice-Entwurfs v2](superpowers/specs/2026-09-28-ash-slice-v2-design.md), die Aufgaben dazu stehen im [Plan Teil 2](superpowers/plans/2026-10-06-ash-slice-v2-teil2.md). Gebaut sind die Pakete 1 bis 7 und Paket 13 (Interface). Paket 8 (Bauen und Speichern) sind die Kapitel 6 und 17. Die Reihenfolge folgt den Abhängigkeiten.

| Paket | Inhalt |
|---|---|
| 9 | Fertigkeiten durch Nutzung: Nahkampf, Fernkampf, Überleben, Handwerk über die Berufe, je zwei bis drei Vorteile, Anzeige |
| 10 | Weltzustand mit Welt-Mana, ein Siegel (beschädigt, dann repariert), Mana-Sicht nach dem Erwachen, Heilung als einziger Zauber, Aufmerksamkeit der Kreaturen |
| 11 | Ruine als eigener Bereich, Skelett-Wache, Jagdtier, General als Boss mit zwei Phasen |
| 12 | Questkette „Der verschwundene Auftraggeber“ in acht Schritten, Dialoge, vier Dorf-NPCs (Händler, Wirt, Heiler, Auftraggeber), eine einstimmige Koop-Abstimmung, Vision-Sequenz, Journal, Texte Deutsch und Englisch |
| 14 | Politur: Lokalisierung, Leistung (Schatten, Detailstufen), automatische Tests, Lizenz-Liste vor dem Release, Abspann. Dazu Lebensbalken und Lock-on im Ash-Stil, ESRPG-Fenster ablösen, sichtbare Low-Poly-Modelle ersetzen |
| 15 | Freundes-Test, Fehlerbehebung, Tag `slice-01` |

Daneben, ohne eigenes Paket:
- Neues Tal. Es wird komplett neu gebaut, bis dahin entsteht alles auf der Testkarte `L_AshTests_V2` (seit 29.10.; die alte `L_AshTests` ist am 01.11. gelöscht). Dorf, Ruine und Banditenlager bleiben verschiebbare Bausteine.
- Wetter-Zwischenlösung für den Slice: Tag und Nacht, klar, Regen, Nebel. Das endgültige Wetter kommt in Phase 3.
- Bogen Runde 4: Feuer- und Giftpfeil, Mehrfachschuss, Pfeilregen. Braucht die Fertigkeiten aus Paket 9.
- Gift-Zustand und Tränke, etwa für Fliegenpilz und Giftpfeil.
- Platzhalter mit unsicherer Lizenz vor dem Release ersetzen, Liste in [lager-lizenzen.md](reference/lager-lizenzen.md).

**Abnahme des Slice:** Ein bis vier Spieler spielen die Questkette in zwei bis drei Stunden durch, ohne Absturz und mit Speichern und Laden im Koop. Der Kampf ist fordernd, aber fair. Siegel und Mana sind ohne Erklärung von außen verständlich. Das Spiel läuft mit 60 Bildern pro Sekunde.

## Phase 3: Nach dem Slice

Grundlage sind [Konzept V1](konzept/2026-09-28-ash-konzept-v1.md) und die Stufen P1 und P2 aus Abschnitt G der [Ist-Soll-Analyse](analysis/2026-09-28-konzept-v1-ist-soll-analyse.md). Ziel des ganzen Spiels: eine Hauptstory von etwa 40 bis 70 Stunden, dazu Sandbox-Spielzeit. Ash erscheint auf Steam für PC, ist solo vollständig spielbar und im Koop mit gemeinsamer Welt. Wie der Release abläuft, wird nach dem Freundes-Test entschieden.

**Stufe P1: Hauptspiel Kapitel 1** (Reihenfolge nach Nutzen)
1. Ordensruine als Sitz, mit Ausbaustufen.
2. Kleine Siedlung mit Bewohnern, Berufen, Wachen und Bauhilfe.
3. Sichtbare Jahreszeiten, dazu Landwirtschaft und Tierhaltung nach Jahreszeit (Grundlagen: Kapitel 14 Tiere und 15 Farming).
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
- Himmel und Wetter neu, ganz am Schluss (S7even 07.10.). Seit 27.10. als Kapitel 12 eingeplant (Ultra Dynamic Sky).
- ESRPG schrittweise ablösen nach [Entscheidung 0009](decisions/0009-esrpg-abbau.md).
- Schild zum Schwert, Kirschholz als Endgame-Holz, Halterungen auf drei Platz-Sockel am Körper, englische Übersetzung vollständig.
- Kleinere Ideen und Wünsche stehen in STAND unter „Später / geparkt“ und im Ordner `brainstorming/`.

**Im Konzept noch offen** (Konzept V1 §48): Zahl der Siegel, alle Namen, maximale Koop-Zahl, Zauberliste, Berufe-Liste, Anzahl der Völker, Endgame, Zahl der Story-Kapitel.

## Letzte Pflege

- 23.10.2026 abends: Phase 2 nach Slice-Entwurf v2 ergänzt (Pakete 9–15, Abnahme), Phase 3 nach Konzept V1 und Ist-Soll-Analyse (Stufen P1 und P2, Vision), Ziel auf zwei bis drei Stunden korrigiert.
- 23.10.2026: Roadmap neu angelegt. Kapitel-Tabelle aus STAND.md übernommen, alte Roadmaps vom 02.10. und 08.10. nach `archiv/` verschoben.
