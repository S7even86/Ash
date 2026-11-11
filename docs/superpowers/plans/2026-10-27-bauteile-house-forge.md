# Bauteile aus House Forge – Bauplan (Kapitel 6 Bauen, Teil Bauteile)

> **Für ausführende Agenten:** Pflicht-Skill superpowers:subagent-driven-development (empfohlen) oder superpowers:executing-plans. Schritte mit Kästchen (`- [ ]`).

**Ziel:** Die 131 Bauteile von House Forge (Primitiv 49, Holz 41, Stein 41) werden spielbare Ash-Gegenstände: herstellen, aus dem Inventar setzen, im 3-m-Raster einrasten, mit dem Hammer aufwerten (Primitiv → Holz → Stein), abreißen und zerstören mit Rückgabe, im Koop und nach dem Laden richtig.

**Architektur:** Weg A. Das ESRPG-Bausystem bleibt die Grundlage. Je **Form** gibt es eine Ash-Kindklasse `BP_AshBuild_<Teil>` (63 Stück) mit Baukollision, Stützpunkten und Andockpunkten. Das Modell je Stufe steht in der Tabellenzeile `DT_BuildingObjects`, denn ESRPG tauscht beim Aufwerten nur Zeile und Modell, nie die Klasse. Alle Werte stehen in **einer** Quelldatei `Tools/hausteile_plan.py`. Die vorhandenen Werkzeuge schreiben daraus Tabellen, Rezepte und Klassen.

**Technik:** Unreal 5.8, Editor-Python über `Tools/ue_remote.py` (Engine-Python), Lager-Skripte ohne Fenster über `UnrealEditor-Cmd.exe -run=pythonscript`, Blueprint-DSL nur zum Lesen (`Tools/archiv-altes-ash/dump_bp_dsl.mjs`), Git Bash, Play-Prüfungen über `Tools/run_check.sh`.

**Entwurf:** [2026-10-27-bauteile-house-forge-design.md](../../archiv/vor-umps/superpowers/specs/2026-10-27-bauteile-house-forge-design.md). Bindend sind auch die Nachträge unten unter „Abweichungen vom Entwurf“.

## Ziel

Der Spieler baut ein Haus aus House-Forge-Teilen in drei Stufen. Es sieht gebaut aus, nicht wie ein Baukasten. Alles läuft über die ESRPG-Bauabläufe, die heute schon für Koop und Speichern sorgen.

## Voraussetzungen

- **Start erst nach Freigabe des Kapitels** (Regel 0010). Heute fehlt der Schwert-Handtest, und im Editor baut das Himmel-Kapitel. Aufgabe 0 und Aufgabe 3 laufen ohne Editor und dürfen vorher erledigt werden.
- Das Lager `G:/AshLager` ist zu, außer in Aufgabe 1 (ohne Fenster) und Aufgabe 2.
- Vor jedem Editor-Skript `Ash/Saved/ClaudeSlot.txt` lesen und belegen (Regel concurrent-sessions, 27.10.) und `LevelEditorSubsystem.is_in_play_in_editor()` prüfen. Läuft Play: warten.
- Freier Platz auf G: mindestens 15 GB (heute 28 GB; Kopie 3,9 GB plus Shader und Nanite-Aufbau).

## Abweichungen vom Entwurf (Nachtrag 27.10. aus der Planung, S7even bestätigt sie mit dem Plan)

1. **Klasse je Form statt je Stufe und Form.** ESRPG `CompleteUpgrade` setzt nur `BuildingObjectHandle = UpgradeObject` und lässt den Actor stehen (Leser ESRPG-Bauen, Bytecode `BP_Building_BaseObject`). Mit einer Klasse je Stufe blieben nach dem Aufwerten Kollision und Andockpunkte der alten Stufe. Darum teilen sich alle Stufen einer Form eine Klasse. Das Modell kommt aus der Tabellenzeile. Ort: `Content/Ash/Systems/Building/BP_AshBuild_<Teil>`, **ohne** Stufen-Unterordner.
2. **CorrectMeshTransform nie neutral.** ESRPG setzt die Modell-Korrektur nur, wenn sie nicht neutral ist (`UpdateBuildingVariables`). Sonst bliebe nach dem Aufwerten die Korrektur der Vorstufe stehen. Jede Stufenzeile bekommt darum eine Korrektur, mindestens z +0,01 cm.
3. **Türen und Fenster bekommen neue Ash-Zeilen.** Die ESRPG-Gegenstände `Building_Door`, `Building_Reinforced_Door` und `Building_Window` kommen auf die Sperrliste `Tools/disabled_items.csv` (nichts wird gelöscht). Im Entwurf stand „drei ESRPG-Türen“, es sind zwei Türen und ein Fenster. Die Kosten der Holz- und Stein-Tür übernehmen die ESRPG-Werte: Holz 10 Holz (`Character_Door`), Stein 5 Bretter und 4 Eisenbarren (`Workbench_Reinforced_Door`).
4. **Herstell-Fenster:** Die Stufe trennt sich über den Herstellort (Primitiv aus der Hand, Holz und Stein an der Werkbank). Dazu kommen zwei neue Gruppen, „Treppen und Rampen“ und „Kleinteile“, zu den vorhandenen Fundamenten, Wänden, Dächern und Türen und Fenstern.
5. **Doppelte und lange Geländer** kosten ½ (Kleinteil × 2), nicht 2 wie eine ganze doppelte Treppe.
6. **„Zaunfundament“ ist ein Balkenrahmen** (zwei Pfosten mit Kopfbändern, Bild Nr. 56). Name „Balkenrahmen“, Andocken wie eine Wand, Kosten ¼.
7. **Giebelwand und halbes Strohdach** (`Ash_Build_RoofWall`, `Ash_Build_TopRoof` und die Stein-Fassungen) kommen auf die Sperrliste. Auf `L_AshTests` und im Tal steht keines davon (Leser Prüfungen, grep).

## Fragen an S7even vor dem Start (je eine Runde)

- **Stroh aus der Hand:** Primitiv braucht 6 Stroh je Wand. Stroh gibt es heute nur aus Schilf (50 %, 1–2) oder an der Werkbank (2 Fasern). Vorschlag: `Ash_Recipe_Straw` auch aus der Hand (Liste `Character/Workbench`).
- **Stein-Tür mit Eisen:** Die ESRPG-Kosten verlangen 4 Eisenbarren. Bleibt das so, oder soll die Stein-Tür im Slice ohne Eisen gehen (zum Beispiel 5 Bretter und 4 Stein)?

## Global Constraints

- Nur Primitiv, Holz und Stein. Metall, Misc, Fertighäuser und `Viking_Village_Props` (außer den 18 Dateien aus dem Essen-Umzug) bleiben im Lager.
- Ablage: Modelle unter `Content/Vendor/HouseForge_01/` (gleiche Pfade wie im Lager), Klassen unter `Content/Ash/Systems/Building/`. Sonst nichts in `Ash/Content` ohne Frage an S7even.
- Raster 300 cm wie ESRPG (`GridFoundationOffset 300`, Wandhöhe 300). Die House-Forge-Modelle werden per CorrectMeshTransform ins Raster gesetzt, nicht skaliert, außer Aufgabe 1 zeigt ein anderes Raster.
- Kosten: Wand der Stufe × Faktor (ganz 1, halb ½, klein ¼, doppelt/lang 2, doppelte/lange Geländer ½), aufgerundet (`math.ceil`), jede Zutat mindestens 1. Primitiv-Wand 4 `Ash_Stick`, 6 `Ash_Straw`, 2 `Component_Fiber`. Holz nach `wood_cost`, Stein nach `stone_cost` (Formeln aus `Tools/archiv-altes-ash/build_items_plan.py:74-91`, Basis = 4 Holz × Faktor).
- Gewicht: Rohstoffgewicht × 3,0 / 2,06 (Holzwand = 3,0 kg), auf 0,1 kg gerundet. Stapel 20.
- Haltbarkeit: Holz = heutiger ESRPG-Wert des Bautyps, Stein = heutiger ESRPG-Stein-Wert, Primitiv = Holz ÷ 2.
- Herstellort: Primitiv Liste `Character` (Start, Beruf Holz 1, 2 Erfahrung), Holz Liste `Workbench` (Start, Beruf Holz 1, 2 Erfahrung), Stein Liste `Workbench` (Beruf Holz 2, 10 Erfahrung). Gruppen g04 und g06 in `ash_recipe_extra.csv` wie heute.
- ESRPG-Assets nur mit Sicherung in `Ash/Saved/VendorBackup/<Datum>/` und Zeile in `docs/reference/esrpg-lehren.md`. Tabellen nur über CSV-Werkzeuge mit Sicherung in `Tools/ash_tables/backup/`, nie über MCP-`DataTableTools`.
- Vor jedem `apply_*`-Skript: keine ungespeicherten Tabellen (`get_dirty_content_packages()` ohne `DT_*`). Sonst stoppen, denn `Table.revert` lädt bei Fehlern per `reload_packages` neu.
- `L_AshTests` nie speichern. `build_testgelaende.py` und `place_test_kisten.py` nie laufen lassen. Prüf-Actors tragen den Tag `AshPruefHaus` und werden nach dem Lauf entfernt.
- Play-Prüfungen in Gruppen von höchstens 3 Läufen, Grafikspeicher vorher mit `nvidia-smi` prüfen (unter 12 GB belegt), nie bei ausgeschaltetem Bildschirm.
- `Tools/archiv-altes-ash/build_recipe_info.py` erst laufen lassen, wenn `--pruefen` Exit 0 gibt (Aufgabe 0).
- Git: auf `phase0-fundament`, vor jedem Commit `git fetch` und `git reflog -3`. Nur eigene Dateien. Kein `git stash`. Tag `vor-bauteile` vor Aufgabe 1.
- Texte Deutsch, Englisch über `Tools/sprache/woerterbuch.csv`. Fenster-Texte nur über `Tools/ash_tables/ash_ui_strings.csv`.

