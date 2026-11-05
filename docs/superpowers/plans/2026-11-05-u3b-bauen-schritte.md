# Plan: U3b „Bauen“, Schritte bis zum Handtest

Datum: 2026-11-05 (Nachtmodus, ohne Editor vorbereitet, in H:\ASH nur Dateilisten gelesen) · Bezug: [U3-Plan, Teil U3b](2026-11-05-u3-umrechnung.md#aufgaben-u3b-bauen), [STAND-Sichtung](../../analysis/2026-11-05-stand-sichtung-umzug.md), Zuordnung [`Tools/ash_tables/u3b_bauteile.csv`](../../../Tools/ash_tables/u3b_bauteile.csv)

## Ziel
U3b baut in H:\ASH auf dem UMPS-Bausystem, Grundlage ist die Zuordnung in der CSV:
- alle 123 Ash-Hausteile (Stroh, Holz, Stein) mit UMPS-Vorschau, Einrasten, Aufwerten und Rückgabe beim Abriss
- die Fahne statt Cupboard
- 74 platzierbare Dinge: Schlafrolle, Kisten, Zäune, Fackeln, Deko, die Stationen aus U3a

Das Kapitel endet mit Plätzen auf `L_AshTests` (H:\ASH) und einem Handtest mit zwei Fenstern.

**Vorgabe S7even 05.11. abends (Bildrunde Bauanzeige):** Hausteile bleiben **Gegenstände**, die an Werkbank oder Station hergestellt und dann aus Inventar oder Schnellleiste gesetzt werden (wie im alten Ash, ARK, Conan). Setzen kostet keine Rohstoffe; die UMPS-Kostenzeile mit Rohstoffen „macht keinen Sinn, da das Teil fertig gebaut im Inventar liegt“. Aufwerten und Reparieren kosten weiter Rohstoffe. Anzeige siehe U4b-Schritte, Schritt 11.

## Voraussetzungen
- Der Handtest von U3a ist bestanden (Entscheidung 0010). Vorher wird hier nichts gebaut.
- Gegenstände, Rezepte und Stationen aus U3a liegen in `DT_ItemData` und den Rezept-Tabellen. Die ID des Kochtopfs steht fest (Zeile „(ID aus U3a)“ in der CSV nachtragen).
- Editor auf Englisch, MCP auf Port 8000. Vor jedem Skript prüfen, ob Play läuft. Beim Beenden des Editors das Fenster „Save Content“ prüfen.
- Ordner nach `umps-ordner-buildings`: Hausteile unter `/Game/Ash/Buildings/<Thatch|Wood|Stone>/<Teil>/`, Platzierbares unter `/Game/Ash/Buildings/Props/` und `/Game/Ash/Buildings/Fences/`, Stationen unter `/Game/Ash/Buildings/CraftingStations/<Station>/`. Muster aus U1: `BP_AshWall_Wood` und `BP_AshWallGhost_Wood`.
- Fremd-Modelle (House Forge) nach `/Game/Vendor/HouseForge_01/`. Sie liegen nicht im Git, also `H:/ASH_Sicherung` erneuern.

### Die Zuordnung (`u3b_bauteile.csv`, 197 Zeilen)
| Gruppe | Aufgabe | Zeilen | Inhalt |
|---|---|---|---|
| Hausteil | b1 | 62 (26 Formen) | Formen mit UMPS-Gegenstück oder UMPS-Vorbild: Fundament, Dreieck-Fundament, Decke, Dreieck-Decke, Wände, Fenster- und Türrahmen, Schrägwände, Balkenrahmen, Dächer, Treppe, Rampe, Tür, Fenster |
| Hausteil | b4 | 61 (31 Formen) | Ash-Sonderformen mit eigenen Andockarten: Balken, Pfeiler, Randleisten, Geländer, Treppengeländer, Dachecken, Dachenden, Dachüberstand, Läden, halbe, doppelte und lange Treppen und Rampen |
| Platzierbar | b3 | 74 | 14 mit genauem UMPS-Gegenstück (Bett, Kisten, Fackeln, Feuer, Ofen, Tische, Stuhl, Teppiche, Übungspuppe, Zauntor), 60 neu auf UMPS-Vorbild (Fahne, Deko, Zäune, Palisaden, Schlösser, Beete, Stationen, Schlafrolle) |

Spalten: `ash_id`, `name_en`, `form`, `stufe`, `ash_quelle` (alte Klasse oder alter Name), `umps_teiltyp` (`E_BuildingPart` bzw. `E_BuildingType`), `umps_vorbild` und `umps_geist_vorbild` (UMPS-Klassen in `/Game/Ash/Buildings/Blueprints/Final` und `/Ghost`), `ash_klasse_neu`, `ash_geist_neu`, `art`, `andockart`, `gibt_ash_andock` (Form trägt Ash-Andockpunkte für andere), `aufwerten_zu`, `hinweis`.

`E_BuildingPart` hat laut Datei 8 Werte: Floor, Wall, Ground, Special, Roof, Foundation, AngledFoundation, AngledFloor. Ein eigener Wert für Treppen fehlt, deshalb steht bei Treppe und Rampe „Ground?“. Bei den b4-Formen steht „?“.

Erzeugt wurde die CSV aus `hausteile_plan.py` (`teile()`, `FORMEN`, `ANDOCK`, `naechste()`), `u3_umbenennen.csv` und dem Umfang aus `u3_umfang.py` (nur, was im Spiel erreichbar ist). Ställe sind nach der STAND-Sichtung Nr. 52 nicht drin. Das Erzeuger-Skript liegt nur im Notizordner. Wenn die CSV nachgezogen werden muss, gehört es nach `Tools/ash_tables/u3b_bauteile.py`.

### Abgleich mit U3a (05.11. nachts, U3-Chat, [Bericht U3a](../../analysis/2026-11-05-umps-u3a-bericht.md))
- **IDs:** Alle 197 `ash_id` stehen in der eingespielten `DT_ItemData`. Die Kochtopf-Zeile heißt jetzt `Ash_Build_CookingPot`.
- **Stationen:** 13 Zeilen zeigen jetzt auf die U3a-Klassen `BP_AshStation_<Station>` (Kind von `BP_Workbench`, eigene Rezept-Tabelle). Es fehlen nur Geist, Modell und `BuildingData`. Der Schmelzofen ist damit eine Rezept-Station wie die anderen (Festlegung U3-Plan), der UMPS-Veredel-Ofen bleibt daneben. `Ash_Build_CompostBin` hat keine U3a-Klasse, also kein Rezept.
- **Einspielen (Schritt 3, 4, 6):** Statt `gen_build_items.py` + `apply_slice.py` die U3a-Kette nutzen. `u3_umrechnen.py` bekommt `BuildingData` und die Aufwert-Zeilen dazu, `u3_einspielen.py` vergleicht mit dem zuletzt eingespielten Stand (`H:/ASH/Saved/u3/eingespielt/`). Die Platzierbaren stehen heute mit der Vorlage `Wood` darin (keine Halte-Klasse), sie brauchen `Holdable Class = BP_Holdable_Building`.
- **Kisten (Schritt 6, 8):** `Inventory` und `Inventory Size` sind an gesetzten Kisten gesperrt, und UMPS legt das Inventar beim Start neu an. Die 20 Plätze gehören als Standardwert in die Kisten-Klasse. Testplätze füllt man mit Welt-Gegenständen (`BP_InventoryItem`, „Item Data“), so wie `u3_testkarte.py` es macht. Eine „Kiste mit allen Teilen“ gibt es deshalb nicht.
- **Testkarte (Schritt 8):** `u3_testkarte.py` lässt sich um den Hof „Bauen“ erweitern (Boden nur auf der Landschaft, eigene Actors je Ordner, wiederholbar).

## Aufgaben

### Schritt 1: Im Editor ablesen (etwa 20 Minuten, nur lesen)
- Schritte: An `BP_BuildingPart`, `BP_StairsPart`, `BP_WoodenWallEdgePart`, `BP_WoodenDoorsPart`, `BP_Cupboard` und `BP_Holdable_BuildingPlan` ablesen:
  1. den Teiltyp von Treppe und Rampe (Ground oder anderes)
  2. ob `WallEdge` die Giebel- bzw. Schrägwand ist
  3. wie UMPS einrastet (Andockpunkte je Teiltyp, Abstand, Raster 3 m oder anders)
  4. was `SERVERDestroyBuilding` zurückgibt (`DecraftItems`)
  5. wie Cupboard den Bereich prüft
- Prüfung: Antworten in die CSV (`umps_teiltyp`, `hinweis`) und in diesen Plan. Die „?“-Zeilen sind danach entschieden.
- Commit: G:\Game, CSV und Plan.

**Befund Schritt 1 (05.11. nachts, U3-Chat, im Editor nur gelesen, Graphen als DSL):**
1. **Teiltyp:** `Get Part Type` liefert bei Fundament, Boden, Tür und Fenster `NewEnumerator0`, bei Wänden, Türrahmen, Halbwand und `WallEdge` `1`, bei Treppe und Wendeltreppe `3`, beim Dach `5`, beim schrägen Fundament `7` und beim schrägen Boden `8`. Nach der Reihenfolge der Anzeigenamen (Floor, Wall, Ground, Special, Roof, Foundation, AngledFoundation, AngledFloor) ist `3` = **Ground**: Treppe und Rampe sind „Ground“. Dass Fundament und Tür `0` (Floor) melden, ist UMPS-eigen, bitte beim ersten Setzen bestätigen. In der CSV sind alle 63 „?“- und „Ground?“-Zeilen jetzt gefüllt: Treppen und Rampen Ground; Geländer, Treppengeländer, Pfeiler, Balken und Randleisten Wall; Dachecken und Dachenden Roof; Läden Special (Vorschlag nach UMPS-Vorbild, Spalte `hinweis`).
2. **`WallEdge`:** Teiltyp Wall, Kollisionskasten dünn (Breite 10) und um 60/65 cm versetzt, Andockpunkte nur für Böden bei ±100 cm. Vermutung: die Giebel- bzw. Schrägwand über einer Wand. Bild prüfen, bevor die Ash-Schrägwand darauf aufbaut.
3. **Einrasten:** Raster 300 cm. Das Fundament gibt Wände bei ±150 cm (Höhe 50), Böden und Fundamente bei ±300 cm, schräge Teile bei ±235 cm, Dächer bei ±150 cm. Die Treppe gibt Ground und Floor bei −300/150 cm, Wand und Dach bei −125/125 cm. Je Teil gibt es acht Funktionen `Get <Typ> Locations`. Die Vorschau holt den nächsten Punkt (`FindClosestLocation`), sonst den Trefferpunkt plus `VectorModification` des Geists. Der Treppen-Geist erlaubt frei gesetzt nur Landschaft und StaticMeshActor als Untergrund.
4. **Abriss:** `SERVERDestroyBuilding` gibt **nichts** aus `DecraftItems` zurück. Es prüft, ob das Teil zu einem Cupboard gehört, in dem der Spieler berechtigt ist, ruft `AshRefund` und dann `DestroyActor`. Weg für Schritt 5: `AshRefund` allgemein machen (Zeile über `FinalBuildingClass` suchen), nicht `DecraftItems`.
5. **Cupboard:** Bauen geht nur, wenn der Geist mit der Zone eines Cupboards überlappt (`IsParentalCupboard` → `DoBuildCheck`). Abreißen geht nur mit Berechtigung („Privilege Players“, Eintrag beim Interagieren mit dem Cupboard). Die Zone ist eine eigene Komponente mit Material `M_BuildZone`. Für die Fahne also: Cupboard-Klasse als Vorbild, Modell und Name tauschen, Zone-Größe dort einstellen. Die Ausnahmen (Schlafrolle, Feuer) brauchen eine Abkürzung in `DoBuildCheck`.

### Schritt 2: `hausteile_plan.py` auf UMPS umstellen (ohne Editor)
- Schritte: `ELTERN` und `KLASSEN` aus der CSV lesen (`umps_vorbild`, `ash_klasse_neu`). Neue Funktionen `geist(form, stufe)` und `klasse(form, stufe)`, je Form **und** Stufe eine Klasse, weil `GhostMesh` eine Klasse ist und die Rückgabe eine eindeutige Klasse braucht. `bauzeile()` liefert eine `S_Building`-Zeile nach der Vorlage `Ash_Build_Wall` aus U1. Alte ESRPG-Felder bleiben für G:\Game unverändert, die neuen Funktionen bekommen einen eigenen Schalter.
- Prüfung: `python -I Tools/hausteile_plan.py --pruefen` (neu, mit `assert`): 123 Teile, jede Klasse und jeder Geist eindeutig, jede `aufwerten_zu` zeigt auf ein vorhandenes Teil.
- Commit: G:\Game.

### Schritt 3: Hausteile b1 anlegen, Gruppe für Gruppe
Reihenfolge der Gruppen: Boden → Wände → Dach → Treppen → Türen und Fenster. Jede Gruppe ist ein eigener Durchlauf.
- Schritte: `setup_hausteile.py` (Ziel H:\ASH) legt je Zeile Klasse (Kind von `umps_vorbild`) und Geist (Kind von `umps_geist_vorbild`) an. Das Modell aus House Forge kommt als `AshMesh` dazu. Kollision 1:1 vom UMPS-Teil, erst ohne Ash-Andockpunkte. Dann schreibt `gen_build_items.py` die Zeilen für `DT_ItemData` (`BuildingData`) und die Rezepte, eingespielt über `apply_slice.py` (angepasst, ohne `reload_packages`). Symbole mit `render_icons.py` in Stücken zu 10.
- Prüfung: `check_hausteile.py formen` und `setzen` grün. Je Gruppe auf einem Server und einem Client setzen und einrasten, speichern und laden.
- Prüfpunkte aus STAND:
  - Nr. 42: Treppen begehbar (Lauframpe 41°)
  - Nr. 44: Treppe, Zaun und Tür richtig herum
  - Nr. 35 und 37: Wand, Rampe und Fundament rasten mit weniger Punkten
- Commit: `s7games/Ash`, eine Gruppe je Commit.

### Schritt 4: Aufwerten (b2)
- Schritte: Die 94 Aufwertungen als Zeilen in `DT_Crafting_Building`. `UpgradeBuildingID` aus der Spalte `aufwerten_zu` (Stroh → Holz → Stein, Varianten über `naechste()`).
- Prüfung: Stroh-Wand → Holz → Stein, die Kosten werden abgezogen, das Teil bleibt an derselben Stelle stehen. Zwei Fenster.
- Commit: `s7games/Ash`.

### Schritt 5: Rückgabe und Fahne (b3, erster Teil)
- Schritte: Nach dem Befund aus Schritt 1 entweder `DecraftItems = (eigene ID, 1)` je Zeile (dann `AshRefund` und Tag an der Timber Wall entfernen) oder `AshRefund` sucht die Zeile über `FinalBuildingClass`. Cupboard wird zur Fahne `Ash_Build_Flag`: Modell, Name, Bereich. Die Ausnahmeliste (Schlafrolle, Feuer) steht an der Fahne.
- Prüfung: Drei verschiedene Teile abreißen, jedes kommt zurück, auch nach dem Laden. Ohne Fahne lässt sich nichts bauen außer Schlafrolle und Feuer.
- Commit: `s7games/Ash`.

### Schritt 6: Platzierbares (b3, zweiter Teil)
- Schritte: Die 74 Zeilen der Gruppe „Platzierbar“ als Kinder ihres `umps_vorbild`.
  - Kisten mit 20 Plätzen (Nr. 50, drei Truhen)
  - Zäune und Palisaden nach der Timber Wall (Nr. 52)
  - Fackeln
  - Schlafrolle und Bett (Nr. 104)
  - Deko als Prop
  - Stationen aus U3a setzbar, mit eigenem Geist je Station
  - Läden und Fenster mit E öffnen (Nr. 45, Zustand als RepNotify wie in G:\Game)
- Prüfung: Jede Zeile einmal setzen. Kiste öffnen, 20 Plätze, Inhalt bleibt nach dem Laden. Zaun und Tor öffnen beim Gast. Schlafrolle setzt den Wiedereinstieg.
- Commit: `s7games/Ash`, Kisten und Zäune getrennt von der Deko.

### Schritt 7: Ash-Sonderformen (b4)
- Schritte: Die 61 Zeilen mit `aufgabe = b4`. Die Andockpunkte aus `ANDOCK` als „Get … Locations“ in den Ash-Klassen, für die Halter mit `gibt_ash_andock = ja`. Danach die Sonderregeln einzeln:
  - Dach braucht zwei Halter
  - Decke als Balkon (`setup_decke_stuetze.py`)
  - Nachbarbox für Dachüberstand und lange Treppen
  - Treppe auf Fußpunkten
  - Läden am Fenster (`setup_laden.py`)

  Wenn hier Andockpunkte ohnehin neu entstehen, prüfen, ob sie sich aus einem 3-m-Raster erzeugen lassen (Nr. 147).
- Prüfung: `check_hausteile.py` grün. Die Punkte aus den Handtests vom 02. und 03.11. wiederholen:
  - Nr. 35, 36, 37, 38, 40 und 43: Wand, Dachecke, Rampen, waagrechter Pfeiler, Balkenstöße, Pfosten
- Commit: `s7games/Ash`, eine Gruppe je Commit (Balken und Pfeiler, Randleisten und Geländer, Dach, Treppen, Läden).

### Schritt 8: Testkarte `L_AshTests` (H:\ASH)
- Schritte: Neuer Hof „Bauen“ mit blauen Schildern und Prüfpunkten:
  - **Platz B1 Boden, B2 Wände, B3 Dach, B4 Treppen, B5 Türen und Fenster:** je eine Kiste mit allen Teilen der Gruppe in Stroh, Holz und Stein, dazu ein fertig gesetztes Beispiel
  - **Platz B6 Aufwerten:** eine Stroh-Wand und eine Kiste mit Holz und Stein
  - **Platz B7 Fahne:** eine Fläche ohne Fahne (Bauen gesperrt) und eine mit Fahne, daneben Schlafrolle und Feuer ohne Fahne
  - **Platz B8 Platzierbares:** Kisten, Zäune, Fackeln, Deko, Stationen
  - **Platz B9 Sonderformen:** ein Fachwerk-Beispiel mit Balken, Pfeilern, Dachecken und Läden
  - die Fertighäuser aus G:\Game (Nr. 42), wenn sie mit den neuen Klassen gebaut werden können
- Prüfung: Jede Kiste liefert das, was ihr Schild nennt. Die Raum-Übersicht wie `Tools/testkarte_v2/umzug.json` gibt es für H:\ASH noch nicht, sie wird hier angelegt.
- Commit: `s7games/Ash`.

### Schritt 9: Handtest U3b (b5)
- Schritte: Handtest-Seite als Artifact mit Urteils-Knöpfen. Englische Spielnamen, genau angeben, was aus welcher Kiste wohin kommt. Listen-Server mit zwei Spielern. Liste nach `docs/tests/`.
- Prüfung: Handtest bestanden.
- Commit: `s7games/Ash` und Handtest-Liste in G:\Game.

## Abschluss
- Bericht nach `docs/analysis/` (Gebaut, Entscheidungen, Gelernt, Fehler, Offen), Zeile in `docs/STAND.md`, Kapitel-Stand in `docs/ROADMAP.md`, Push `s7games/Ash` (Token tippt S7even).
- Die 15 U3b-Punkte der STAND-Sichtung gelten damit als umgezogen (Nr. 26, 34–38, 40, 42–45, 50, 52, 104, 147). Der Handtest Kapitel 6 im alten Ash entfällt (Nr. 34).
- Schätzung bleibt 3–4 Tage. Schritt 7 ist der größte Brocken: rund ein Drittel der Teile und die meisten Fallen aus G:\Game (`bauteile-house-forge`).

## Offene Fragen an S7even
1. Sollen die Deko-Teile aus ESRPG (12 Gemälde, Töpfe, Regale, Teppiche) in U3b mit Platzhalter-Modellen umziehen oder warten, bis es Ash-Modelle gibt?
