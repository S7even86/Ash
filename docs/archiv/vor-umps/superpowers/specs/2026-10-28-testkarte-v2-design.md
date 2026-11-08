# Testkarte V2 – Entwurf

Stand 28.10.2026. Nur Entwurf, noch kein Bau (S7even 28.10.: „Erst Plan, kein Bau“).

## Ziel

Eine neue Testkarte `L_AshTests_V2`, die nach den Kapiteln der [Roadmap](../../../../ROADMAP.md) geordnet ist. Jeder Handtest und jede Play-Prüfung soll sagen können: „Raum X, Punkt Y“. Die alte `L_AshTests` bleibt unverändert als Rückfall liegen, bis V2 abgenommen ist.

## Ist-Stand der alten Karte (gelesen 28.10., ohne Play, nichts verändert)

- Rund 550 Teile in 21 Ordnern. Der Rohbau vom 09.10. hat 13 Räume (Wasser, Start, Schlafen, Kampf, Herstellen, Ausrüstung, Ernte, Klima, Bauen, Später 1–4).
- Seitdem ist viel neben oder quer durch die Räume gewachsen:
  - Kisten-Reihe bei Y ≈ 1530 läuft durch Herstellen und Ausrüstung.
  - Essen und Feld (102 Teile) stehen zwischen Bauen und Klima (X 3100–4800, Y 1420–3700), ohne eigenen Raum.
  - Schmiede (Ordner Werkbereich) steht im Raum Herstellen ohne eigene Ecke.
  - Wald, Pflanzenreihe, Materialraum und Schießstand liegen außerhalb der Raumwände.
  - Kampfecke reicht bis X ≈ 13800, Wolfsfeld liegt bei X ≈ 8800. Der Raum „Später 1: Tiere“ enthält nur das Wolfsrevier.
  - Tor zur Test-Figur (Schwert-Sätze) und Teile von Paket 6 (Bett, Dach, Fackel) stehen frei in der Karte.
  - Waffenregal mit ESRPG-Low-Poly-Waffen (Armbrust, Knochenwaffen, Wurfklinge), die es in Ash nicht mehr geben soll.
- 98 Skripte in `Tools/` nennen `L_AshTests` fest, davon 38 Prüfungen (`check_*.py`). Viele davon nutzen feste Koordinaten. Die Startkarte des Editors steht in `Ash/Config/DefaultEngine.ini`.
- Himmel: Kapitel 12 baut auf der eigenen Karte `L_AshTests_UDS`.

## Vorgaben von S7even

- Testkarte bleibt der Bauplatz, bis das Tal ganz am Ende neu gebaut wird.
- Räume groß, Rohbau stellt Claude, S7even baut von Hand weiter (08.10.). Darum wird das Rohbau-Skript nie ein zweites Mal über eine Karte laufen, an der S7even gebaut hat.
- Test-Tische sind einfache Tische mit fest liegenden Gegenständen, keine Nachfüll-Blueprints (09.10.: der nachfüllende Tisch war „totaler Mist“).
- Gegner und Tiere erscheinen nur in Spielernähe.
- Geprüft wird im Koop: zwei Spieler als Listen Server.
- Schilder blau statt weiß (gilt für die Sichtungskarten, hier genauso vorgeschlagen).
- Kleidung nie „fertig“ ohne Nahbild von vorn.
- V2 bekommt gleich den neuen Himmel mit Ultra Dynamic Sky aus Kapitel 12 (S7even 28.10.: „Ja, neuer Himmel“). Vorbild ist `L_AshTests_UDS`. Der Treiber `Ash_SkyDriver` steht schon auf der alten Karte und zieht mit um. Die alte Himmelskugel und der alte Höhennebel (Ordner Lighting) ziehen nicht mit.

## Lösung

### Grundsätze