## Review Focus

1. **Aufwerten im Koop:** Nach dem Aufwerten einer Wand sieht der Mitspieler das Modell der neuen Stufe, nicht das alte (`UpdateBuildingVariables` läuft nur auf dem Server) → Probe (f) in Aufgabe 1, Prüfung `koop` in Aufgabe 8.
2. **Vorschau beim Gast:** Setzt der Gast eine Primitiv- oder Stein-Wand, zeigt seine Vorschau dieses Modell und nicht das Holz-Modell der Klasse → Probe (g), Prüfung `koop`.
3. **Gemischte Stufen:** Eine Primitiv-Wand auf einem Holz-Fundament und eine Stein-Decke auf einer Holz-Wand stehen gestützt und an denselben Punkten wie gleiche Stufen → Prüfung `setzen` (gemischtes Musterhaus).
4. **Rückgabe nach dem Aufwerten:** Eine aufgewertete Wand gibt beim Aufheben den Stein-Gegenstand zurück und beim Zerstören die Stein-Kosten → Prüfung `rueckgabe`.
5. **Abriss-Kette mit den neuen Andockarten:** Wird das Fundament zerstört, fallen Wand, Pfeiler, Randleiste und Treppengeländer mit, die an Ash-Andockpunkten hängen → Prüfung `setzen` (Teil Abriss).

---

## Nachträge aus der Gegenlese (28.10., bindend, gehen dem Aufgabentext vor)

Vier Gegenleser (Fakten, Regeln, Entwurfstreue, Machbarkeit) mit je einem Skeptiker haben 40 Befunde bestätigt. Was davon den Aufgabentext ändert:

**Allgemein**
- **N1 Slot und Karte:** Die Slot-Zeile in `Ash/Saved/ClaudeSlot.txt` nach jedem Skript bzw. jeder Play-Gruppe wieder löschen. Einen Wechsel auf `L_AshTests` im Slot und per Nachricht an den Wetter-Chat ansagen. Außerhalb von `run_check.sh` die Karte nur mit `ue_remote.py G:/Game/Tools/load_testgelaende.py` öffnen, nie mit `load_level`. Meldet es „ungespeichert“: nicht laden, fragen.
- **N2 Commits:** nie Ordner und nie Muster wie `Tools/ash_tables/*.csv` vormerken. Vorher `git fetch && git reflog -3 && git diff --cached --name-only`, die letzte Ausgabe muss leer sein. Eigene Dateien einzeln nennen. Geteilte Textdateien mit fremden Zeilen (`ash_ui_strings.csv`, `ash_loot_slice.csv`, STAND/ROADMAP/README) nur mit den eigenen Zeilen vormerken (HEAD-Fassung plus eigene Zeilen über `git hash-object -w` und `git update-index --cacheinfo`, Lehre feedback-git-scope). Binärdateien mit fremden, nicht committeten Änderungen (`BP_BuildingComponent.uasset`, `DT_LootLists.uasset`, `L_AshTests.umap`) nicht ohne Ja von S7even.
- **N3 Speichern prüfen:** Nach jedem Tabellen- oder Bauplan-Skript `get_dirty_content_packages()` und die Änderungszeit der `.uasset` prüfen (`Table.commit` meldet „gespeichert“, auch wenn das Speichern scheiterte). Eigene Pakete einzeln nachspeichern (`save_asset(pfad, only_if_is_dirty=False)`), nie alle.
- **N4 ESRPG-Änderungen:** jede mit Sicherung in `Ash/Saved/VendorBackup/<Datum>/` und Zeile in `docs/reference/esrpg-lehren.md` (Tabellen und `BP_BuildingComponent` eingeschlossen). Die Datei kommt mit in den Commit der Aufgabe.
- **N5 Speicher:** `DT_BuildingObjects` verweist hart auf alle Modelle. Ab Aufgabe 6 lädt jeder Tabellen-Zugriff alle 131. Vor Aufgabe 6 Schritt 5: Ash frisch gestartet, Lager zu. Nach jedem Stück den Arbeitsspeicher (`Get-Process UnrealEditor`) und `nvidia-smi` festhalten. Über 24 GB RAM oder 12 GB Grafikspeicher: abbrechen, S7even fragen.

**Aufgabe 0**
- „Nur anhängen“ reicht nicht, weil das Werkzeug Extra-Rezepte ans Gruppenende hängt. Vorgehen: an `ash_recipe_extra.csv` `Ash_Recipe_CookedEgg,g21,Campfire`, `Ash_Recipe_Linen_Feet,g08,Workbench`, `Ash_Recipe_Leather_Feet,g10,Workbench` anhängen. In `ONE`: `Usable_CookedFish_3`/`_4` = `(1, "", "Raus", 0)`, `Ash_Recipe_Linen_Feet` = `(1, "Leder", "Beruf", 2)`. An `ash_quality.csv` `Ash_Recipe_Linen_Feet,Leinenschuhe` anhängen. Dann die alte Datei sichern, `build_recipe_info.py` einmal laufen lassen und `diff <(sort alt) <(sort neu)` muss leer sein (nur die Reihenfolge ändert sich). Danach `--pruefen` Exit 0. Commit mit `ash_quality.csv` und `ash_recipe_info.csv`.

**Aufgabe 1**
- **(f) in zwei Läufen:** (f1) wie geplant, aber vorher 4 `Component_Stone` ins Inventar des Server-Spielers (`TryAddItem`, Muster `check_campfire_damage.py:90`). Zuerst den Server prüfen (Upgrade gelang, Handle Stein, Modell Stein), erst dann nach 3 s den Gast. (f2): dieselbe Wand, vor dem Play an der Instanz `get_component_by_class(StaticMeshComponent).set_is_replicated(True)` (nur Instanz, Karte nicht speichern). Erwartung bei (f1): Der Gast behält das alte Modell, denn ESRPG setzt Modell und Korrektur nur unter Authority. Erwartung bei (f2): Der Gast hat das neue Modell und dieselbe Relativlage. **Stop-Punkt neu:** Zeigt auch (f2) das alte Modell → Stop, S7even den Ausweichweg zeigen (in `UpdateBuildingVariables` den Zweig „StaticMesh gültig → SetStaticMesh + SetRelativeTransform“ vor `SwitchHasAuthority` ziehen, mit N4).
- **(c) erweitert:** Eingänge von `CheckSnap`, `GetSnapTransform`, `CheckBuildStatus`, `StartBuildObject`, `FinishBuild`, `TryUpgrade` genau festhalten. Dazu `CheckBuildCollisions`/`CheckActorCollisions`/`GetSnappedObjects`: Welche Überlappung blockiert, zählt `IgnoredBuildingTypes` des setzenden oder des getroffenen Teils? Je Überschreibung von Fence, Roof, Window, WindowFrame, DoorFrame, Door: nutzt sie `SocketName`/`GetSocketTransforms` oder feste Namen, Casts (`Roof.CheckSupport` → `BP_Building_Wall`, `Window` → `BP_Building_WindowFrame`)?
- **(i):** Originalwert `DestructibleClass` von `Building_Modular_Wall` vorher aus `DT_BuildingObjects.csv` lesen und nach dem Lauf im Speicher zurückschreiben, nicht speichern.
- **(l):** Probe-Klasse `/Game/Ash/Systems/Building/BP_AshBuild_Probe`, nie speichern. Ausweg „vorhandene Namen plus Tags“ ist **verboten**, denn `CreateSocketTransforms` liest nur `SnapSettings`, und unter alten Namen docken Wände an Pfeiler-Punkten an. Geht `set_editor_property` nicht: holen, ändern, zurückschreiben. Geht auch das nicht: Stop, fragen.
- Die `.dsl`-Abzüge unter `.superpowers/` sind git-ignoriert: nicht vormerken, kein `-f`.
- **Schließen in Aufgabe 2:** `quit_editor()` verwirft alles Ungespeicherte ohne Frage. Vorher `get_dirty_content_packages()`/`get_dirty_map_packages()` auflisten. Erwartet: nur die DSL-Abzüge, `DT_BuildingObjects` (i), `BP_AshBuild_Probe` (l). Steht etwas anderes da, nicht schließen und fragen. Kopieren geht laut Essen-Umzug auch bei offenem Ash (neue Dateien, nichts überschrieben). Dann entfällt das Schließen.

**Aufgabe 2**
- `check_vendor_migration.py`: Z. 23 `root = f"/Game/Vendor/{pack}" + (f"/{SUB}" if SUB else "")`, `SUB` davor aus `sys.argv[2]`.

