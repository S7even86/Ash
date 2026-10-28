# Testkarte V2 – Plan

Stand 28.10.2026. Gehört zum [Entwurf](../specs/2026-10-28-testkarte-v2-design.md). S7even wollte erst den Plan sehen und dann entscheiden, wer welche Räume baut (28.10.).

## Ziel

Die neue Karte `L_AshTests_V2` mit 15 Räumen nach Kapiteln, dem neuen Himmel aus Kapitel 12 und festen Prüfpunkten. Die Inhalte kommen aus der alten `L_AshTests`. Die alte Karte bleibt unverändert, bis S7even V2 abnimmt.

## Voraussetzungen

- Gebaut wird nebenbei (S7even 28.10.): Aufgabe 1 sofort ohne Editor, die Aufgaben 2–5 nur, wenn kein anderes Kapitel im Editor baut (Entscheidung 0010).
- Vor jedem Skript: Play aus, `L_AshTests` gespeichert. Nur kleine Stücke, kein Play bei ausgeschaltetem Bildschirm.
- Prüfungen laufen bis zum Umstieg ihrer Gruppe weiter auf der alten Karte (S7even 28.10.).
- Wer welche Räume baut, entscheidet S7even nach Aufgabe 1 an der Raum-Skizze.

## Aufgaben

### Aufgabe 1: Aufteilung festlegen (ohne Editor)

- Schritte: Eine Liste „alter Ordner bzw. Teil → neuer Raum“ für alle 21 Ordner der alten Karte (`Tools/testkarte_v2/umzug.json`). Raumgrößen und Lage im Kreis um die Mitte festlegen, mit Platz zwischen den Räumen.
- Was wegfällt, steht als eigene Liste dabei: Waffenregal mit ESRPG-Low-Poly-Waffen, alte Himmelskugel und alter Höhennebel. Sie werden nur nicht mitkopiert, gelöscht wird nichts.
- Prüfung: Jeder Teil der alten Karte steht genau einmal in der Liste (mitnehmen oder weglassen). Das prüft ein kleines Skript gegen die Bestandsliste vom 28.10.
- Ergebnis für S7even: eine Seite mit der Raum-Skizze. Hier entscheidet S7even, welche Räume S7even selbst baut.
- Commit: Liste, Skizze.

### Aufgabe 2: Leere Karte mit Rohbau

- Schritte: Neues Skript `Tools/testkarte_v2/rohbau.py` legt `L_AshTests_V2` an: Boden, Wände, blaue Raumschilder, Startpunkte in der Mitte und Prüfpunkte je Raum (`V2_<Raum>_P1` …). Das Skript bricht ab, wenn die Karte schon existiert. So kann es nie über S7evens Handarbeit laufen.
- Räume, die S7even selbst bauen will, bekommen nur Boden, Schild und Startpunkt.
- Prüfung: Karte öffnet sich, Liste der Prüfpunkte stimmt mit Aufgabe 1 überein, ein Bild von oben.
- Commit: Skript, Karte (nach Ja von S7even, weil sie in `Ash/Content` liegt).

### Aufgabe 3: Neuer Himmel

- Schritte: Himmel wie auf `L_AshTests_UDS` einsetzen, Treiber `Ash_SkyDriver` von der alten Karte übernehmen.
- Prüfung: die vorhandene Prüfung `check_weather_uds.py` auf V2 laufen lassen (zwei Spieler), dazu ein Bild bei Tag und eins bei Nacht.
- Commit: Karte.

### Aufgabe 4: Inhalte umziehen, Raum für Raum

- Schritte: Skript `Tools/testkarte_v2/umziehen.py <Raum>` kopiert die Teile aus der alten Karte in den neuen Raum, versetzt um den Raum-Abstand, und hängt sie in den Ordner `V2/<Raum>`. Ein Raum pro Lauf. Danach speichern.
- Reihenfolge nach Nutzen: Mitte, Kleidung, Waffen, Kampf, Bauen, Essen/Tiere/Feld, Rohstoffe, Herstellen, Wasser, Bewegung, Schlafen/Klima, Materialraum.
- Neu und nicht nur umgezogen: Spiegel-Ecke im Kleidungsraum (festes Licht, Kamera-Punkte vorn/seitlich/hinten), Wasserbecken mit flachen Ausstiegen an allen Seiten, Bewegungs-Strecke (Zaun 1 m, Mauer 1,5 m, Kante 2 m).
- Prüfung je Raum: Zahl der kopierten Teile gleich der Liste, ein Bild. Gegner und Tiere nur über die vorhandenen Spieler-Nähe-Auslöser.
- Commit: je Raum einer.

### Aufgabe 5: Prüfungen umstellen

- 38 Prüfungen nennen `L_AshTests` fest, viele mit Koordinaten. Sie bekommen eine gemeinsame Hilfe „Prüfpunkt holen“ (`Tools/testkarte_v2/punkt.py`), die einen Punkt nach Namen sucht. So entfällt jede Koordinate im Skript.
- Gruppen in dieser Reihenfolge, je Gruppe ein Lauf mit zwei Spielern:
  1. Kampf: combat, combat_view, bandits, kampfecke, uebungsplatz, wolf, weapons, bogen, dodge_release
  2. Bauen und Herstellen: building_meshes, hausteile, build_refund, hammer_klick, crafting, station_level, kiste_folge, test_tisch, item_bps
  3. Überleben: survival, campfire_damage, sleep_fade, tod_grab, tod_zweimal, water, water_volumes
  4. Figur und Bewegung: figur_koop, first_person, fp_holdpose, gasp_bewegung
  5. Himmel und Bild: weather, weather_fx, weather_uds, rain_night, fog, lumen_option
  6. Oberfläche und Netz: menus, windows, server_rpc
- Die übrigen 60 Hilfs-Skripte, die `L_AshTests` nennen (alte place_*-Skripte, Rohbau), werden nicht umgestellt. Sie gelten nur für die alte Karte.
- Prüfung: alle 38 grün auf V2.
- Commit: je Gruppe einer.

### Aufgabe 6: Handtest

- Handtest-Seite mit Urteils-Knöpfen (passt / falsch / später): je Raum ein Rundgang mit zwei Spielern.
- Commit: Seite, Liste in `docs/tests/`.

## Abschluss

- Nach S7evens Ja: Startkarte des Editors in `Ash/Config/DefaultEngine.ini` (`EditorStartupMap`) auf V2 umstellen, Anleitung `editor-einstellungen.md` um einen Abschnitt „Testkarte V2: Räume und Prüfpunkte“ ergänzen.
- Die alte `L_AshTests` bleibt als Archiv liegen. Löschen nur mit Ja von S7even.
- STAND, Roadmap und Gedächtnis (`testgelaende.md`) nachtragen.

## Grobe Größe

Aufgabe 1 ohne Editor, ein Abend. Aufgaben 2–4 zwei bis drei Abende im Editor. Aufgabe 5 ist der größte Teil, zwei Abende. Aufgabe 6 macht S7even.