1. **Ein Raum je Kapitelgruppe.** Was zu einem Kapitel gehört, steht in seinem Raum, nicht daneben.
2. **Feste Prüfpunkte.** Jeder Raum hat einen Startpunkt und nummerierte Punkte (Ziel-Punkte mit Namen wie `V2_Kampf_P1`). Prüfungen und Handtests nennen nur noch diese Namen, keine Koordinaten.
3. **Nur Ash-Gegenstände.** Keine ESRPG-Low-Poly-Teile auf Tischen und Regalen.
4. **Mitte mit Wegweisern.** Beide Spieler starten in der Mitte, die Räume liegen im Kreis darum, jeder mit großem Schild.
5. **Platz zum Wachsen.** Zwischen den Räumen bleibt Luft, und es gibt drei leere Bauplätze für spätere Kapitel.
6. **Ordner in der Karte = Raum.** `V2/<Raum>/…`, damit Skripte und S7even dasselbe finden.

### Räume

| Nr. | Raum | Kapitel | Inhalt |
|---|---|---|---|
| 0 | Mitte | – | 2 Startpunkte, Wegweiser, Kiste Startausrüstung |
| 1 | Kleidung und Figur | 11, 13 | je Rüstungsset ein Kleiderständer, der die Rüstung zeigt, davor je eine Kiste mit genau dieser Rüstung (S7even 28.10.); Spiegel-Ecke mit festem Licht und Kamera-Punkt für Nahbilder von vorn, seitlich, hinten |
| 2 | Waffen und Werkzeuge | 1, 2, 4 | Tische nach Halter-Ort (Hüfte, Rücken, Hand), Schießstand 10/20/27 m, Tor zur Test-Figur |
| 3 | Kampf | 2, 8, 10 | Übungspuppen, Banditen-Gruppe (erscheint nur in Spielernähe), Deckung; draußen dahinter Wolfsfeld und lange Kampfstrecke |
| 4 | Rohstoffe und Ernte | 3, 5 | Bäume je Holzgruppe, Steine, Erz, Kadaver, Pflanzenreihe, kleiner Wald |
| 5 | Herstellen | 16 | Werkbank, Schmiede als eigene Ecke, Stationen, Roh-Kisten |
| 6 | Bauen | 6 | große ebene Fläche, Hang 15°, Fahne, Bau-Kisten (Stroh, Holz, Stein, Stationen, Pläne) |
| 7 | Essen, Tiere, Feld | 14, 15 | Lagerfeuer, Kochstellen, Beete, Ställe, Futtertröge, Essens-Tisch |
| 8 | Wasser | – | Becken mit flachen Ausstiegen an allen Seiten (die Ecke am alten Becken, an der man nicht herauskommt, fällt weg) |
| 9 | Bewegung | 7, 9 | Zaun 1 m, Mauer 1,5 m, Kante 2 m, Ausdauer-Strecke |
| 10 | Schlafen und Klima | 7, 12 | Bett, Schlafrolle, Dach mit Feuer, Kälte-Feld |
| 11 | Materialraum | – | Böden, Wände, Blut-Abziehbilder wie bisher |
| 12–14 | frei | 10 und Phase 2 | Tod/Grab, Dorf, Zauber |

### Grundriss: kleines Dorf (28.10.)

S7even gefiel das erste Raster optisch nicht. Gewählt: „Platz mit Gassen“, dazu „sei kreativ“. Darum sieht V2 aus wie ein kleines Dorf, nicht wie ein Schachbrett:

- **Mitte:** runder Marktplatz (36 m) mit Wegweisern. Von dort führen krumme Gassen (6 m breit) zu jedem Raum.
- **Jeder Raum hat seine eigene Form:** Kampf ist eine runde Arena im Norden, dahinter draußen Wolfsfeld und Kampfstrecke. Wasser ist ein runder Teich, Rohstoffe ein Waldstück mit freiem Umriss, Bauen eine große Bauwiese mit Hang. Herstellen ist eine Werkstatt mit angebauter Schmiede, Waffen eine Waffenkammer mit 30 m langer Schießbahn.
- **Nachbarn mit Absicht:** Kleidung und Schlafen nah am Platz, Wasser neben dem Bauernhof, Wald neben Werkstatt und Hof, Werkstatt auf dem Weg zur Bauwiese, Waffenkammer auf dem Weg zur Arena.
- **Freie Plätze am Rand:** Friedhof (Tod und Grab), Steinkreis (Zauber), Dorf. Sie können nach außen wachsen.
- Gesamt etwa 270 × 300 m. Alle Maße und Formen stehen in `Tools/testkarte_v2/umzug.json` (Abschnitt `grundriss`), die Zeichnung auf der [Raum-Seite](https://claude.ai/artifact/StH9PxVmaAraMvuFerv1Cu). Der Rohbau nutzt später genau diese Zahlen.

### Gebaut (28.10. abends, S7even: „bau den rest fertig komplett, Sichtung danach“)

- Grundriss an die echten Größen angepasst: Musterhalle 74 × 52 m (der alte Materialraum ist 70 × 48 m), Schießbahn 32 × 12 m, Hütte 28 × 22 m, Kampfstrecke (140 m) und Wolfsfeld eigenständig im Norden, Steinkreis nach Nordosten. Materialraum und Bewegung getauscht (S7even).
- Boden: Brushify-Landschaft, die S7even von Hand angelegt hat (Python kann in 5.8 keine Landschaft anlegen). Höhe und Malschichten kommen aus `landschaft.py`. Der Badeteich ist eine runde Mulde mit flachem Ufer (S7even: größer zum Schwimmen und Angeln), Wasser und Schwimm-Volumen 40 × 40 m, Angelsteg.
- Häuser mit Holz- oder Steinboden, Marktplatz aus Pflasterplatten, Arena und Schießbahn als Sand, Wald als Waldboden mit Ästen, Gassen und Hof als Erdwege.
- Raum Kleidung: sieben Holzpuppen ohne Kopf mit je einem Set (Leinen, Wolle, Leder, Schurke, Kette, Paladin, Bürger), davor je eine Kiste mit genau diesem Set (S7even 28.10.), Spiegel-Ecke mit Licht und drei Kameras.
- Der alte DVS-Himmel zieht nicht mit, V2 hat Ultra Dynamic Sky. Die drei unklaren Teile bleiben auf der alten Karte, bis S7even entscheidet.

### Bau-Weg (für den späteren Plan)

1. Neues Skript legt nur die leere Karte `L_AshTests_V2` mit Boden, Wänden, Schildern und Prüfpunkten an. Es weigert sich, eine vorhandene Karte zu überschreiben.
2. Inhalte werden aus der alten Karte **kopiert**, nicht neu gebaut: je Raum eine Liste „alte Ordner → neuer Raum“, das Skript setzt die Teile versetzt in den neuen Raum. Die alte Karte bleibt dabei unberührt.
3. Prüfungen werden auf die Prüfpunkte umgestellt, Raum für Raum, jeweils mit einem Lauf.
4. Handtest-Runde durch alle Räume. Erst nach S7evens Ja wird V2 Startkarte des Editors.
5. Die alte Karte bleibt danach als Archiv liegen. Löschen nur mit Ja von S7even.

## Was nicht dazugehört

- Kein Umbau der alten `L_AshTests`.
- Kein neues Tal, keine Landschaft mit Gelände über den Hang hinaus.
- Kein neues Spielsystem. Die Räume zeigen nur, was die Kapitel schon gebaut haben.
- Kein Teleport-Menü. Erst wenn die Wege zu lang werden, wird ein Konsolenbefehl „geh zu Raum X“ erwogen.

## Offene Fragen

1. ~~Himmel~~ – entschieden 28.10.: neuer Himmel aus Kapitel 12 (siehe Vorgaben).
2. ~~Wer baut die Räume~~ – S7even 28.10.: Claude baut alles fertig, S7even sichtet danach und ändert.
3. ~~Wann gebaut wird~~ – entschieden 28.10.: nebenbei. Aufgabe 1 läuft ohne Editor sofort, der Rest immer dann, wenn kein anderes Kapitel im Editor baut.
4. ~~Prüfungen während des Umbaus~~ – entschieden 28.10.: alle Prüfungen laufen weiter auf der alten Karte. Erst wenn eine Gruppe umgestellt und auf V2 grün ist, läuft sie nur noch auf V2.