**Aufgabe 4**
- **N-Gast:** An der geerbten `StaticMesh`-Komponente jeder Klasse `replicates = True` setzen (gilt, wenn (f2) es bestätigt). `klassen` prüft das.
- `ANDOCK`, `KOLLISION`, `STUETZE` gelten für alle Stufen einer Form: alte Andockarten aus dem ESRPG-Raster, neue aus dem Holz-Fertighaus. Primitiv und Stein passen sich nur über `KORREKTUR` an. Je (Form, Stufe) die Abweichung an den Andock-Kanten festhalten. Über 5 cm (zum Beispiel Primitiv-Wand mit Strohrand): Stop, S7even fragen, ob skaliert wird oder der Überstand bleibt.
- `IgnoredBuildingTypes` je Klasse am Standardobjekt setzen (FORMEN-Feld `ignoriert`, Werte aus (c) und aus `CheckBuildStatus` in `setzen`). `klassen` prüft den Wert.
- Passt eine Eltern-Überschreibung nicht (Dachecke, Überstand, Dachende, Pfeiler, Kopfband, Randleiste, Treppengeländer): neue Elternklasse ohne diese Überschreibung (`ELTERN["Base"] = "Base/BP_Building_BaseObject"`, eigene Baukollision) und `halt=<alter Eltern-Schlüssel>`. Dann `--pruefen`, Wechsel im Bericht nennen.
- Strohbüschel: Box `PickBox` ohne Tag `BuildComponent` (blockt Visibility, ignoriert Pawn), damit der Hammer sie trifft.
- Fensterläden zusammenfügen nur nach Frage an S7even und mit genanntem Ablageort (Vorschlag `/Game/Ash/Systems/Building/Meshes/`). Danach `FORMEN`, `MESH` und die Zählungen anpassen.
- Aufgabe 4 Schritt 6 (Gast-Vorschau) nur, wenn (g) es zeigt. Vorher mit `find_nodes` prüfen, ob die Ash-Knoten schon da sind. Nach `connect_pins` mit `read_graph_dsl` gegenlesen, kompilieren, dann speichern. `BP_Building_BaseObject.uasset` und `docs/reference/esrpg-lehren.md` in den Commit.

**Aufgabe 6**
- **N6:** `PARTS`/`STONE` aus `build_items_plan.py` erst hier entfernen, im selben Commit wie die Umstellung von `gen_build_items.py`, `apply_build_items.py`, `check_build_items.py` (sonst ist die Prüfrunde dazwischen rot). `KG` dort um `Ash_Stick` 0.2 und `Component_IronIngot` 1.0 ergänzen.
- Vor `gen_build_items.py`: `ue_remote.py G:/Game/Tools/archiv-altes-ash/export_tables.py`, danach `git status --porcelain Tools/ash_tables/DT_*` muss leer sein. Sonst gehört der Unterschied einem anderen Chat: fragen.
- Stein-Rezepte in `ash_recipe_extra.csv` **mit** `List Workbench` (ohne Liste macht `build_recipe_info.py` daraus Fest). In `DT_CraftingLists` stehen sie trotzdem nicht, weil `apply_crafting_lists` nur Start-Rezepte einträgt.
- In `ONE` auf Raus: `Character_Door`, `Character_Window`, `Workbench_Reinforced_Door`, `Ash_Recipe_Build_RoofWall`, `Ash_Recipe_Build_TopRoof`, `Ash_Recipe_Build_Stone_RoofWall`, `Ash_Recipe_Build_Stone_TopRoof`. Test-Kiste: `Ash_Build_RoofWall`, `Building_Door`, `Building_Window` raus, die 131 Teile rein, Stationen und Möbel bleiben.
- Sperrliste: nur Zeilen an `disabled_items.csv` anhängen. **`build_disable_payloads.mjs` nicht starten** (überschreibt die Liste, baut MCP-Payloads). Geprüft wird mit `node Tools/archiv-altes-ash/check_disabled.mjs` nach `export_tables.py`.
- `apply_hausteile.py`: `Table` wie `apply_items.py:9-12` laden (nur bis `items_src = read_source`, nie die ganze `apply_slice.py`). Bauzeilen: `Handle` = eigene Zeile. Aufwertzeilen `Ash_Upgrade_*`: `ID` = eigene Zeile, Name/Beschreibung/Symbol vom Ziel-Gegenstand. Rückgabewert von `save_loaded_asset` prüfen.
- Fenster-Gruppen: `ONLYFN=EnsureFrames,GroupOf,RegroupRecipes MSYS_NO_PATHCONV=1 node Tools/add_windows.mjs hud` (nicht `craft2`, das überspringt GroupOf. `RegroupRecipes` muss mit, weil die Gruppenzahl beim Schreiben fest eingetragen wird). Danach die drei Funktionen mit `read_graph_dsl` gegenlesen und nur `WBP_AshHUD`/`ST_Ash_UI` speichern. `check_windows.py` ist eine Play-Prüfung: `bash Tools/run_check.sh Tools/check_windows.py ASH-WINDOWS`.
- `woerterbuch.csv` hat drei Spalten: `quelle,en,de` → `name(de),name(en),name(de)` über `csv.writer`.
- `BP_BuildingComponent.uasset` und `DT_LootLists.uasset` tragen fremde, nicht committete Änderungen: vor `setup_build_refund.py` und `apply_loot.py` S7even fragen, ob sie mitgespeichert und mitcommittet werden dürfen.

**Aufgabe 7**
- `check_build_refund.py`: `count()` zählt alle Schlüssel aus `kosten()`. `spawn()` lädt `klasse(form)` ohne ESRPG-Präfix.

**Aufgabe 8**
- `setzen` prüft auch das echte Einrasten: je Andockart `StartBuildObject(bauzeile)` am Host, an der Vorschau `CheckSnap`, `GetSnapTransform` (trifft den ANDOCK-Punkt ±0,6 cm, Gier ±0,5°) und `CheckBuildStatus`. Geht (h): mit dieser Lage `FinishBuild`, nach 1 s steht das Teil noch. Vor dem Play gesetzte Teile bekommen `ManualBuildTarget`/`ManualInputRotation`, damit Tür, Fenster und Läden anhängen.
- `aufwerten` zusätzlich: `wallv2` Prim → Holz (Modell `SM_Wood_Wall`, Andockpunkte wie `BP_AshBuild_Wall`).
- `koop`: Inventar mit `aufwertkosten()` füllen, zuerst den Server prüfen. Dritter Punkt neu: Der Host baut im Play eine Primitiv- und eine Stein-Wand (`FinishBuild`). Nach 3 s zeigt der Gast an beiden `modell()` und `korrektur()` (±0,6 cm).

**Aufgabe 9**
- Anleitung: nächste freie Nummer (heute §58, §57 ist der Essens-Bereich). Handtest Punkt 8: „Strohbüschel frei setzen, mit dem Hammer aufheben und zerstören“. Punkt 13: „mit einem neuen Spielstand, nicht mit `Schmide.sav` oder älteren“. Alte Stände laden die ESRPG-Klassen mit House-Forge-Modell. Das kommt als „Offen“ in den Bericht.

**S7even 28.10.:** „Zieh den Plan durch, Änderungen können wir später auch noch machen“. Gebaut wird ausnahmsweise vor dem Schwert-Handtest (Regel 0010). Die zwei Vorab-Fragen nach Vorschlag: Stroh-Rezept auch aus der Hand, Stein-Tür mit den ESRPG-Kosten (Eisen).

---

### Aufgabe 0: Vorbereitung ohne Editor

**Dateien:**
- Ändern: `Tools/ash_tables/ash_recipe_extra.csv` (nur anhängen), `Tools/archiv-altes-ash/build_recipe_info.py` (Wörterbuch `ONE`, nur ergänzen)

- [ ] **Schritt 1: Rezept-Info mit der Quelle abgleichen**

```bash
cd /g/Game && git fetch && python Tools/archiv-altes-ash/build_recipe_info.py --pruefen; echo "Exit $?"
```

Heute (27.10.) Exit 1. Die Unterschiede kommen aus Handänderungen anderer Chats (Commits ba70ecb74 Essen, d3fb60e2a Kleidung): `Ash_Recipe_CookedEgg`, `Ash_Recipe_Linen_Feet`, `_Gut`, `_Meister`, `Ash_Recipe_Leather_Feet`, Freischaltung `Usable_CookedFish_3/4` = Raus. Diese Zeilen in `ash_recipe_extra.csv` (Row, Group, List) bzw. `ONE` so eintragen, dass das Werkzeug **genau die heutigen Werte** erzeugt. Keine fremde Zeile im Wert ändern.

- [ ] **Schritt 2: Prüfen**

```bash
python Tools/archiv-altes-ash/build_recipe_info.py --pruefen; echo "Exit $?"   # erwartet: Exit 0
python Tools/archiv-altes-ash/check_recipe_info.py                              # erwartet: höchstens die 6 alten Fehler, keine neuen
```

- [ ] **Schritt 3: Commit**

```bash
git fetch && git reflog -3 && git add Tools/ash_tables/ash_recipe_extra.csv Tools/archiv-altes-ash/build_recipe_info.py
git commit -m "Rezept-Info: Handzeilen aus Essen und Kleidung in die Quelle übernommen (Werte unverändert), --pruefen wieder 0"
git tag vor-bauteile
```

---

### Aufgabe 1: Vorab-Prüfung (Maße, Raster, Graphen, fünf Proben)

**Dateien:**
- Neu: `Tools/archiv-altes-ash/lager_bauteile_masse.py` (bleibt, wiederholbar)
- Neu und am Ende gelöscht: `Tools/spike_hausteile.py` (Wegwerf)
- Neu: `docs/analysis/2026-10-28-bauteile-vorabpruefung.md` (Datum des Laufs)
- Neu: `.superpowers/sdd/2026-10-28-bauteile/graphs/*.dsl` (nur gelesen)

**Schnittstellen:**
- Liefert: die Antworten (a)–(n) in der Analyse-Datei, je mit Fundstelle, und `G:/AshLager/AshLager/Saved/bauteile_masse.json`. Aufgaben 3–8 lesen beides; „laut Vorab (x)“ heißt: der Wert steht dort.

- [x] **Schritt 1: Maße und Fertighäuser im Lager auslesen** (erledigt am 28.10. in der Planung, Lager zu, ohne Fenster)

`Tools/archiv-altes-ash/lager_bauteile_masse.py` setzt die 13 Fertighäuser (Blueprints) in die Welt des Commandlets, liest Lage, Drehung und Skalierung jedes Teils und die Maße aller 131 Modelle. Gespeichert wird nichts. Ausgabe `G:/AshLager/AshLager/Saved/bauteile_masse.json`. Erneut laufen lassen nur, wenn sich das Paket ändert:

```bash
MSYS2_ARG_CONV_EXCL="*" "/g/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "G:/AshLager/AshLager/AshLager.uproject" -run=pythonscript -script="G:/Game/Tools/archiv-altes-ash/lager_bauteile_masse.py" -unattended -nullrhi 2>&1 | grep -a "ASH-MASSE"
```

Ergebnis 28.10.: `ASH-MASSE 131 Modelle, 13 Häuser, 1866 Teile`. Befunde, (a) und (b):
- **Raster 300 cm wie ESRPG.** Im Holz-Fertighaus liegen alle Teile auf Punkten im Abstand 300 (x 133,9 / 433,9 / −166,1 …). Die Geschosshöhe ist 300 (z 134,2 → 434,2). Kein Skalieren nötig.
- **Drehpunkt an der Ecke** statt in der Mitte wie bei ESRPG. Fundament x/y −304…3, Oberkante bei z 0 und 305 cm tief nach unten (für Hänge). Decke x/y −300…4, Oberkante z 0, 39 cm dick. Wand liegt entlang −y (−312…12), z 0…301, Dicke ±18. Pfeiler z 0…303. Treppe läuft von z 0 nach −322 und 304 nach x. Korrektur je Form = **Verschiebung** auf den ESRPG-Drehpunkt, keine Skalierung.
- Die Stufen haben dieselbe Drehpunkt-Regel. Primitiv ist an den Rändern breiter (Fundament −331…31, 360 tief, Wand ±30…40 dick), Stein ähnlich wie Holz.
- In den Fertighäusern ist manches von Hand nachgestellt (Dächer mit roll/pitch, Pfeiler skaliert, Dachecke 0,6). Für die Andockpunkte zählen nur die Rasterteile ohne Skalierung.
- Eine erste Fassung des Skripts legte über `new_level` sofort die Datei `Lager/Content/Sichtung/_TmpMasse_NichtSpeichern.umap` an. Die liegt noch dort; löschen nur mit Ja von S7even.

- [ ] **Schritt 2: Raster ableiten (Analyse (a) und (b))**

Aus `bauteile_masse.json`, je Stufe aus dem passenden Fertighaus (`P_WoodHouse_01`, `P_StoneHouse_01`, `P_PrimitiveHouse_01`): Abstand zweier Fundamente, Lage und Drehung einer Wand zum Fundament, Höhe der Decke, Lage von Dach, Dachecke, Dachende, Überstand, Pfeiler und Treppe zum Fundament. Ergebnis: eine Tabelle „Andockpunkt am Ziel → Lage und Drehung des andockenden Teils“ je Andockart, gemessen im Raum des Zielteils. Weicht das House-Forge-Raster von 300 cm ab: S7even fragen, ob ESRPG `GridFoundationOffset` angepasst oder die Modelle skaliert werden.

- [ ] **Schritt 3: Graphen abziehen (Ash-Editor offen, nur lesen)**

```bash
export MSYS_NO_PATHCONV=1
D=.superpowers/sdd/2026-10-28-bauteile/graphs; mkdir -p $D
B=/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects
for bp in Base/BP_Building_BaseObject Modular/BP_Building_Wall Modular/BP_Building_Roof Modular/BP_Building_Stairs Modular/BP_Building_Fence Modular/BP_Building_Ceiling Modular/BP_Building_Ramp Modular/BP_Building_DoorFrame Modular/BP_Building_WindowFrame Placeable/BP_Building_Door Placeable/BP_Building_Window; do
  node Tools/archiv-altes-ash/dump_bp_dsl.mjs $D/$(basename $bp).dsl $B/$bp
done
node Tools/archiv-altes-ash/dump_bp_dsl.mjs $D/BP_BuildingComponent.dsl /Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent
node Tools/archiv-altes-ash/dump_bp_dsl.mjs $D/BP_GameInstance.dsl /Game/EasySurvivalRPG/Blueprints/Game/GameInstance/BP_GameInstance
```

Danach **nichts speichern**. Gelesene ESRPG-Pakete sind schmutzig und bleiben so.

- [ ] **Schritt 4: Antworten aus den Graphen in die Analyse (eigene Worte)**

- **(c) Einrasten:** `CheckSnap` und `GetSnapTransform` der Grundklasse und der Überschreibungen (Wall, Roof, Stairs, Fence). Wie wird der Andockpunkt gewählt (Nähe, Mausrad), wird seine Drehung übernommen, was macht `RotateAngle`? Mesh-Sockel-Namensmuster in `MakeSocketTransformsPrimitive` (Zählung ab 0 oder 1).
- **(d) Stützung:** `CheckSupport` von Ceiling, Roof, Ramp, Door, Window. Gilt ein Teil als gestützt, sobald es in einem Ash-Andockpunkt sitzt (`BuildingObjectInSocket`), egal welcher Name?
- **(e) Abriss:** `CompleteRemove` und `RemoveAttachedObjects`: Welche Nachbarn fallen mit (über `GetSnappedObjects`)?
- **(j) Fenster und Türen:** `WindowFrame.GetSocketTransform`, `Window.CheckSnap/GetSnapTransform`, `DoorFrame.GetSocketTransform/OpenDoor`, `Door.AttachTargetActorToSocket`. Sind `WindowSocket` und `DoorSocket` fest eingebaut, oder geht ein anderer Name (Fensterläden links und rechts an einer Fensterwand)?
- **(n) Laden:** Wie `BP_GameInstance` die Bauteile aus `SavedBuildingObjectsData` neu erzeugt (Klasse, Handle, danach `UpdateBuildingVariables`?).

- [ ] **Schritt 5: Proben im Play (ein Skript, fünf Teile, je Lauf ein Teil)**

`Tools/spike_hausteile.py` (Wegwerf), Muster `Tools/archiv-altes-ash/check_build_refund.py` (Spawn vor dem Play, Slate-Takt, Server-Welt per `get_game_mode`) und `Tools/archiv-altes-ash/check_figur_koop.py` (zwei Spieler, `PIE_ListenServer`, Rückstellung). Teil über `sys.argv[1]`. Es arbeitet mit den **heutigen** ESRPG-Holz- und Steinzeilen, braucht also noch keine House-Forge-Teile.

- **(f) `aufwerten_koop`** (2 Spieler): Vor dem Play eine Holzwand `Building_Modular_Wall` (Built=True, Tag `AshPruefSpike`) setzen. Im Play in der Server-Welt `BP_BuildingComponent.TryUpgrade(wand)` am Server-Controller rufen (Name laut (c), sonst `CompleteUpgrade` an der Wand). Nach 3 s in der Gast-Welt das `StaticMesh` derselben Wand lesen. Erwartet: `SM_Stone_Wall_001`.
- **(g) `vorschau_gast`** (2 Spieler): In der Gast-Welt an der Bau-Komponente des Gast-Controllers die Vorschau für `Building_Modular_Stone_Wall` starten (`StartBuildObject`, Eingänge laut (c)). Danach das Modell des Vorschau-Actors (`Built=False`) lesen. Erwartet: Stein-Modell. Kommt das Klassen-Modell, wird Aufgabe 4 Schritt 6 nötig.
- **(h) `bauen_python`** (1 Spieler): Kann Python in der Server-Welt ein Teil über `FinishBuild` oder `TryBuild` der Bau-Komponente bauen (Laufzeit-Actor, gespeichert mit SaveID ≥ 0)? Ergebnis: Funktionsname und Eingänge oder „geht nicht“.
- **(i) `zerstoeren_ohne_trummer`** (1 Spieler): eine Holzwand, deren Zeile im Speicher (nicht gespeichert) `DestructibleClass=None` bekommt, mit `TryDestruct` zerstören. Erwartet: Wand weg, keine Fehlerzeile im Log (Ash.log-Zeiten sind UTC).
- **(k) `kiste`:** Fächerzahl der Test-Kiste `Ash_Test_Kiste_Bauteile`. Passen 131 Gegenstände hinein?

Aufrufe einzeln, höchstens 3 Play-Läufe am Stück:

```bash
bash Tools/run_check.sh "Tools/spike_hausteile.py aufwerten_koop" ASH-SPIKEHAUS
```

- [ ] **Schritt 6: Python-Probe ohne Play: (l) Andock-Einstellungen setzbar?**

Im Editor an einer Probe-Kopie im Speicher (nicht speichern): Lassen sich `SocketName` (Name) und `SnapSettings` (Map Name → `STR_SnapSettings`) am Standardobjekt einer Kindklasse von `BP_Building_Wall` per `set_editor_property` setzen? Wenn nicht: Ausweg in der Analyse festhalten. Der Ausweg ist, die Andockpunkte unter den vorhandenen Namen zu führen und die neuen Arten über Komponenten-Tags zu lösen, Aufgabe 4 übernimmt dann diesen Weg.

- [ ] **Schritt 7: (m) Rezept-Info noch sauber?** `python Tools/archiv-altes-ash/build_recipe_info.py --pruefen` → Exit 0. Sonst Aufgabe 0 Schritt 1 wiederholen.

- [ ] **Schritt 8: Wegwerf-Skript löschen, Analyse und Abzüge committen**

```bash
rm Tools/spike_hausteile.py
git fetch && git reflog -3 && git add Tools/archiv-altes-ash/lager_bauteile_masse.py docs/analysis/2026-10-28-bauteile-vorabpruefung.md .superpowers/sdd/2026-10-28-bauteile/
git commit -m "Bauteile Aufgabe 1: Vorab-Prüfung (Maße, Raster der Fertighäuser, Graphen, Proben Aufwerten im Koop, Gast-Vorschau, Bauen per Python, Trümmer, Kiste)"
```

**Stop-Punkt:** Zeigt (f) oder (g) ein falsches Modell beim Gast, S7even den Befund und die Lösung aus Aufgabe 4 Schritt 6 zeigen, bevor es weitergeht.

---

### Aufgabe 2: Umzug Lager → Ash

**Dateien:**
- Neu: `Tools/archiv-altes-ash/lager_hausteile_kopie.sh`
- Ändern: `Tools/archiv-altes-ash/check_vendor_migration.py:8-9` (`UltraDynamicSky` in `KNOWN_TOP`), optional Unterordner-Argument
- Ändern: `docs/reference/lager-lizenzen.md` (Zeile HouseForge_01), `docs/reference/vendor-migrationen.md` (neue Zeile)

- [ ] **Schritt 1: Ash und Lager zu?** Ash nur nach Absprache schließen (ClaudeSlot, andere Chats per Nachricht). Ungespeichertes prüfen, dann `unreal.SystemLibrary.quit_editor()`.

- [ ] **Schritt 2: Kopierskript (überschreibt nie)**

`Tools/archiv-altes-ash/lager_hausteile_kopie.sh`:

```bash
#!/usr/bin/env bash
# Kapitel Bauen Aufgabe 2: House-Forge-Bauteile (Primitiv/Holz/Stein samt Materialien und Texturen) vom Lager nach Ash.
# Gleiche Pfade, /XC /XN /XO: nichts wird überschrieben (die 18 Viking-Dateien vom Essen-Umzug bleiben). Ash und Lager geschlossen.
set -e
L="G:/AshLager/AshLager/Content/Vendor/HouseForge_01"; A="G:/Game/Ash/Content/Vendor/HouseForge_01"
export MSYS_NO_PATHCONV=1
for d in Meshes/Primitive Meshes/Wood Meshes/Stone Materials/Primitive Materials/Wood Materials/Stone Textures/Primitive Textures/Wood Textures/Stone Textures/Misc; do
  robocopy "$L/$d" "$A/$d" /E /XC /XN /XO /NJH /NJS /NDL /NP || [ $? -lt 8 ]
done
robocopy "$L/Materials" "$A/Materials" MM_SolidBase.uasset /XC /XN /XO /NJH /NJS /NP || [ $? -lt 8 ]
find "$A" -path "*/Viking_Village_Props" -prune -o -name "*.uasset" -print | wc -l
```

```bash
bash Tools/archiv-altes-ash/lager_hausteile_kopie.sh   # erwartet: 188 (Leser Lager-Umzug: ganze Ordner ohne Metal = 188 Dateien)
```

- [ ] **Schritt 3: Materialien prüfen (Ash zu, ohne Fenster)**

```bash
MSYS2_ARG_CONV_EXCL="*" "/g/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "G:/Game/Ash/Ash.uproject" -run=pythonscript -script="G:/Game/Tools/archiv-altes-ash/scan_broken_mis.py HouseForge_01" -unattended -nullrhi 2>&1 | grep -a "ASH-MISCAN"
```

Erwartet: in den Bauteil-Materialien 0 leere Textur-Plätze.

- [ ] **Schritt 4: Ash öffnen, Abhängigkeiten prüfen**

In `Tools/archiv-altes-ash/check_vendor_migration.py` `"UltraDynamicSky"` zu `KNOWN_TOP` (Z. 8-9) hinzufügen. Unterordner-Argument ergänzen, damit nicht 131 Nanite-Modelle auf einmal geladen werden:

```python
SUB = sys.argv[2] if len(sys.argv) > 2 else ""   # Kapitel Bauen: nur /Game/Vendor/<Pack>/<SUB> laden (Speicher)
```

und den Pfad der Asset-Liste auf `f"/Game/Vendor/{PACK}/{SUB}"` setzen. Dann je Ordner:

```bash
for s in Meshes/Primitive Meshes/Wood Meshes/Stone; do "/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/check_vendor_migration.py HouseForge_01 $s" --project Ash --timeout 60; done
```

Erwartet je Lauf `ASH-MIGCHECK PASSED`. Zwischen den Läufen den Grafikspeicher prüfen.

- [ ] **Schritt 5: Optik ohne Substrate**

Ein Kontrollbild von Holzwand, Stein-Wand und Primitiv-Dach in Ash (wie `sichtung_bauteile_bilder.py`, Kamera in Ash auf eine kurz gesetzte Probe-Reihe im Raum Bauen von `L_AshTests`, Karte nicht speichern, Actors danach weg). Vergleich mit dem Lager-Bild `bt_083.png` usw. Sehen sie anders aus (Lager hat Substrate, Ash nicht): S7even fragen.

- [ ] **Schritt 6: Unterlagen und Commit**

`lager-lizenzen.md`: Zeile HouseForge_01 um „27./28.10. Primitiv/Holz/Stein nach Ash (188 Dateien, Kapitel Bauen)“ ergänzen. `vendor-migrationen.md`: neue Zeile mit Weg (robocopy ohne Überschreiben) und Prüfergebnis.

```bash
git fetch && git reflog -3 && git add Tools/archiv-altes-ash/lager_hausteile_kopie.sh Tools/archiv-altes-ash/check_vendor_migration.py docs/reference/lager-lizenzen.md docs/reference/vendor-migrationen.md
git commit -m "Bauteile Aufgabe 2: House Forge Primitiv/Holz/Stein nach Ash (188 Dateien, Vendor), Prüfung je Ordner PASSED"
```

---

### Aufgabe 3: Quelldatei `Tools/hausteile_plan.py` (ohne Editor) – **erledigt 28.10. in der Planung**

**Dateien:** Neu `Tools/hausteile_plan.py` (Selbstprüfung `python Tools/hausteile_plan.py --pruefen` → `ASH-HAUSPLAN PASSED`). `Tools/archiv-altes-ash/build_items_plan.py` bleibt in dieser Aufgabe unverändert (Nachtrag N6).

**Schnittstellen (Liefert, alle späteren Aufgaben nutzen genau diese Namen):**
- `STUFEN = ("Prim", "Holz", "Stein")`
- `FORMEN: dict[str, dict]` – Schlüssel = Formschlüssel aus dem Bildbogen (`"wall"`, `"roofcornerin"`, …), Werte `teil, de, en, gruppe, faktor, eltern, dock`
- `MESH: dict[str, dict[str, str]]` – Form → Stufe → Modellname
- `teile() -> list[tuple[str, str]]` – alle 131 Paare (Form, Stufe)
- `gegenstand(form, stufe) -> str`, `bauzeile(form, stufe) -> str`, `rezept(form, stufe) -> str`, `klasse(form) -> str`, `modell(form, stufe) -> str`
- `naechste(form, stufe) -> tuple[str, str] | None` – Ziel beim Aufwerten (Form, Stufe)
- `aufwertzeile(form, stufe) -> str | None` – DT_Blueprints-Zeile der Aufwertkosten
- `kosten(form, stufe) -> dict[str, int]`, `aufwertkosten(form, stufe) -> dict[str, int]`
- `gewicht(form, stufe) -> float`, `haltbarkeit(form, stufe) -> int`, `name(form, stufe, sprache="de") -> str`
- `liste(stufe) -> str` (`"Character"` oder `"Workbench"`), `gruppe_rezept(stufe) -> str` (`"g04"`/`"g06"`)
- `GESPERRT: list[str]` – Gegenstände für die Sperrliste
- `korrektur(form, stufe) -> tuple` – CorrectMeshTransform (scale, offset, rot), nie neutral; Werte aus Aufgabe 1 (b), bis dahin `((1,1,1),(0,0,0.01),(0,0,0))`
- `ANDOCK: dict[str, dict]` – je Form die Andockpunkte, die die Klasse anbietet: `{Dockname: [(x, y, z, gier), …]}`, Werte laut Vorab (b)

Gegenüber dem ersten Planentwurf geändert (Gegenlese 28.10.): Primitiv heißt „Stroh-“ / „Thatch“ wie im Entwurf. Decken stehen in der Gruppe „dach“, wie heute im Fenster. Kosten = **ganze Wand der Stufe × Faktor**, jede Zutat mindestens 1 (`WAND`), statt `wood_cost`/`stone_cost` mit Nullen. Neu ist `FORMEN[form]["halt"]` für die Haltbarkeit, falls eine Elternklasse wechseln muss. Die Selbstprüfung prüft zusätzlich: V2-Formen und ihre Grundform haben dieselben `ANDOCK`/`KOLLISION`/`STUETZE`. Leere Dicts `KOLLISION` und `STUETZE` füllt Aufgabe 4.

- [ ] **Commit** (zusammen mit dem Plan): `Tools/hausteile_plan.py`

---

### Aufgabe 4: Klassen `BP_AshBuild_<Teil>` (63) mit Andockpunkten

**Dateien:**
- Ändern: `Tools/hausteile_plan.py` (`ANDOCK`, `KORREKTUR`, Baukollision `KOLLISION`, Stützpunkte `STUETZE` aus Vorab (a)/(b))
- Neu: `Tools/setup_hausteile.py`
- Neu: `Tools/check_hausteile.py` (Teil `klassen`; weitere Teile in Aufgabe 6 und 8)

**Schnittstellen:**
- Verbraucht: `FORMEN`, `ELTERN`, `klasse()`, `modell()` aus Aufgabe 3, Antworten (a)–(l) aus Aufgabe 1
- Liefert: 63 Klassen unter `/Game/Ash/Systems/Building/`. Je Klasse: `StaticMesh`-Bauteil mit dem Holz-Modell (sonst dem der vorhandenen Stufe), `BuildCollision` (Tags `BuildComponent`, `BuildCollision`), Stützpunkte (Tag `SupportChecker`), Andockpunkte als Scene-Komponenten mit Tags `BuildComponent` und Dockname, `SnapSettings` mit allen angebotenen Docknamen, `SocketName` = `FORMEN[form]["dock"]`.

- [ ] **Schritt 1: Andockpunkte und Korrekturen eintragen**

Aus der Tabelle von Aufgabe 1 Schritt 2 `ANDOCK`, `KORREKTUR`, `KOLLISION` und `STUETZE` in `hausteile_plan.py` füllen. Regeln:
- Die alten Andockarten behalten die ESRPG-Lagen (Fundament ±300, Wand auf Fundament ±150/z 235, Wand auf Wand z 300, Decke z 150 …, Leser ESRPG-Bauen §3), sofern House Forge dasselbe Raster hat.
- Neue Andockarten: `AshPillarSocket` an den vier Ecken von Fundament und Decke. `AshBorderSocket` an den vier Fundamentkanten unten. `AshBraceSocket` oben an Pfeiler, in vier Richtungen. `AshRoofEndLSocket`/`AshRoofEndRSocket` an den Dachkanten. `AshRoofCornerSocket` an den Dachenden. `AshRoofOverhangSocket` an der Wandoberkante außen. `AshStairsRailingSocket` an beiden Treppenseiten. `AshShutterLSocket`/`AshShutterRSocket` an der Fensterwand. Lagen laut Fertighaus (b).

Selbstprüfung erweitern: jede Form mit `dock` hat mindestens eine Zielform, die diesen Dock in `ANDOCK` anbietet. `python Tools/hausteile_plan.py --pruefen` → PASSED.

- [ ] **Schritt 2: Prüfung `klassen` zuerst schreiben**

`Tools/check_hausteile.py` (Kopf mit Aufrufzeile, Muster `Tools/archiv-altes-ash/check_item_bps.py:15-52`), Teil `klassen` (ohne Play):
- jede Klasse `klasse(form)` existiert, Elternklasse = `ESRPG + ELTERN[eltern]`
- Standardwert `SocketName` = `dock` (bei `None`: unverändert)
- Komponenten über `SubobjectDataSubsystem`: `BuildCollision` (Lage und Ausdehnung ±0,6 laut `KOLLISION`), Stützpunkte laut `STUETZE`, Andockpunkte laut `ANDOCK` (Lage ±0,6, Gier ±0,5°, Tags)
- `SnapSettings` enthält jeden Dock aus `ANDOCK[form]` mit der richtigen Anzahl
- das Klassen-Modell ist ein House-Forge-Modell

Ausgabe: `ASH-HAUSTEILE PASSED|FAILED (klassen, n Fehler)`.

```bash
"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Tools/check_hausteile.py klassen" --project Ash --timeout 120
```

Erwartet jetzt: FAILED (63 Klassen fehlen).

- [ ] **Schritt 3: `Tools/setup_hausteile.py`**

Muster `Tools/archiv-altes-ash/setup_building_meshes.py:43-80` (Kindklasse über `BlueprintFactory`, geerbte Komponenten über `get_object_for_blueprint`, Abbruch, wenn der Outer nicht das Kind ist) und `Tools/archiv-altes-ash/baum_setup.py:215,457` (neue Komponente über `add_new_subobject` und `rename_subobject`). Tags über `set_editor_property("component_tags", [...])` (`Tools/archiv-altes-ash/setup_water.py:127`). Je Form:
1. Klasse anlegen, falls sie fehlt (`/Game/Ash/Systems/Building/`, Name `BP_AshBuild_<Teil>`).
2. Geerbte Komponenten im Kind anpassen: `StaticMesh` (Modell), `BuildCollision`, `SupportChecker*`, geerbte Andockpunkte (Lage, Drehung).
3. Fehlende Andockpunkte als `SceneComponent` anlegen (Name `<Dock><n>`), Tags setzen.
4. `SocketName` und `SnapSettings` am Standardobjekt setzen, Weg laut Vorab (l).
5. `compile_blueprint`, `save_loaded_asset`.

Vor dem Lauf: `is_in_play_in_editor()` → abbrechen. Ausgabe `ASH-HAUSKLASSEN <n> angelegt, <m> geändert`.

```bash
"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Tools/setup_hausteile.py" --project Ash --timeout 600
```

- [ ] **Schritt 4: Prüfung**: `check_hausteile.py klassen` → PASSED. Danach die ungespeicherten Pakete auflisten (`get_dirty_content_packages`). Erwartet: keine. Die von `dump_bp_dsl` schmutzig gelesenen ESRPG-Pakete aus Aufgabe 1 bleiben ungespeichert.

- [ ] **Schritt 5: Tür, Fenster, Fensterläden** laut Vorab (j): Türrahmen-Klassen (`BP_AshBuild_DoorFrame`, `_DoorFrameArc`): `DoorAxis` und `DoorSocket` an die House-Forge-Öffnung legen (Werte aus (b)). Fensterläden: geht ein eigener Dockname (j: ja), dann `AshShutterLSocket`/`R` an den Fensterwänden. Sonst: beide Läden zu einem Modell zusammenfügen (`merge_static_mesh_actors`, Pivot unten Mitte, Lehre ash-lager 23.10.) und als ein Teil am `WindowSocket` andocken. Das ändert `FORMEN`. Dann S7even fragen.

- [ ] **Schritt 6 (nur wenn Vorab (g) „Klassen-Modell beim Gast“): Gast-Vorschau richtig**

Die Vorschau entsteht nur örtlich. Das Modell aus der Tabelle setzt nur der Server. Lösung in ESRPG `BP_Building_BaseObject`, Ereignis `BeginPlay`, Zweig „nicht gebaut“: per `create_node` und `connect_pins` (kein Neuschreiben des Graphen) das Modell der Zeile `BuildingObjectHandle` setzen. Gleiche Bedingung wie `UpdateBuildingVariables` (Spalte `StaticMesh` gültig), dazu `CorrectMeshTransform`. Vorher Sicherung nach `Ash/Saved/VendorBackup/<Datum>/`, Zeile in `docs/reference/esrpg-lehren.md`, nach DSL speichern.

- [ ] **Schritt 7: Commit** (Klassen sind `.uasset` im Repo, `git ls-files` prüfen)

```bash
git fetch && git reflog -3 && git add Tools/hausteile_plan.py Tools/setup_hausteile.py Tools/check_hausteile.py Ash/Content/Ash/Systems/Building/
git commit -m "Bauteile Aufgabe 4: 63 Klassen BP_AshBuild_<Teil> mit Andockpunkten (alte und neue Andockarten), Prüfung klassen PASSED"
```

---

### Aufgabe 5: Symbole für 131 Gegenstände

**Dateien:**
- Keine neuen Werkzeuge: `Tools/archiv-altes-ash/render_icons.py` (rendert Modelle ohne Tabellenzeile als `Zeile=/Game/Pfad`)

- [ ] **Schritt 1: Aufrufliste erzeugen** (ohne Editor)

```bash
python -c "exec(open('Tools/hausteile_plan.py').read()); print(','.join(f'{gegenstand(f,s)}={modell(f,s)}' for f,s in teile()))" > /tmp/hausteile_icons.txt
```

- [ ] **Schritt 2: Rendern in Stücken zu 30** (`L_AshTests` offen, nicht speichern; Grafikspeicher prüfen)

```bash
"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/render_icons.py <30 Einträge aus der Liste>" --project Ash --timeout 900
```

Erwartet: `/Game/Ash/UI/Icons/T_AshIcon_<Gegenstand>` je Teil, PNG in `Ash/Saved/Icons/`.

- [ ] **Schritt 3: Sichtprüfung**: Kontaktbogen der 131 PNG (wie im Bildbogen-Werkzeug) ansehen. Leere oder schwarze Bilder neu rendern.

- [ ] **Schritt 4: Commit**

```bash
git fetch && git reflog -3 && git add Ash/Content/Ash/UI/Icons/T_AshIcon_Ash_Build_*
git commit -m "Bauteile Aufgabe 5: 131 Symbole der House-Forge-Bauteile"
```

---

### Aufgabe 6: Tabellen, Rezepte, Rückgabe, Sperrliste, Test-Kiste, Fenster-Gruppen, Englisch

**Dateien:**
- Ändern: `Tools/gen_build_items.py` (Schleifen über `hausteile_plan.teile()` statt `PARTS`/`STONE`), `Tools/ash_tables/apply_build_items.py` (dasselbe), `Tools/archiv-altes-ash/check_build_items.py` (dasselbe; Holz nur in `Workbench`), `Tools/archiv-altes-ash/check_build_refund.py` (Fälle aus `hausteile_plan`)
- Neu: `Tools/ash_tables/apply_hausteile.py` (neue `DT_BuildingObjects`-Zeilen, Aufwertkosten-Zeilen in `DT_Blueprints`)
- Ändern (nur anhängen): `Tools/ash_tables/ash_recipe_extra.csv`, `Tools/disabled_items.csv`, `Tools/ash_tables/ash_ui_strings.csv` (`grp_stairs`, `grp_small`), `Tools/sprache/woerterbuch.csv`
- Ändern: `Tools/add_windows.mjs` (`GROUPS` Z. 1401, `GroupOf` Z. 2699)
- Erzeugt: `ash_items_slice.csv`, `ash_recipes_slice.csv`, `ash_recipe_info.csv`, `ash_loot_slice.csv`, `build_refund.json`, `build_pickup.json`

**Schnittstellen:**
- Verbraucht: alles aus Aufgabe 3, Klassen aus Aufgabe 4, Symbole aus Aufgabe 5
- Liefert: je Teil Gegenstand, Bauzeile, Rezept, Aufwertkosten-Zeile; Rückgabe-Listen in `BP_BuildingComponent`

- [ ] **Schritt 1: Prüfung `tabelle` zuerst schreiben** (`check_hausteile.py`, ohne Play, Muster `Tools/archiv-altes-ash/check_build_items.py:16-77`). Je `(form, stufe)`:
- Gegenstand `gegenstand()` mit Tag `EasyRPG.Items.Building`, Handle Building → `bauzeile()`, `MaxStack` 20, `Weight` = `gewicht()` ±0,05, Symbol `T_AshIcon_<Gegenstand>`, Name = `name(form, stufe)`
- Bauzeile mit `Class` = `klasse()`, `StaticMesh` = `modell()`, `CorrectMeshTransform` = `korrektur()` (nicht neutral), `MaxDurability` = `haltbarkeit()`, `DestructibleClass` laut Vorab (i), `BuildingBlueprint` leer, `Handles` Pickup → Gegenstand, `UpgradeObject` = `bauzeile(*naechste())` bzw. leer, `UpgradeBlueprint` = `aufwertzeile()` mit `RequiredItems` = `aufwertkosten()`
- Rezept `rezept()` mit Ergebnis = Gegenstand, Kosten = `kosten()`, in Liste `liste(stufe)` (Primitiv nur `Character`, Holz und Stein nur `Workbench`; Stein nur über Beruf, also in keiner Liste)
- `GESPERRT` steht in `disabled_items.csv`

Erwartet jetzt: FAILED.

- [ ] **Schritt 2: Generator umstellen** (`gen_build_items.py`): Statt der Schleifen über `PARTS`/`STONE` (Z. 45-80) eine Schleife über `teile()`. Je Teil:
- Zeile in `ash_items_slice.csv` (template Building_Campfire, name_de = `name()`, icon = `/Game/Ash/UI/Icons/T_AshIcon_<Gegenstand>`, weight = `gewicht()`, building = `bauzeile()`)
- `ash_recipes_slice.csv` (station Workbench, result, amount 1, required = `kosten()`, Zeit 3 / Stein 5)
- `ash_recipe_extra.csv` (Row = `rezept()`, Group = `gruppe_rezept()`, List = `liste()`; Stein ohne Liste, BUILD-Regel g06)
- `build_refund.json` (Bauzeile → Rezept)
- `ash_loot_slice.csv`: Kiste `Ash_Debug_Bauteile` mit allen 131 Gegenständen je 5, oder laut Vorab (k) verteilt

Nur über das vorhandene `rewrite()` (fremde Zeilen bleiben Byte für Byte). Das Bauplan-Rezept bleibt `Raus`. `ash_recipe_info.csv` schreibt danach nur noch `build_recipe_info.py`.

```bash
python Tools/gen_build_items.py && python Tools/archiv-altes-ash/build_recipe_info.py && python Tools/archiv-altes-ash/build_recipe_info.py --pruefen && git diff --stat Tools/ash_tables/
```

Erwartet: nur Bauteil-Zeilen geändert oder neu, keine fremde Zeile.

- [ ] **Schritt 3: Sperrliste** `Tools/disabled_items.csv`: je `GESPERRT` eine Zeile `RowName,Kapitel Bauen 27.10.: ersetzt durch House-Forge-Teile`. Danach das vorhandene Sperrlisten-Werkzeug (`node Tools/archiv-altes-ash/build_disable_payloads.mjs`, Prüfung `node Tools/archiv-altes-ash/check_disabled.mjs`; Aufrufzeile aus dem Kopf der Skripte, wie im Essen-Umzug Aufgabe 4).

- [ ] **Schritt 4: `Tools/ash_tables/apply_hausteile.py`** (Editor offen, kein Play, keine ungespeicherten Tabellen):
- `Table`-Klasse per `exec` aus `apply_slice.py`
- Fehlende Bauzeilen als Kopie von `Building_Modular_Wall` anlegen und **alle** Spalten setzen: Name, Description, Icon, Class, StaticMesh, DestructibleClass, MaxDurability, CanBeDamaged True, UseMeshSockets False, CorrectMeshTransform (über `building_meshes_plan.transform_text`), BuildingBlueprint leer, UpgradeObject, UpgradeBlueprint, RepairBlueprint leer, RepairFactor wie Vorlage, RotateByNormal False, Handles Pickup. **Falle:** `apply_slice` kopiert sonst Upgrade-Spalten aus der Vorlage, darum alles ausdrücklich setzen.
- Die 26 alten Zeilen (13 Formen × Holz/Stein) bekommen dieselben Spalten neu. Klasse, Modell und Haltbarkeit kommen aus `hausteile_plan`.
- `DT_Blueprints`: Aufwertzeilen `Ash_Upgrade_*` als Kopie von `Modular_Stone_Wall` (ResultItems leer), `RequiredItems` = `aufwertkosten()`. Die 13 alten `Modular_Stone_*`-Zeilen bekommen die neuen Werte.
- Sicherung beider Tabellen nach `Tools/ash_tables/backup/<Tabelle>_Hausteile_<Zeit>.csv` vor dem Schreiben, auch `DT_Blueprints` (die heute fehlende Sicherung aus `apply_build_items.py` hier nachholen)
- Modus `--dry` zeigt nur die Änderungen. Ausgabe `ASH apply_hausteile <n> neu, <m> geändert`.

- [ ] **Schritt 5: Einspielen in dieser Reihenfolge** (jede Zeile ein Aufruf über `ue_remote.py … --project Ash`, Zeilenlisten in Stücken zu 40)

```text
ash_tables/apply_items.py <Gegenstände>            -> DT_Items
ash_tables/apply_hausteile.py --dry, dann ohne      -> DT_BuildingObjects, DT_Blueprints (Aufwerten)
ash_tables/apply_recipes.py <Rezepte>              -> DT_Blueprints (Herstellen)
ash_tables/apply_crafting_lists.py                 -> DT_CraftingLists (Start-Rezepte; Holz raus aus Character)
setup_crafting.py                                  -> AC_AshProfessions (Stein über Beruf Holz 2)
ash_tables/apply_loot.py Ash_Debug_Bauteile        -> Test-Kiste
ash_tables/apply_build_items.py --dry, dann ohne   -> Pickup-Handles (jetzt über hausteile_plan)
setup_build_refund.py                              -> AshRefundRows/AshRefundRecipes (danach 110 -> alle Einträge der JSON)
export_tables.py                                   -> Tools/ash_tables/DT_*.csv/.json frisch
```

- [ ] **Schritt 6: Prüfungen**

```bash
"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Tools/check_hausteile.py tabelle" --project Ash --timeout 300
bash Tools/run_check.sh Tools/archiv-altes-ash/check_build_items.py ASH-BUILDITEMSCHECK
python Tools/archiv-altes-ash/check_recipe_info.py
node Tools/archiv-altes-ash/check_disabled.mjs
```

Erwartet: alle PASSED, `check_recipe_info` ohne neue Fehler.

- [ ] **Schritt 7: Fenster-Gruppen**

`ash_ui_strings.csv` anhängen:

```text
grp_stairs,Treppen und Rampen,Stairs and Ramps
grp_small,Kleinteile,Small Parts
```

`Tools/add_windows.mjs`:
- Z. 1401 `GROUPS` hinten um `"grp_stairs", "grp_small"` ergänzen (Index 11, 12).
- `GroupOf` (Z. 2699) neue Reihenfolge der Prüfungen: Door/Window → 8; Railing/Fence/Pillar/Brace/Border/Thatch/Timber → 12; Decoration/Torch → 10; Stairs/Ramp → 11; Foundation → 5; Wall → 6; Ceiling/Roof → 7; Stationen → 9; sonst 10.
- `RecipeCategory` macht aus 11 und 12 automatisch Bauteile (Z. 2513).

```bash
"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py G:/Game/Tools/setup_ui_style.py --project Ash
ONLYFN=EnsureFrames,GroupOf MSYS_NO_PATHCONV=1 node Tools/add_windows.mjs craft2
"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py G:/Game/Tools/check_windows.py --project Ash --timeout 300
```

Nie ein voller Lauf von `add_windows.mjs`. Danach die ungespeicherten Pakete auflisten und speichern (Lehre Asset-Wechsel). In `check_hausteile.py tabelle` ergänzen: `WBP_AshHUD.GroupOf(rezept)` liefert die Gruppe von `FORMEN[form]["gruppe"]` (boden 5, treppen 11, waende 6 bzw. 8 bei Rahmen, dach 7, tueren 8, klein 12).

- [ ] **Schritt 8: Englisch**: je Teil `name(…, "de")`, `name(…, "en")` an `Tools/sprache/woerterbuch.csv` anhängen. Dann:

```bash
bash Tools/sprache/lokalisierung.sh sammeln && python Tools/sprache/po_fuellen.py && bash Tools/sprache/lokalisierung.sh uebersetzen
```

Erwartet: `Tools/sprache/offen.csv` ohne Bauteil-Namen. Editor-Neustart macht S7even.

- [ ] **Schritt 9: Commit** (Tabellen-Binärdateien nur, wenn keine fremden ungespeicherten Änderungen darin; sonst S7even fragen, Lehre Kleidung)

```bash
git fetch && git reflog -3 && git add Tools/gen_build_items.py Tools/ash_tables/apply_build_items.py Tools/ash_tables/apply_hausteile.py Tools/archiv-altes-ash/check_build_items.py Tools/archiv-altes-ash/check_build_refund.py Tools/check_hausteile.py Tools/ash_tables/*.csv Tools/ash_tables/*.json Tools/disabled_items.csv Tools/add_windows.mjs Tools/sprache/woerterbuch.csv Ash/Content/EasySurvivalRPG/Blueprints/DataTables/ Ash/Content/Ash/UI/
git commit -m "Bauteile Aufgabe 6: 131 Gegenstände, Bauzeilen, Rezepte (Primitiv aus der Hand, Holz/Stein Werkbank), Aufwerten Primitiv->Holz->Stein, Rückgabe, Sperrliste, Fenster-Gruppen Treppen/Kleinteile, Englisch; tabelle PASSED"
```

---

### Aufgabe 7: `check_build_refund.py` und die alten Prüfungen nachziehen

**Dateien:** Ändern `Tools/archiv-altes-ash/check_build_refund.py:19-21`, `Tools/archiv-altes-ash/check_building_meshes.py` (nur falls es modulare Zeilen prüft; heute nicht)

- [ ] **Schritt 1:** `CASES` aus `hausteile_plan` bauen: je Stufe Wand und Fundament mit `klasse()` statt der ESRPG-Klasse, Erwartung = `kosten()`.
- [ ] **Schritt 2:** `bash Tools/run_check.sh Tools/archiv-altes-ash/check_build_refund.py ASH-BUILDREFUNDCHECK` → PASSED.
- [ ] **Schritt 3: Commit** `git commit -m "Bauteile Aufgabe 7: Rückgabe-Prüfung auf House-Forge-Klassen und alle drei Stufen"`

---

### Aufgabe 8: Play-Prüfungen (setzen, aufwerten, rueckgabe, koop, laden)

**Dateien:** Ändern `Tools/check_hausteile.py` (fünf Play-Teile)

Gemeinsam: Muster `Tools/archiv-altes-ash/check_build_refund.py` (Spawn vor dem Play mit `BuildingObjectHandle`, `Built=True`, Tag `AshPruefHaus`; Slate-Takt in try/except; Spielzeit als Uhr wie `check_valley_save.py:239-247`). Raum Bauen auf `L_AshTests` (x 2000–6800, y 1300–3900, Rampe bei 5600/2600 meiden). Karte nie speichern, Actors am Ende entfernen.

- [ ] **Schritt 1: Teil `setzen`** (1 Spieler): Drei Musterhäuser nebeneinander, dazu ein gemischtes:
  - je Stufe 2×1 Fundamente, vier Wände (davon ein Türrahmen mit Tür, eine Fensterwand mit Fenster oder Läden), Decke, Dach mit Dachende, Dachecke und Überstand, Pfeiler, Randleiste, Treppe mit Geländer
  - gemischt: Primitiv-Wand auf Holz-Fundament, Stein-Decke auf Holz-Wand

  Lagen = Andockpunkte aus `ANDOCK`. Geprüft wird im Play:
  - Nach `BeginPlay` hat jedes Zielteil in `SocketTransforms` alle Docks aus `ANDOCK` (Anzahl).
  - Jedes Teil ist gestützt (`CheckSupport` → True).
  - Das Modell je Teil = `modell()`.
  - Abriss: `TryDestruct(Holz-Fundament)` am Server-Controller, danach sind alle angedockten Teile dieses Fundaments weg (Review Focus 5).
- [ ] **Schritt 2: Teil `aufwerten`** (1 Spieler): Primitiv-Wand → `TryUpgrade` (Name laut (c)) → Handle = Holz-Zeile, Modell Holz, Haltbarkeit voll = 2000. Zweimal → Stein. Inventar vorher mit `aufwertkosten()` füllen, danach leer.
- [ ] **Schritt 3: Teil `rueckgabe`** (1 Spieler): aufgewertete Stein-Wand aufheben (`TryPickupBuilding_Server`) → `Ash_Build_Stone_Wall` im Inventar. Zweite aufgewertete Wand zerstören → `kosten("wall","Stein")` im Inventar (Review Focus 4).
- [ ] **Schritt 4: Teil `koop`** (2 Spieler, `PIE_ListenServer`, Rückstellung wie `check_figur_koop.py:114,134-135`):
  - Server wertet eine Wand auf, der Gast sieht das Stein-Modell (Review Focus 1).
  - Gast startet die Vorschau einer Stein-Wand, die Vorschau zeigt das Stein-Modell (Review Focus 2).
  - Der Gast sieht alle Teile des Holz-Musterhauses mit den richtigen Modellen.
- [ ] **Schritt 5: Teil `laden`** (1 Spieler): Weg laut Vorab (h)/(n). Teile als Laufzeit-Actors bauen (über `FinishBuild` aus Python, wenn (h) ja). Dann eine Wand aufwerten, `SaveLevelData` / `GetLevelData` / `LoadLevelData` wie `check_valley_save.py:106-128`. Danach: alle Teile wieder da, aufgewertete Wand mit Stein-Handle und Stein-Modell, Haltbarkeit wie vorher. Geht (h) nicht: Teil `laden` prüft die Speicherdaten (`SavedBuildingObjectsData` hat Klasse und Handle je Teil). Das echte Laden geht dann in den Handtest.
- [ ] **Schritt 6: Läufe** (je höchstens 3 am Stück, Grafikspeicher dazwischen prüfen)

```bash
bash Tools/run_check.sh "Tools/check_hausteile.py setzen" ASH-HAUSTEILE
bash Tools/run_check.sh "Tools/check_hausteile.py aufwerten" ASH-HAUSTEILE
bash Tools/run_check.sh "Tools/check_hausteile.py rueckgabe" ASH-HAUSTEILE
# Pause, nvidia-smi
bash Tools/run_check.sh "Tools/check_hausteile.py koop" ASH-HAUSTEILE
bash Tools/run_check.sh "Tools/check_hausteile.py laden" ASH-HAUSTEILE
```

Erwartet: alle `ASH-HAUSTEILE PASSED`. Bei FAILED: Ursache suchen (superpowers:systematic-debugging), nicht die Erwartung anpassen.

- [ ] **Schritt 7: Commit** `git commit -m "Bauteile Aufgabe 8: Play-Prüfungen setzen/aufwerten/rueckgabe/koop/laden PASSED"`

---

### Aufgabe 9: Leistung, Anleitung, Handtest, Abschluss

- [ ] **Schritt 1: Leistung**: Ein volles Holzhaus und ein volles Steinhaus (Musterhäuser aus Aufgabe 8, 3×3 Fundamente, zwei Geschosse) im Raum Bauen. Im Play `stat unit` und `stat gpu` aus 10 m Abstand messen und mit derselben Stelle ohne Häuser vergleichen. Ergebnis in den Bericht. Ziel aus dem Slice: 60 Bilder pro Sekunde.
- [ ] **Schritt 2: Anleitung** `docs/anleitungen/editor-einstellungen.md`: neuer §57 „Bauteile House Forge“ (wo die Klassen liegen, wie ein neues Teil dazukommt: Zeile in `hausteile_plan.py`, `setup_hausteile.py`, Symbol, `gen_build_items.py`, Einspielreihenfolge, Prüfungen). §21 bekommt einen Verweis.
- [ ] **Schritt 3: Handtest** `docs/tests/2026-10-xx-bauteile-handtest.md` (Gliederung laut unterlagen-ablage: Nummer, Ort, So geht's, Erwartet; Urteile passt / falsch / später) und Seite mit Urteils-Knöpfen (Gedächtnis feedback-handtests-interaktiv; Artifact mit `db`, Sammlung `bewertung`). Punkte:
  1. Primitiv-Hütte aus der Hand bauen
  2. Holzhaus an der Werkbank, mit Obergeschoss und Treppe
  3. Steinhaus nach Beruf Holz 2
  4. Dach mit Ecken, Enden und Überstand
  5. Tür öffnen und schließen
  6. Fensterläden
  7. Pfeiler, Kopfbänder, Randleisten
  8. Strohbüschel frei setzen
  9. Aufwerten Primitiv → Holz → Stein
  10. Aufheben und Zerstören
  11. Gewicht im Inventar (Hütte tragen)
  12. Koop: Gast baut mit
  13. Speichern und Laden über das Hauptmenü
  14. Namen der V2-Teile
  15. Optik und Größe neben der Figur
- [ ] **Schritt 4: Bericht** `docs/analysis/2026-10-xx-bauteile-abschluss.md` (Gebaut mit Commits, Entscheidungen, Gelernt, Fehler, Offen). Danach STAND.md, ROADMAP.md (Kapitel 6: Bauteile gebaut, Handtest offen), README.md, Gedächtnis (Skill unterlagen-ablage).
- [ ] **Schritt 5: Commit** `git commit -m "Bauteile Aufgabe 9: Leistung gemessen, Anleitung §57, Handtest-Seite, Abschluss"`

---

## Abschluss

Fertig ist der Teil, wenn alle Prüfungen von Aufgabe 6–8 PASSED sind und S7even den Handtest gemacht hat. Danach folgt im selben Kapitel der Plan „Flagge, Speichern, Koop-Laden“ (Auffrischung des Plans vom 10.10.) als eigenes Kapitel laut Entwurf.

## Anhang A: `MESH`

Steht in `Tools/hausteile_plan.py` (63 Formen, erzeugt aus `G:/AshLager/AshLager/Saved/bauteile_formen.json`).
