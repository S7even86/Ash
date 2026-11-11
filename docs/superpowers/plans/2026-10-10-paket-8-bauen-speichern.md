# Paket 8 – Bauen mit Flagge, Speicher-Sperre, Koop-Laden, Werte je Spieler – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Gebaut wird nur im 25-m-Umkreis einer Flagge (Schlafrolle, Lagerfeuer und die Flagge selbst überall, im Dorf gar nichts); gespeichert wird nur am Bett, an der Schlafrolle oder im Dorf; der Host lädt im Koop; Temperatur, Müdigkeit, Nässe, Aufwachpunkt und Grab-Ort überleben Speichern und Laden je Spieler. Danach Spielschleifen-Test und Tag `slice-loop`.

**Architecture:** Die Bau-Regel ist eine reine Funktion `BFL_AshBuild.CanBuildHere`, die nur replizierte Listen am `BP_AshGameState` liest (Flaggen-Orte und -Besitzer; der Server baut sie alle 2 s und nach jedem Flaggen-Bau neu) – darum urteilen Vorschau beim Gast und Server gleich, auch wenn die Flagge weit weg ist. Eingehängt wird sie an zwei Stellen der schon von Ash geänderten ESRPG-Komponente `BP_BuildingComponent` (Server: `FinishBuild`; Vorschau: `UpdateBuildingPosition`). Speicher-Sperre `BFL_AshSave.CanSaveHere` sperrt den Knopf im vorhandenen Pausemenü. Werte je Spieler liegen in einem Ash-Speicher-Actor `BP_AshPlayerValues` (Muster Wettermanager: Kind von `BP_AshSaveActor`, feste negative SaveID, vom GameState erzeugt) unter dem ESRPG-Spielerschlüssel.

**Tech Stack:** Unreal 5.8, Editor-Python über `Tools/ue_remote.py` (Engine-Python), Unreal MCP Blueprint-DSL (`Tools/add_*.mjs`), Git Bash, Play-Prüfungen über `Tools/run_check.sh`.

**Spec:** `docs/archiv/vor-umps/analysis/2026-10-09-kern-schleife-entwuerfe.md` (Abschnitt „Paket 8“ und „Gilt für alle vier Pakete“), bindend ergänzt durch `docs/archiv/vor-umps/analysis/2026-10-10-fragerunde-kernschleife-antworten.md` (Abschnitt „8“); dazu `docs/superpowers/specs/2026-09-28-ash-slice-v2-design.md` §4.2 „Tod, Speichern“, §4.4 „Bauen“, §7 (Rückfall Koop-Laden) und der alte Schritt `docs/archiv/vor-umps/superpowers/plans/2026-09-28-ash-slice-v2-teil1.md` Task 8.

**Ausführung:** Ein Bauer (executing-plans), am Ende ein frischer Prüfer für den ganzen Zweig. Schätzung **22–26 Stunden in vier Sitzungen** (Sitzung 1: Task 1–3, Sitzung 2: Task 4–6, Sitzung 3: Task 7–8, Sitzung 4: Task 9 mit S7even). Start erst nach Paket 7e und auf Zuruf.

**Was S7even entschieden hat (10.10.):** Im Flaggen-Gebiet dürfen **alle Mitspieler der Sitzung** bauen. **25 m Umkreis, drei Flaggen je Spieler.** Schlafrolle und Lagerfeuer überall, **im Dorf gar nicht bauen**. Speichern nur am Bett, an der Schlafrolle oder im Dorf (Spec §4.2; Autospeichern bleibt laut Spec §4.2 wie eingestellt). Trennt Koop-Laden die Verbindung: im Slice **Hinweis „bitte neu beitreten“**, automatisch neu beitreten erst später (Paket 14). **Bauteile leicht: Wand 3 kg.** Bauteile sind seit 07.10. Gegenstände (Werkbank herstellen, aus dem Inventar setzen; `Tools/archiv-altes-ash/build_items_plan.py`). Flagge = ESRPG-Totem als `BP_AshFlag`.

**Annahmen (Bestätigung offen) – vor dem Start mit S7even durchgehen:**
1. **Testgelände mit Speichern starten** (S7even: „verstehe ich nicht“). Neu erklärt: ESRPG speichert nur, wenn das Spiel über das Hauptmenü gestartet wurde; „Neues Spiel“ führt heute ins Tal. Darum bekommt das Hauptmenü einen Knopf **„Testgelände“**, den es **nur im Editor** gibt. Er startet eine eigene Welt auf `L_AshTests` (wie „Welt eröffnen“, Mitspieler können über „Koop beitreten“ dazukommen); Speichern und Laden funktionieren dort wie im echten Spiel. Empfehlung aus dem Entwurf (a).
2. Gespeichert werden darf an **jedem** Bett und **jeder** Schlafrolle im Umkreis von 3 m (nicht nur an den eigenen) – im Koop schläft man gemeinsam.
3. Der Flaggen-Umkreis wird **waagerecht** gemessen (ein Hang oder ein Obergeschoss zählt nicht extra). Wird eine Flagge abgerissen, bleiben die Hausteile stehen.
4. Die Kompass-Marke zeigt **alle Flaggen der Sitzung** (alle dürfen dort bauen). Auf der Karte gibt es noch keine Flaggen-Marke (war nie gebaut; kommt mit Paket 14).
5. **Bekannte Orte der Karte** werden noch nicht gespeichert – Orte gibt es erst im neuen Tal (Schritt H).
6. Stapelgröße der Hausteile bleibt 20.
7. Neue Assets: `/Game/Ash/Systems/Building/BFL_AshBuild`, `/Game/Ash/Systems/Building/BP_AshNoBuildZone` (Ordner `Systems/Building/` laut Spec §3.1, entschieden 02.10.), `/Game/Ash/Core/BFL_AshSave` (Name und Ort stehen so im Interface-Vertrag, `Tools/add_menus.mjs` sucht genau diesen Pfad), `/Game/Ash/Core/BP_AshPlayerValues`.
8. Für die Dorf-Sperrzone auf dem Testgelände wird `L_AshTests` gespeichert (Raum „Später: Dorf“) – **nur nach S7evens Ja**; sonst setzt S7even die Zone von Hand (Anleitung in Task 4).

**Consumes aus Paket 7e (Tod, Grab, Aufwachpunkt) – Namen aus `docs/superpowers/plans/2026-10-10-paket-7e-tod-grab.md` (Produces
von Task 2 und 3), in Task 1 Punkt (n) gegen den gebauten Stand geprüft.** Sie liegen am **Spielerstand** `BP_AshPlayerState`
(überlebt den Tod der Figur), nicht an der Figur:
- `BP_AshPlayerState.AshWakeSpot` (Actor, nur Server): zuletzt benutztes Bett oder Schlafrolle; 7e weckt dort auf.
- `BP_AshPlayerState.AshGraveLocation` (Vector, repliziert) und `BP_AshPlayerState.bAshHasGrave` (bool, repliziert): Ort des neuesten
  Grabs, Kompass und Karte lesen ihn (7e-Netzweg statt Actor-Tags).
- Abgleich 10.10. (Claude): Entwurf dieses Plans nannte `BP_AshPlayerCharacter.RespawnAnchor/GraveLocation/HasGrave` – an 7e angepasst.
- `BP_AshGrave` (Kind von ESRPG `BP_LootContainer`): wird von ESRPG mit der Karte gespeichert und geladen.
Weichen die Namen ab, stehen die echten Namen in den Konstanten `RESPAWN_VAR`, `GRAVE_VAR`, `HASGRAVE_VAR` oben in `Tools/add_paket8.mjs` (Task 7) – sonst nichts ändern.

## Bestätigt (Annahmen-Seite https://claude.ai/artifact/KDWFV5hb3XQEuc5naqMkmw (S7even 10.10.))

- Testgelände mit Speichern: eigener Knopf „Testgelände“ im Hauptmenü, nur im Editor sichtbar.
- Speichern an jedem Bett und jeder Schlafrolle im Umkreis von 3 m, auch an fremden.
- Flagge abgerissen: Hausteile bleiben stehen, nur Neubau geht nicht mehr.
- Kompass zeigt alle Flaggen der Sitzung.

## Global Constraints

- Gebaut und getestet wird nur auf dem Testgelände `L_AshTests`; das Tal (`L_AshValley`) wird nicht angefasst. `L_AshTests` **nie ohne Rücksprache speichern** (S7even baut dort von Hand); `Tools/build_testgelaende.py` nicht laufen lassen.
- Keine neuen Animationen; nichts Neues an der ESRPG-Figur Jess.
- Höchstens **drei Play-Läufe mit zwei Spielern je Sitzung**; Prüfskripte mit einem Spieler, zwei Spieler nur in Task 1 (zwei Läufe), Task 8 und Task 9. Lumen während der Prüfungen aus (wie `check_menus.py`). Keine Play-Ketten bei ausgeschaltetem Bildschirm.
- Netz-Regeln (Interface-Gesamtreview, Befunde 1, 2, 4): Actor-Tags kommen beim Mitspieler nicht an; Actors weiter als etwa 150 m fehlen beim Mitspieler ganz; Anzeigen, die der Server auslöst, laufen als replizierter Wert (mit Serverzeit, falls zeitabhängig), den das Widget selbst liest – kein Funktionsaufruf auf einem fremden Rechner.
- Vorhandene Widgets unter `/Game/Ash/UI/Windows/` und `/Game/Ash/UI/Menus/` nur anbinden, nicht neu bauen. Texte nur über `Tools/ash_tables/ash_ui_strings.csv` → `ST_Ash_UI`.
- Keine sichtbaren ESRPG-Modelle; Gegner nur nahe Spielern (hier nicht berührt).
- **Editor:** vor jedem Skript `LevelEditorSubsystem.is_in_play_in_editor()` prüfen (S7even könnte noch spielen); kein Kompilieren während Play; nie `set_editor_property` auf Play-Actors (dort nur Funktionen aufrufen); nie `reload_packages` auf Blueprint-Pakete; von `read_graph_dsl` schmutzig gelesene ESRPG-Pakete ungespeichert lassen.
- **DSL-Regeln** (Kopf `Tools/archiv-altes-ash/add_paket6.mjs`): eine Verzweigung (`if`, Cast, `IsValid`) ist die letzte Anweisung ihres Blocks; Graphen mit Eltern-Aufruf nie per DSL neu schreiben (Ereignis-Graphen nur per `create_node` + `connect_pins` ergänzen); eigene Funktionen mit Rückgabe erst per `(bind x (CallFunction|…))` ausführen; Editor-Oberfläche Englisch.
- **ESRPG-Assets** nur mit Zeile in `docs/reference/esrpg-lehren.md`; Tabellen nur über CSV mit Sicherung (`Tools/ash_tables/backup/`), nie MCP-`DataTableTools`.
- Python-Pfade mit Vorwärts-Schrägstrichen; `unreal.Rotator` nur mit Schlüsselwörtern.
- Interface-Skripte: nur gezielt neu laufen lassen (`node Tools/add_windows2.mjs WBP_AshPlaceHint`, `ONLYFN=… node Tools/add_menus.mjs`, `node Tools/add_hud.mjs bfl`); nach jedem Lauf die zugehörige Prüfung (`check_windows2.py`, `check_menus.py`, `check_hud.py`).
- Git: Zweig `paket-8` vom aktuellen Stand, Tag `vor-paket-8` vor Task 1; vor jedem Commit `git fetch` (andere Chats committen mit); Ledger `.superpowers/sdd/2026-10-10-paket-8/progress.md`.

## Review Focus

1. **Frisch gesetzte Flagge:** Wer direkt nach dem Setzen der Flagge daneben baut, erwartet, dass es sofort geht (nicht erst nach dem 2-s-Takt) → `FinishBuild` ruft nach einem Flaggen-Bau sofort `RefreshFlags`; `check_paket8.py regel` baut die Wand 0,5 s nach der Flagge (Task 3).
2. **Gast baut im Flaggen-Gebiet des Hosts:** Vorschau beim Gast und Urteil des Servers müssen übereinstimmen, auch für eine Flagge, die der Gast-Rechner nicht als Actor kennt → `check_paket8.py koop` prüft dieselben Orte mit dem Controller des Gasts in beiden Welten (Task 8).
3. **Flaggen nach dem Laden:** Nach Speichern und Laden stehen die Flaggen wieder, das Bauen daneben geht, und die Grenze von drei Flaggen zählt die geladenen mit → `check_paket8.py werte` (Task 7).
4. **Abwesender Mitspieler:** Speichert der Host, während der Freund nicht verbunden ist, dürfen dessen Werte nicht verloren gehen → `check_paket8.py werte` mit einem Eintrag für den Schlüssel `Abwesend` (Task 7).
5. **Pausemenü offen gelassen:** Wer das Menü am Bett öffnet und es offen lässt, während die Figur weggetragen wird (Wasser, Rückstoß), darf trotzdem nicht fern vom Bett speichern → `MenuChosen(Save)` prüft `CanSaveHere` erneut; `check_paket8.py speichern` (Task 6).

---

### Task 1: Vorab-Prüfung (lesen + zwei kurze Proben)

**Files:**
- Create: `docs/analysis/2026-10-10-paket8-vorabpruefung.md`
- Create: `.superpowers/sdd/2026-10-10-paket-8/graphs/*.dsl` (Abzüge, nur gelesen)
- Create + Delete: `Tools/spike_paket8.py` (Wegwerf, am Ende des Tasks gelöscht)

**Interfaces:**
- Produces: die Antworten (a)–(o) unten, je mit Fundstelle. Tasks 3–9 lesen diese Datei; wo ein Task „laut Vorab (x)“ sagt, steht der Wert dort.

- [ ] **Step 1: Zweig, Tag, Ledger**

```bash
git fetch && git switch -c paket-8 && git tag vor-paket-8
mkdir -p .superpowers/sdd/2026-10-10-paket-8/graphs
echo "# SDD ledger — plan: docs/superpowers/plans/2026-10-10-paket-8-bauen-speichern.md" > .superpowers/sdd/2026-10-10-paket-8/progress.md
```

- [ ] **Step 2: Graphen abziehen (nur lesen)**

```bash
export MSYS_NO_PATHCONV=1
D=.superpowers/sdd/2026-10-10-paket-8/graphs
node Tools/archiv-altes-ash/dump_bp_dsl.mjs $D/BP_BuildingComponent.dsl /Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent
node Tools/archiv-altes-ash/dump_bp_dsl.mjs $D/BP_Building_BaseObject.dsl /Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Base/BP_Building_BaseObject
node Tools/archiv-altes-ash/dump_bp_dsl.mjs $D/BP_GameInstance.dsl /Game/EasySurvivalRPG/Blueprints/Game/GameInstance/BP_GameInstance
```

Für Totem, Bett, Sperrzone, Lade-Fenster, Spawnpunkt erst den Pfad suchen (`unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_class` bzw. Content-Browser-Suche nach `BP_Building_Totem`, `BP_Building_Bed`, `BP_BlockBuildingZone`, `UI_LoadGameMenu`, `BP_SpawnPoint`, `BPI_Ownership`), dann ebenso abziehen. Danach **nichts speichern** (gelesene ESRPG-Pakete sind schmutzig – so lassen).

- [ ] **Step 3: Antworten aus den Graphen in die Analyse-Datei schreiben (eigene Worte)**

- **(a) Bau-Vorschau:** Wird `UpdateBuildingPosition` während der Platzierung in jedem Takt gerufen (Kette `UpdateProcess`)? Ist der Abzug gleich dem vom 08.10. (`.superpowers/sdd/2026-10-08-eigene-gegenstands-bps/graphs/BP_BuildingComponent__UpdateBuildingPosition.dsl`) und `FinishBuild` gleich `…__FinishBuild.dsl`? Was macht `SetCanBeBuilt(bool)` (Material, Variable)? Läuft `UpdateBuildingPosition` nur beim besitzenden Spieler?
- **(b) Besitz der Flagge:** Funktionen von `BPI_Ownership`; wo `BP_Building_Totem` den Besitzer ablegt (Variable, Typ, Inhalt – Spielername/PlayerID?), wo er gesetzt wird (`CompleteBuild`?), ob ESRPG ihn speichert (`STR_SaveData_Level.Ownerships`). Was `CheckClaim(PlayerController)` am Bauobjekt prüft: sperrt ein fremdes Totem in seiner Nähe das Bauen für Mitspieler (Radius?) → Name der Funktion, die `BP_AshFlag` überschreiben muss, damit **alle** Spieler der Sitzung dort bauen, abreißen, reparieren dürfen; der DSL-Ausdruck, mit dem man aus einer Flagge den Besitzer-Schlüssel liest (`FLAG_OWNER_EXPR`).
- **(c) Startkarte:** Liest `StartNewGame_BPI` die Name-Variablen `SingleplayerStartLevel`/`MultiplayerStartLevel` zur Laufzeit (Typ Name laut `Tools/archiv-altes-ash/set_start_level.py`)? Wie öffnet `LoadGame_BPI`/`ContinueGame_BPI` die Karte (OpenLevel mit `listen`, ServerTravel?) und was macht es mit `IsMultiplayer`?
- **(d) Lade-Knopf:** Pfad von `UI_LoadGameMenu`, Graph und Knoten, der `LoadGame_BPI` ruft, und was am Eingang `IsMultiplayer` hängt. Gibt es `/Game/Ash/UI/Menus/WBP_AshSaveList` schon (Plan „ESRPG ablösen“ Stufe 1)? → **Weg A** (ESRPG-Knopf verdrahten) oder **Weg B** (eigene Speicherliste).
- **(e) Meldung „Issue in the LoadData_BPI … BP_SpawnPoint_C“:** In welchem Fall gibt `BP_SpawnPoint.LoadData_BPI` `false` zurück; geht dabei etwas verloren (Gegner doppelt, Spawner leer)?
- **(f) Spielerschlüssel:** Ein- und Ausgänge von `GetPlayerID_BPI` an `BP_Character_Player`; DSL-Ausdruck dafür (`PLAYER_ID_EXPR`).
- **(i) SaveID:** belegte feste SaveIDs (Wettermanager −900001; Klassen-Standardwerte aller Kinder von `BP_AshSaveActor`, Banditenlager in `L_AshTests`); `−900010` frei?
- **(j) DSL-Kennungen**, die im Projekt noch nicht vorkommen (mit `search_nodes`/Knoten-Katalog bestätigen und exakt notieren): „Is Packaged for Distribution“ bzw. ein Knoten „nur im Editor“, `Distance2D` (Vector), `IsPointInBoxWithTransform`, `GetAllActorsOfClass`, Box-Ausdehnung einer `BoxComponent` (`GetScaledBoxExtent`), `GetComponentTransform`, ESRPG `FormatFloatVariableToString`/`GetFormattedVariableFloatValue` (ist der Name-Eingang `Name` oder `String`?).
- **(k) Sperrzone:** Pfad und Elternklasse von `BP_BlockBuildingZone` (bzw. `_Box`), Name des Kasten-Bauteils, Tag `BlockBuildingZone`; sperrt sie wirklich jedes Bauobjekt (auch Schlafrolle/Lagerfeuer) über `CheckActorCollisions`?
- **(l) Betten:** Elternklassen von `BP_AshBed` und `BP_AshBedroll` (beide unter `BP_Building_Bed`?) und Pfad von `BP_Building_Bed`; haben `Ash_Test_P6_Bett`/`Ash_Test_P6_Schlafrolle` in `L_AshTests` `Built = true`?
- **(m) Pausemenü:** Erzeugt `BP_HUD_Game.OpenPauseMenu` das Widget bei jedem Öffnen neu (dann reicht die Prüfung in `EventOnInitialized`)?
- **(n) 7e-Namen:** Variablen an `BP_AshPlayerCharacter` nach Paket 7e (Aufwachpunkt, Grab-Ort, Grab-Kennzeichen) – gleich den Namen oben?
- **(o) Wertebereiche:** `AC_AshTemperature.BodyTemperature` (0–100, 50 = neutral laut `BFL_AshTemperature.CalcBodyTemperature`), `AC_AshFatigue.Fatigue`, `AC_AshWater.Wetness` (0–1 oder 0–100?) und wie schnell sie sich je Sekunde von selbst ändern (für die Toleranz der Prüfung).

- [ ] **Step 4: Probe-Skript (Wegwerf) – zwei Läufe mit zwei Spielern**

`Tools/spike_paket8.py` (Muster Slate-Tick wie `Tools/archiv-altes-ash/check_build_refund.py`, Spielerzahl wie `Tools/archiv-altes-ash/check_kiste_folge.py` Z. 15–16 auf 2 stellen und am Ende zurück), Modus über erste Zeile von `Ash/Saved/spike_paket8.txt`:

```python
# WEGWERF-PROBE Paket 8 (Plan 2026-10-10 Task 1). Speichert nichts im Projekt (nur einen Prüf-Spielstand AshPruefKoop).
# Modus „laden“ (L_AshTests, 2 Spieler): Host legt einen Mehrspieler-Spielstand an, speichert, lädt mit IsMultiplayer=true;
#   gemessen: Bleibt die Gast-Welt verbunden? Was steht im Log (NetworkError, Travel)? Wo landet der Gast?
# Modus „sitzung“ (L_AshMainMenu, 2 Spieler): Host ruft WBP_AshMainMenu.AshHostStart (Welt eröffnen), Gast öffnet die
#   Sitzungsliste (MenuChosen Coop); gemessen: Taucht die Sitzung beim Gast auf, kann er beitreten?
import unreal
TAG = "ASH-SPIKE-P8"
MODE = open("G:/Game/Ash/Saved/spike_paket8.txt", encoding="utf-8").read().split()[0]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")


def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def gi(i):
    return unreal.GameplayStatics.get_game_instance(worlds()[i])


def laden_start():
    g = gi(0)
    data = unreal.GameplayStatics.get_player_controller(worlds()[0], 0).get_controlled_pawn()
    print(TAG, "IsGameStarted vorher", g.get_editor_property("IsGameStarted"), "IsMultiplayer", g.get_editor_property("IsMultiplayer"))
    # Aufrufnamen der BPI-Funktionen wie in Tools/add_menus.mjs (CreateNewGameSaveSlot_BPI, SaveMultiplayerGame_BPI, LoadGame_BPI);
    # Ein-/Ausgänge vorher aus dem Abzug BP_GameInstance.dsl ablesen und hier eintragen.
```

Ablauf „laden“: nach 6 s `CreateNewGameSaveSlot_BPI("AshPruefKoop", True, <NewPlayerData leer>)`, nach 8 s `SaveMultiplayerGame_BPI`, nach 10 s `LoadGame_BPI("AshPruefKoop", True)`; danach 20 s lang jede Sekunde ins Log: Anzahl Play-Welten, Kartenname je Welt, Controller je Welt. Ablauf „sitzung“: Karte `L_AshMainMenu` laden (vorher ungespeicherte Karten prüfen wie `check_tod_zweimal.py`), Play, nach 6 s Host `menu.call_method("AshHostStart")`, nach 20 s Gast `MenuChosen("Coop")`, nach 30 s Zeilen der Sitzungsliste zählen; danach `L_AshTests` zurück. Run je Modus: `bash Tools/run_check.sh Tools/spike_paket8.py ASH-SPIKE-P8` (das Skript druckt am Ende `ASH-SPIKE-P8 PASSED` als Ende-Marke, ohne Urteil zu bedeuten).

- [ ] **Step 5: Ergebnis aufschreiben, aufräumen, Commit**

In der Analyse-Datei: **(g)** Koop-Laden mit `IsMultiplayer=true`: Gast bleibt verbunden ja/nein, Log-Zeilen, Ort des Gasts → **Entscheidung Task 8: „bleibt“ oder „Hinweis“**. **(h)** Sitzung im Editor-Play: sichtbar und beitretbar ja/nein → **Entscheidung Task 9: Spielschleifen-Test über Hauptmenü (beide Fenster) oder Rückfall** (Koop-Teil direkt auf `L_AshTests` ohne Speichern, Speichern/Laden-Teil mit einem Spieler über „Testgelände“). Prüf-Spielstand `AshPruefKoop` löschen (`DeleteGameInSlot`).

```bash
rm Tools/spike_paket8.py Ash/Saved/spike_paket8.txt
git add docs/analysis/2026-10-10-paket8-vorabpruefung.md .superpowers/sdd/2026-10-10-paket-8
git commit -m "Paket 8 Task 1: Vorab-Prüfung (Bau-Vorschau, Flaggen-Besitz, Startkarte, Koop-Laden, Sitzung im Editor)"
```

---

### Task 2: Bauteile leicht (Wand 3 kg)

**Files:**
- Modify: `Tools/archiv-altes-ash/build_items_plan.py` (neue Funktion `part_weight`, am Dateiende)
- Modify: `Tools/gen_build_items.py:51`, `Tools/gen_build_items.py:74`
- Modify: `Tools/archiv-altes-ash/check_build_items.py:37` (+ Gewicht der Steinteile)
- Modify: `Tools/ash_tables/ash_items_slice.csv` (über `gen_build_items.py`), `DT_Items` (über `apply_items.py`)

**Interfaces:**
- Produces: `part_weight(cost: str) -> float` in `build_items_plan.py` (Holzwand = 3,0 kg, alle Teile im selben Verhältnis zu ihren Rohstoffen).

- [ ] **Step 1: Prüfung zuerst ändern**

In `Tools/archiv-altes-ash/check_build_items.py` Zeile 37 `weight(wood_cost(c))` durch `part_weight(wood_cost(c))` ersetzen, und in der Stein-Schleife direkt nach der Zeile `errs.append(f"{i}: fehlt oder setzt nicht {r}"); continue`:

```python
    if abs(float(it[i]["Weight"]) - part_weight(stone_cost(PARTS[part][4]))) > 0.01:
        errs.append(f"{i}: Gewicht {it[i]['Weight']} statt {part_weight(stone_cost(PARTS[part][4]))}")
```

Und am Ende von `Tools/archiv-altes-ash/build_items_plan.py`:

```python
# Paket 8 (S7even 10.10.: „leicht, Wand 3 kg – man trägt eine Hütte auf einmal“): Gewicht eines Hausteils = Gewicht seiner
# Rohstoffe, so hochgerechnet, dass die Holzwand genau WALL_KG wiegt; alle anderen Teile (auch Stein) im selben Verhältnis.
WALL_KG = 3.0


def part_weight(cost):
    return round(weight(cost) * WALL_KG / weight(wood_cost(PARTS["Wall"][4])), 1)
```

- [ ] **Step 2: Prüfung laufen lassen – muss scheitern**

Run: `bash Tools/run_check.sh Tools/archiv-altes-ash/check_build_items.py ASH-BUILDITEMSCHECK`
Expected: `FAILED`, u. a. `Ash_Build_Wall: Stapel 20 / Gewicht 2.06` und `Ash_Build_Stone_Wall: Gewicht 3.05 statt 4.4`.

- [ ] **Step 3: Gewicht im Generator umstellen und einspielen**

In `Tools/gen_build_items.py` beide Stellen `weight=str(weight(cost))` → `weight=str(part_weight(cost))`. Dann:

```bash
"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/gen_build_items.py
"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Tools/ash_tables/apply_items.py" --project Ash --timeout 300
```

Erwartete Werte (Stichprobe): Holzwand 3,0 kg, Holzfundament 6,0 kg, Strohdach 4,1 kg, Steinwand 4,4 kg.

- [ ] **Step 4: Prüfung grün**

Run: `bash Tools/run_check.sh Tools/archiv-altes-ash/check_build_items.py ASH-BUILDITEMSCHECK` → `PASSED`.

- [ ] **Step 5: Doku + Commit**

`docs/reference/esrpg-lehren.md`: „| <Tag des Baus> | DT_Items | 30 Hausteile `Ash_Build_*`: Gewicht = Rohstoffgewicht × (3 kg / Gewicht der Holzwand), Holzwand 3 kg (S7even 10.10. „leicht“); Quelle `Tools/archiv-altes-ash/build_items_plan.py` `part_weight`, `gen_build_items.py`, `apply_items.py`; Sicherung `backup/DT_Items_*` | Paket 8 |“

```bash
git add Tools/archiv-altes-ash/build_items_plan.py Tools/gen_build_items.py Tools/archiv-altes-ash/check_build_items.py Tools/ash_tables/ash_items_slice.csv docs/reference/esrpg-lehren.md Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_Items.uasset Tools/ash_tables/backup/DT_Items_*.csv
git commit -m "Paket 8 Task 2: Hausteile leicht – Holzwand 3 kg, alle Teile im selben Verhältnis"
```

---

### Task 3: Flaggen-Regel (Server und Vorschau)

**Files:**
- Create: `Tools/setup_paket8.py` (Abschnitt `bau`)
- Create: `Tools/add_paket8.mjs` (Schritt `regel`)
- Create: `Tools/check_paket8.py` (Modus `regel`)
- Create (Asset): `/Game/Ash/Systems/Building/BFL_AshBuild`
- Modify (Assets): `/Game/Ash/Core/BP_AshGameState`, `/Game/Ash/Items/BP_AshFlag`, ESRPG `/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent`

**Interfaces:**
- Consumes: Vorab (a) Vorschau-Takt, (b) `FLAG_OWNER_EXPR` + Override-Name, (f) `PLAYER_ID_EXPR`, (j) DSL-Kennungen.
- Produces:
  - `BP_AshGameState`: repliziert `FlagSpots: Array<Vector>`, `FlagOwners: Array<String>` (gleicher Index); Einstellwerte (Kategorie Ash|Tuning) `FlagRadius: float = 2500`, `FlagsPerPlayer: int = 3`, `FreeBuildRows: Array<Name> = [Building_Campfire, Ash_Bedroll, Building_Totem]`, `SaveRadius: float = 300` (für Task 6); Funktionen `RefreshFlags()`, `CountFlagsOf(Key: String) -> int`, `HasFlagNear(Location: Vector) -> bool`, `StartPaket8()` (Server: Takt `RefreshFlags` 2 s; Task 7 hängt das Erzeugen von `BP_AshPlayerValues` an).
  - `BFL_AshBuild`: `PlayerKey(Pawn: Pawn) -> String` (ESRPG-Spielerschlüssel), `FlagOwnerKey(Flag: Actor) -> String`, `IsInNoBuildZone(Location: Vector) -> (Inside: bool, AllowSave: bool)` (in Task 3 noch: immer `false, false`; Task 4 füllt sie), `CanBuildHere(Row: Name, Location: Vector, PlayerController: Controller) -> (Allowed: bool, Reason: int)` mit Reason **0** erlaubt, **1** keine Flagge im Umkreis, **2** Flaggen-Grenze erreicht, **3** Sperrzone; `ReasonText(Reason: int) -> Text`; `NotifyFlagsChanged()`.
  - `BP_BuildingComponent`: Variable `AshBuildReason: int` (Vorschau beim besitzenden Spieler), Funktion `AshUpdateBuildStatus()`, geänderte `FinishBuild`, `UpdateBuildingPosition`.

- [ ] **Step 1: Prüfung schreiben (Modus `regel`)**

`Tools/check_paket8.py` – Gerüst (Kopf, `err`, `worlds`, Slate-Tick, Aufräumen) wie `Tools/archiv-altes-ash/check_build_refund.py`; Modus aus `sys.argv` oder `Ash/Saved/check_paket8_args.json` wie `check_menus.py`; 1 Spieler (Spielerzahl wie `check_kiste_folge.py` setzen und zurückstellen); Lumen aus/an wie `check_menus.py`.

```python
# Prüfung Paket 8 (Plan docs/superpowers/plans/2026-10-10-paket-8-bauen-speichern.md). Urteil: ASH-P8 PASSED / FAILED (<Modus>).
# Aufruf (Editor offen, kein Play, L_AshTests geladen, Git Bash im Repo):
#   bash Tools/run_check.sh "Tools/check_paket8.py regel" ASH-P8      Flaggen-Regel, 1 Spieler          (Task 3, 4)
#   bash Tools/run_check.sh "Tools/check_paket8.py speichern" ASH-P8  Speicher-Sperre, 1 Spieler        (Task 6)
#   bash Tools/run_check.sh "Tools/check_paket8.py werte" ASH-P8      Werte je Spieler + Flaggen, 1 Sp.  (Task 7)
#   bash Tools/run_check.sh "Tools/check_paket8.py koop" ASH-P8       Koop-Laden + Gast baut, 2 Spieler   (Task 8)
# Prüf-Objekte tragen den Tag AshPruefP8 und werden vor dem Play im Editor gesetzt (Python kann im Play nichts erzeugen)
# und danach entfernt. Die Karte wird nicht gespeichert.
import json, os, sys, unreal
TAG = "ASH-P8"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
SESSION = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Session").generated_class()
RESPAWN_VAR, GRAVE_VAR, HASGRAVE_VAR = "AshWakeSpot", "AshGraveLocation", "bAshHasGrave"   # am BP_AshPlayerState (7e), wie add_paket8.mjs
GRAVE_AT = unreal.Vector(3800.0, -2600.0, 0.0)      # Raum „Später: Tod / Grab“
st = {"t": 0.0, "i": 0}
# items(band)/item(band, ident) wie Tools/check_menus.py Z. 101–118 hierher kopieren
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
BC_C = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent").generated_class()
FLAG_C = unreal.load_asset("/Game/Ash/Items/BP_AshFlag").generated_class()
BUILD = unreal.get_default_object(unreal.load_asset("/Game/Ash/Systems/Building/BFL_AshBuild").generated_class())
DT_BO = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
BO = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Modular/"
FLAG_AT = unreal.Vector(3000.0, 2600.0, 0.0)          # Raum „Bauen“ (x 2000–6800, y 1300–3900)
IN_10M, OUT_30M = unreal.Vector(4000.0, 2600.0, 0.0), unreal.Vector(6000.0, 2600.0, 0.0)


def server():
    w = worlds()[0]
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    return w, pc, pc.get_components_by_class(BC_C)[0]


def can(world, row, loc, pc):
    # Bibliotheks-Funktionen: erstes Argument = Welt (Muster check_kiste_folge.py BFL_AshUI.ScreenRect)
    return BUILD.call_method("CanBuildHere", (world, unreal.Name(row), loc, pc))


def build(row, cls_path, loc):
    """Server-Weg wie ein echter Klick: BP_BuildingComponent.FinishBuild (Klasse, Zeile, Ort, Ziel)"""
    w, pc, bc = server()
    cls = unreal.load_asset(cls_path).generated_class()
    t = unreal.Transform(location=loc)
    return bc.call_method("FinishBuild", (cls, unreal.DataTableRowHandle(data_table=DT_BO, row_name=row), t, None))


def count_at(cls, loc, r=150.0):
    w = worlds()[0]
    return sum(1 for a in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if (a.get_actor_location() - loc).length() < r)
```

Schritte `regel` (Zeiten ab Play-Start):

```python
WALL = ("Building_Modular_Wall", BO + "BP_Building_Wall")
def r_flag():                 # 5 s: eigene Flagge über den echten Server-Weg
    build("Building_Totem", "/Game/Ash/Items/BP_AshFlag", FLAG_AT)
def r_wall_fast():            # 5,5 s: Review Focus 1 – Wand 10 m daneben sofort (kein 2-s-Takt abwarten)
    build(*WALL, IN_10M)
def r_check():                # 7 s
    w, pc, _bc = server()
    gs = unreal.GameplayStatics.get_game_state(w)
    spots = list(gs.get_editor_property("FlagSpots"))
    if len(spots) != 1: err(f"FlagSpots {len(spots)} statt 1")
    if count_at(unreal.load_asset(WALL[1]).generated_class(), IN_10M) != 1: err("Wand 10 m neben der Flagge nicht gebaut")
    for row, loc, want in [("Building_Modular_Wall", IN_10M, (True, 0)), ("Building_Modular_Wall", OUT_30M, (False, 1)),
                           ("Ash_Bedroll", OUT_30M, (True, 0)), ("Building_Campfire", OUT_30M, (True, 0)),
                           ("Building_Totem", OUT_30M, (True, 0))]:
        got = tuple(can(w, row, loc, pc))
        if got != want: err(f"CanBuildHere {row} @ {loc.x:.0f}: {got} statt {want}")
    build(*WALL, OUT_30M)
def r_check2():               # 8 s: Wand 30 m weg wurde NICHT gebaut; zwei weitere Flaggen ok, die vierte nicht
    if count_at(unreal.load_asset(WALL[1]).generated_class(), OUT_30M) != 0: err("Wand ohne Flagge wurde gebaut")
    for x in (3000.0, 4000.0):
        build("Building_Totem", "/Game/Ash/Items/BP_AshFlag", unreal.Vector(x, 3600.0, 0.0))
def r_check3():               # 9 s
    w, pc, _bc = server()
    got = tuple(can(w, "Building_Totem", unreal.Vector(5000.0, 3600.0, 0.0), pc))
    if got != (False, 2): err(f"vierte Flagge: {got} statt (False, 2)")
    if len(unreal.GameplayStatics.get_game_state(w).get_editor_property("FlagOwners")) != 3: err("FlagOwners nicht 3")
```

Aufräumen nach Ende von Play: alles mit Tag `AshPruefP8` im Editor entfernen (im Play gebaute Objekte verschwinden mit dem Play).

- [ ] **Step 2: Prüfung laufen lassen – muss scheitern**

Run: `bash Tools/run_check.sh "Tools/check_paket8.py regel" ASH-P8`
Expected: Abbruch beim Laden von `BFL_AshBuild` (`NoneType … generated_class`) → als FAILED werten; nach Step 3 (leere Assets) dann `FEHLER FlagSpots …` / `CanBuildHere …`.

- [ ] **Step 3: Assets anlegen (`setup_paket8.py`, Abschnitt `bau`)**

```python
# Paket 8 (Plan docs/superpowers/plans/2026-10-10-paket-8-bauen-speichern.md): legt die Ash-Assets an, setzt Klassen-Standardwerte
# und Texte. Wiederholbar: legt nur Fehlendes an, speichert nur Geändertes. Reihenfolge je Task: setup_paket8.py -> add_paket8.mjs
# (Variablen, Logik) -> setup_paket8.py (Standardwerte setzen, speichern).
# Aufruf (Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_paket8.py [bau] [zone] [save] [werte] [menue] [texte] [--rejoin]"
import csv, io, sys, unreal
TAG = "ASH-P8SETUP"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
STEPS = [a for a in sys.argv[1:] if not a.startswith("--")]
step = lambda s: not STEPS or s in STEPS
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
SAVE = set()


def make_bp(path, parent=None):
    """Blueprint (Kind von parent) bzw. Funktionsbibliothek (parent None) anlegen, falls er fehlt"""
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    folder, name = path.rsplit("/", 1)
    if parent is None:
        f = unreal.BlueprintFunctionLibraryFactory()   # BlueprintTools.create kann keine Bibliotheken (Dialog blockiert)
    else:
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset(parent).generated_class())
    a = tools.create_asset(name, folder, None, f)
    SAVE.add(path)
    print(f"{TAG} {name} angelegt")
    return a


def cdo_set(path, values):
    """Klassen-Standardwerte setzen (Variablen legt add_paket8.mjs an; fehlt eine, nur Hinweis)"""
    cdo = unreal.get_default_object(unreal.load_asset(path).generated_class())
    for k, v in values.items():
        try:
            if cdo.get_editor_property(k) != v:
                cdo.set_editor_property(k, v)
                SAVE.add(path)
                print(f"{TAG} {path.rsplit('/', 1)[1]}.{k} = {v}")
        except Exception:
            print(f"{TAG} HINWEIS {path.rsplit('/', 1)[1]}.{k} fehlt – erst add_paket8.mjs laufen lassen")


if step("bau"):
    make_bp("/Game/Ash/Systems/Building/BFL_AshBuild")
    cdo_set("/Game/Ash/Core/BP_AshGameState", {
        "FlagRadius": 2500.0, "FlagsPerPlayer": 3, "SaveRadius": 300.0,
        "FreeBuildRows": [unreal.Name(n) for n in ("Building_Campfire", "Ash_Bedroll", "Building_Totem")]})

# (weitere Abschnitte: Task 4 zone, Task 5 menue, Task 6 save, Task 7 werte, Texte)

for p in sorted(SAVE):
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(p))
    print(f"{TAG} gespeichert {p}: {eal.save_asset(p, only_if_is_dirty=False)}")
```

Run: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Tools/setup_paket8.py bau" --project Ash --timeout 300`

- [ ] **Step 4: Logik schreiben (`add_paket8.mjs`, Schritt `regel`)**

Kopf: MCP-Verbindung, `call`, `graphNames`, `writeFn`, `ensureFn`, `ensureVars`, `compile` **wörtlich aus `Tools/archiv-altes-ash/add_paket6.mjs` Z. 13–110** übernehmen (Präfix der Meldungen `ASH-P8`), dann:

```js
// Paket 8 (Plan docs/superpowers/plans/2026-10-10-paket-8-bauen-speichern.md): Flaggen-Regel, Sperrzone, Speicher-Sperre,
// Werte je Spieler, Koop-Laden – Blueprint-Logik per Unreal-MCP-DSL. Editor offen, kein Play, Oberfläche Englisch.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_paket8.mjs [regel] [zone] [kompass] [speichern] [werte] [koop]  (ohne Angabe alle)
// Danach setup_paket8.py (Standardwerte, Speichern). ESRPG-Änderungen (BP_BuildingComponent) stehen in docs/reference/esrpg-lehren.md.
const STEPS = process.argv.slice(2);
const step = s => !STEPS.length || STEPS.includes(s);
const GS = "/Game/Ash/Core/BP_AshGameState.BP_AshGameState";
const BUILD = "/Game/Ash/Systems/Building/BFL_AshBuild.BFL_AshBuild";
const BC = "/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent.BP_BuildingComponent";
const FLAG = "/Game/Ash/Items/BP_AshFlag.BP_AshFlag";
const FLAG_C = "/Game/Ash/Items/BP_AshFlag.BP_AshFlag_C";
const VEC = { refPath: "/Script/CoreUObject.Vector" };
// aus der Vorab-Prüfung (docs/analysis/2026-10-10-paket8-vorabpruefung.md) – genau dort abschreiben:
const PLAYER_ID_EXPR = p => `(Interfaces|BPIPlayerCharacter|GetPlayerIDBPI(Message) :self ${p})`;   // (f), Ausgang PlayerID
const FLAG_OWNER_EXPR = f => `(Class|BPBuildingTotem|GetOwnerPlayerID :self ${f})`;               // (b)
const FLAG_ALLOW_ALL_FN = "CheckAuthorization_BPI";                                                 // (b) Override in BP_AshFlag
```

Variablen und Funktionen am GameState:

```js
if (step("regel")) {
  await ensureVars(GS, [
    ["FlagSpots", VEC, { container: "ARRAY", rep: "Replicated" }], ["FlagOwners", "string", { container: "ARRAY", rep: "Replicated" }],
    ["TmpSpots", VEC, { container: "ARRAY" }], ["TmpOwners", "string", { container: "ARRAY" }], ["TmpCount", "int"], ["TmpNear", "bool"],
    ["FlagRadius", "float", { category: "Ash|Tuning" }], ["FlagsPerPlayer", "int", { category: "Ash|Tuning" }],
    ["FreeBuildRows", "name", { container: "ARRAY", category: "Ash|Tuning" }], ["SaveRadius", "float", { category: "Ash|Tuning" }]]);
  await ensureFn(BUILD, "FlagOwnerKey", [["Flag", { class: "/Script/Engine.Actor" }], ["Key", "string", "out"]]);
  await writeFn(BUILD, "FlagOwnerKey", [], `(fn FlagOwnerKey (Flag)
  ; Besitzer einer Flagge als ESRPG-Spielerschlüssel (Besitz setzt und speichert ESRPG wie beim Totem)
  (bind f (Utilities|Casting|CastToBP_AshFlag :Object Flag)
    (:then
      (return ${FLAG_OWNER_EXPR("f")}))
    (:CastFailed
      (return ""))))`);
  await ensureFn(BUILD, "PlayerKey", [["Pawn", { class: "/Script/Engine.Pawn" }], ["Key", "string", "out"]]);
  await writeFn(BUILD, "PlayerKey", [], `(fn PlayerKey (Pawn)
  ; Schlüssel eines Spielers wie ESRPG ihn für Spielstand (HostPlayerData/ClientPlayersData) und Besitz benutzt
  (Utilities|IsValid Pawn
    (:"Is Valid"
      (return ${PLAYER_ID_EXPR("Pawn")}))
    (:"Is Not Valid"
      (return ""))))`);
  await writeFn(GS, "RefreshFlags", [], `(fn RefreshFlags ()
  ; Server, alle 2 s und nach jedem Flaggen-Bau: Orte und Besitzer aller gebauten Flaggen. Repliziert, damit Bau-Regel und
  ; Kompass beim Mitspieler auch für ferne Flaggen stimmen (Actors und Tags kommen dort nicht an). Gleicher Inhalt wird nicht
  ; erneut gesendet.
  (if (Networking|HasAuthority)
    (Utilities|Array|Clear (Variables|Default|GetTmpSpots))
    (Utilities|Array|Clear (Variables|Default|GetTmpOwners))
    (for f (Actor|GetAllActorsofClass :ActorClass "${FLAG_C}")
      (if (Class|BPBuildingBaseObject|GetBuilt :self f)
        (Utilities|Array|Add (Variables|Default|GetTmpSpots) (Transformation|GetActorLocation :self f))
        (bind key (Class|BFLAshBuild|FlagOwnerKey :Flag f))
        (Utilities|Array|Add (Variables|Default|GetTmpOwners) key)))
    (Variables|Default|SetFlagSpots (Variables|Default|GetTmpSpots))
    (Variables|Default|SetFlagOwners (Variables|Default|GetTmpOwners))))`);
  await writeFn(GS, "CountFlagsOf", [["Key", "string"], ["Count", "int", "out"]], `(fn CountFlagsOf (Key)
  (Variables|Default|SetTmpCount 0)
  (for o (Variables|Default|GetFlagOwners)
    (if (Utilities|String|EqualExactly(String) o Key)
      (Variables|Default|SetTmpCount (+ (Variables|Default|GetTmpCount) 1))))
  (return (Variables|Default|GetTmpCount)))`);
  await ensureFn(GS, "HasFlagNear", [["Location", VEC], ["Near", "bool", "out"]]);
  await writeFn(GS, "HasFlagNear", [], `(fn HasFlagNear (Location)
  ; waagerechter Abstand (Annahme 3: Hang und Stockwerk zählen nicht)
  (Variables|Default|SetTmpNear false)
  (for s (Variables|Default|GetFlagSpots)
    (if (<= (Math|Vector|Distance2D s Location) (Variables|Ash|Tuning|GetFlagRadius))
      (Variables|Default|SetTmpNear true)))
  (return (Variables|Default|GetTmpNear)))`);
  await writeFn(GS, "StartPaket8", [], `(fn StartPaket8 ()
  ; Server: Takt der Flaggen-Listen (Task 7 ergänzt hier das Erzeugen von BP_AshPlayerValues)
  (if (Networking|HasAuthority)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "RefreshFlags" :Time 2.0 :bLooping true)))`);
  await compile(GS);
```

`StartPaket8` an BeginPlay hängen – Ereignis-Graph nie per DSL schreiben; Muster `add_paket6.mjs` Abschnitt 3 (BeginPlay → `SpawnWeatherManager`), hier an dessen `then`:

```js
  {
    // pin/info/idx stehen als gemeinsame Helfer oben im Skript (Task 8 braucht sie auch):
    //   const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
    //   const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
    //   const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt`); return i; };
    const graph = { refPath: `${GS}:EventGraph` };
    if (!(await call("find_nodes", { graph, title: "StartPaket8" })).length) {
      const [wm] = await call("find_nodes", { graph, title: "SpawnWeatherManager" });
      const fn = await call("create_node", { graph, type_id: "CallFunction|StartPaket8", pos: { x: 800, y: 0 } });
      const wi = await info(wm), fi = await info(fn);
      await call("connect_pins", { output_pin: pin(wm, "out", idx(wi.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
      console.log("ASH-P8 BP_AshGameState: BeginPlay -> SpawnWeatherManager -> StartPaket8 verdrahtet");
    }
  }
```

Bibliothek:

```js
  await ensureFn(BUILD, "IsInNoBuildZone", [["Location", VEC], ["Inside", "bool", "out"], ["AllowSave", "bool", "out"]]);
  await writeFn(BUILD, "IsInNoBuildZone", [], `(fn IsInNoBuildZone (Location)
  ; Task 4 füllt das mit BP_AshNoBuildZone
  (return false false))`);
  await writeFn(BUILD, "NotifyFlagsChanged", [], `(fn NotifyFlagsChanged ()
  (bind gs (Utilities|Casting|CastToBP_AshGameState :Object (Game|GetGameState))
    (:then
      (Class|BPAshGameState|RefreshFlags :self gs))
    (:CastFailed)))`);
  await writeFn(BUILD, "ReasonText", [["Reason", "int"], ["Text", "text", "out"]], `(fn ReasonText (Reason)
  ; 1 keine Flagge, 2 Flaggen-Grenze (Zahl aus BP_AshGameState.FlagsPerPlayer), 3 Sperrzone
  (return (select (== Reason 3) ${ST("p8_village")}
    (select (== Reason 2) (Utilities|Text|ToText(String) ${FMT("p8_flag_limit", "(Utilities|String|ToString(Integer) 3)")})
      ${ST("w2_place_flag")}))))`);
  await ensureFn(BUILD, "CanBuildHere", [["Row", "name"], ["Location", VEC], ["PlayerController", { class: "/Script/Engine.Controller" }], ["Allowed", "bool", "out"], ["Reason", "int", "out"]]);
  await writeFn(BUILD, "CanBuildHere", [], `(fn CanBuildHere (Row Location PlayerController)
  ; Paket 8 Bau-Regel (S7even 10.10.): Sperrzone (Dorf) sperrt alles (3). Flagge: höchstens FlagsPerPlayer je Spieler (2).
  ; FreeBuildRows (Lagerfeuer, Schlafrolle, Flagge) überall. Sonst nur im Umkreis FlagRadius irgendeiner Flagge der Sitzung (1).
  ; Liest nur replizierte Listen des GameState -> Vorschau beim Gast und Urteil des Servers stimmen überein.
  ; Karten ohne BP_AshGameState: ESRPG allein (erlaubt).
  (bind (inside allowSave) (CallFunction|IsInNoBuildZone :Location Location))
  (if inside
    (return false 3))
  (bind gs (Utilities|Casting|CastToBP_AshGameState :Object (Game|GetGameState))
    (:then
      (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) Row) "Building_Totem")
        (bind key (CallFunction|PlayerKey :Pawn (Pawn|GetControlledPawn :self PlayerController)))
        (bind have (Class|BPAshGameState|CountFlagsOf :self gs :Key key))
        (bind under (< have (Class|BPAshGameState|GetFlagsPerPlayer :self gs)))
        (return under (select under 0 2))
        (elif (Utilities|Array|ContainsItem (Class|BPAshGameState|GetFreeBuildRows :self gs) Row)
          (return true 0))
        (else
          (bind near (Class|BPAshGameState|HasFlagNear :self gs :Location Location))
          (return near (select near 0 1)))))
    (:CastFailed
      (return true 0))))`);
  await compile(BUILD);
```

`ST`/`FMT` wie in `Tools/add_windows2.mjs` Z. 38–49 definieren (String-Tabelle `/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI`). Die Zahl 3 in `ReasonText` ist absichtlich fest (Texte hängen nicht am GameState, damit die Bibliothek auch auf Karten ohne Ash-GameState läuft); ändert S7even `FlagsPerPlayer`, die Zahl hier mitziehen.

ESRPG-Komponente (wie `Tools/archiv-altes-ash/add_build_refund.mjs`: ESRPG-Funktion aus dem Abzug neu schreiben, nur Ash-Zeilen ergänzt). Vorher Sicherung: `cp Ash/Content/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent.uasset Tools/ash_tables/backup/BP_BuildingComponent_Paket8_$(date +%Y%m%d_%H%M%S).uasset`.

```js
  const have = await call("list_variables", { blueprint: { refPath: BC } });
  if (!have.includes("AshBuildReason")) await call("add_variable", { blueprint: { refPath: BC }, name: "AshBuildReason", type_name: "int", container_type: null });
  await writeFn(BC, "AshUpdateBuildStatus", [], `(fn AshUpdateBuildStatus ()
  ; Ash Paket 8: erst ESRPG-Prüfung, dann Flaggen-Regel; Grund für den Setz-Hinweis (WBP_AshPlaceHint) in AshBuildReason
  (BuildingComponent|Process|UpdateBuildStatus)
  (bind obj (Variables|State|GetBuildingObject))
  (bind (dt row) (Utilities|Struct|BreakDataTableRowHandle (Class|BPBuildingBaseObject|GetBuildingObjectHandle :self obj)))
  (bind (ok reason) (Class|BFLAshBuild|CanBuildHere :Row row :Location (Transformation|GetActorLocation :self obj) :PlayerController (Variables|State|GetPlayerController)))
  (Variables|Default|SetAshBuildReason reason)
  (if (not ok)
    (BuildingComponent|Process|SetCanBeBuilt false)))`);
```

`UpdateBuildingPosition`: Abzug aus Task 1 (Inhalt wie `…__UpdateBuildingPosition.dsl` vom 08.10.) neu schreiben, dabei **jede** der drei Zeilen `(BuildingComponent|Process|UpdateBuildStatus)` durch `(CallFunction|AshUpdateBuildStatus)` ersetzen, sonst nichts. `FinishBuild`: Abzug neu schreiben mit diesen Änderungen (alles andere wörtlich):

```lisp
  (bind _canbebuilt (BuildingObject|Base|CheckBuildStatus _returnvalue (Variables|Default|GetLocalTargetActor)))
  (Actor|DestroyActor _returnvalue)
  ; Ash Paket 8: Flaggen-Regel auf dem Server (Urteil zählt hier, die Vorschau ist nur Hinweis)
  (bind (_ashdt _ashrow) (Utilities|Struct|BreakDataTableRowHandle (Variables|Default|GetLocalBuildingObjectHandle)))
  (bind (_ashloc _ashrot _ashscale) (Math|Transform|BreakTransform (Variables|Default|GetLocalTransform)))
  (bind (_ashok _ashreason) (Class|BFLAshBuild|CanBuildHere :Row _ashrow :Location _ashloc :PlayerController (Variables|State|GetPlayerController)))
  (if (and _canbebuilt _ashok)
    ... (Zweig wie ESRPG bis vor (return true)) ...
    ; Ash Paket 8: neue Flagge sofort in die Listen (Review Focus 1)
    (Class|BFLAshBuild|NotifyFlagsChanged)
    (return true)
    (else
      (CallFunction|SendBuildingMessage(Client) "NewEnumerator0" false
        (select _canbebuilt (Class|BFLAshBuild|ReasonText :Reason _ashreason) "NSLOCTEXT(…wie ESRPG… \"You can't build here.\")"))))
```

(Die ESRPG-Meldung im `else` als Text-Literal übernehmen; `NotifyFlagsChanged` bei jedem Bau ist billig und erspart den Zeilen-Vergleich.)

`BP_AshFlag`: Override `FLAG_ALLOW_ALL_FN` laut Vorab (b) mit vollständigem Ersatz (kein Eltern-Aufruf):

```js
  await writeFn(FLAG, FLAG_ALLOW_ALL_FN, [], `(fn ${FLAG_ALLOW_ALL_FN} (PlayerController)
  ; S7even 10.10.: im Flaggen-Gebiet dürfen alle Mitspieler der Sitzung bauen, abreißen, reparieren
  (return true))`);
  for (const bp of [BC, FLAG]) await compile(bp);
}
```

(Parameterliste genau wie die geerbte Funktion laut Vorab (b); sperrt ESRPG laut Vorab gar nicht für Fremde, entfällt dieser Override – im Ledger vermerken.)

Run: `MSYS_NO_PATHCONV=1 node Tools/add_paket8.mjs regel`, danach `… setup_paket8.py bau` (Standardwerte am GameState, speichern).

- [ ] **Step 5: Prüfung grün**

Run: `bash Tools/run_check.sh "Tools/check_paket8.py regel" ASH-P8` → `ASH-P8 PASSED (regel)`.
Zusätzlich unverändert grün: `bash Tools/run_check.sh Tools/archiv-altes-ash/check_build_refund.py ASH-BUILDREFUNDCHECK` (die Prüf-Teile dort werden im Editor gesetzt, nicht gebaut – bleibt unberührt) und `bash Tools/run_check.sh Tools/archiv-altes-ash/check_item_bps.py ASH-ITEMBPCHECK`.

- [ ] **Step 6: Doku + Commit**

`docs/reference/esrpg-lehren.md`: „| <Tag des Baus> | BP_BuildingComponent | Paket 8 Flaggen-Regel: neue Variable `AshBuildReason`, neue Funktion `AshUpdateBuildStatus` (ESRPG-Prüfung + `BFL_AshBuild.CanBuildHere`, sperrt die Vorschau); `UpdateBuildingPosition` ruft sie statt `UpdateBuildStatus`; `FinishBuild` baut nur mit `CanBuildHere`, Meldung mit Grund, danach `NotifyFlagsChanged`. Quelle `Tools/add_paket8.mjs regel`, Sicherung `backup/BP_BuildingComponent_Paket8_*.uasset` | Bauen nur mit Flagge (S7even 10.10.) |“

```bash
git add Tools/setup_paket8.py Tools/add_paket8.mjs Tools/check_paket8.py docs/reference/esrpg-lehren.md Ash/Content/Ash/Systems/Building/BFL_AshBuild.uasset Ash/Content/Ash/Core/BP_AshGameState.uasset Ash/Content/Ash/Items/BP_AshFlag.uasset Ash/Content/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent.uasset Tools/ash_tables/backup/BP_BuildingComponent_Paket8_*.uasset
git commit -m "Paket 8 Task 3: Bauen nur im 25-m-Umkreis einer Flagge, drei Flaggen je Spieler, Schlafrolle/Lagerfeuer überall"
```

---

### Task 4: Dorf-Sperrzone, Setz-Hinweis mit Grund, Flaggen-Marke auf dem Kompass

**Files:**
- Modify: `Tools/setup_paket8.py` (Abschnitte `zone`, `texte`), `Tools/add_paket8.mjs` (Schritte `zone`, `kompass`), `Tools/check_paket8.py` (Modus `regel` erweitert)
- Modify: `Tools/add_windows2.mjs` (Setz-Hinweis, ab Z. 566), `Tools/add_hud.mjs` (`GetCompassMarkers`, ab Z. 846)
- Modify: `Tools/ash_tables/ash_ui_strings.csv`
- Create (Asset): `/Game/Ash/Systems/Building/BP_AshNoBuildZone`
- Modify (Assets): `BFL_AshBuild`, `/Game/Ash/UI/Windows/WBP_AshPlaceHint`, `/Game/Ash/Core/BFL_AshUI`, `ST_Ash_UI`
- Modify (Karte, nur nach S7evens Ja): `Ash/Content/Ash/Dev/Maps/L_AshTests.umap`

**Interfaces:**
- Consumes: `CanBuildHere`, `ReasonText`, `AshBuildReason`, `FlagSpots` (Task 3); Vorab (k) Pfad/Bauteil der ESRPG-Sperrzone, (j) `IsPointInBoxWithTransform`.
- Produces: `BP_AshNoBuildZone` (Kind der ESRPG-Sperrzone, Variable `AllowSave: bool = true`, im Editor änderbar); `BFL_AshBuild.IsInNoBuildZone` echt; `WBP_AshPlaceHint.ShowReason(Reason: int)`; Kompass zeigt Flaggen aus `BP_AshGameState.FlagSpots`; Texte `p8_flag_limit`, `p8_village`, geänderter `w2_place_flag`.

- [ ] **Step 1: Prüfung erweitern – muss scheitern**

In `check_paket8.py` vor dem Play (Modus `regel`) eine Prüf-Sperrzone im Raum „Später: Dorf“ setzen und im Play prüfen:

```python
ZONE_AT = unreal.Vector(5000.0, -2600.0, 0.0)      # Raum „Später: Dorf“ (x 4400–5600, y −3900 bis −1300)
def spawn_zone():
    cls = unreal.load_asset("/Game/Ash/Systems/Building/BP_AshNoBuildZone").generated_class()
    z = eas.spawn_actor_from_class(cls, ZONE_AT, unreal.Rotator(roll=0, pitch=0, yaw=0))
    z.set_actor_scale3d(unreal.Vector(1.0, 1.0, 1.0))
    z.tags = [unreal.Name("AshPruefP8")]
def r_zone():
    w, pc, _bc = server()
    for row in ("Ash_Bedroll", "Building_Campfire", "Building_Totem", "Building_Modular_Wall"):
        got = tuple(can(w, row, ZONE_AT, pc))
        if got != (False, 3): err(f"Sperrzone {row}: {got} statt (False, 3)")
    hint = pc.get_hud().get_editor_property("HUD").get_editor_property("PlaceHint")   # Variable PlaceHint an WBP_AshHUD (add_windows2 Phase B)
    for reason, want in ((1, "Ohne Flagge nur Schlafrolle und Lagerfeuer"), (2, "Höchstens 3 Flaggen je Spieler – erst eine abreißen"),
                         (3, "Im Dorf wird nicht gebaut")):
        hint.call_method("ShowReason", (reason,))
        t = str(hint.get_editor_property("FlagText").get_text())
        if t != want: err(f"Setz-Hinweis Grund {reason}: „{t}“")
    hint.call_method("ShowReason", (0,))
    if str(hint.get_editor_property("FlagText").get_visibility()) != "ESlateVisibility.COLLAPSED": err("Setz-Hinweis Grund 0 nicht aus")
    gs = unreal.GameplayStatics.get_game_state(w)
    marks = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BFL_AshUI").generated_class()).call_method("GetCompassMarkers", (w, pc, []))
    if sum(1 for m in marks if str(m.get_editor_property("Type")) == "Flagge") != len(gs.get_editor_property("FlagSpots")):
        err("Kompass: Zahl der Flaggen-Marken ≠ FlagSpots")
```

(`r_zone` nach `r_check3` einreihen; Feldname `Type` der Struktur `S_AshCompassMarker` und der Zugriff auf `WBP_AshHUD` wie in `Tools/check_windows2.py` Z. 311 abschreiben.)
Run: `bash Tools/run_check.sh "Tools/check_paket8.py regel" ASH-P8` → FAILED (Asset `BP_AshNoBuildZone` fehlt bzw. `ShowReason` fehlt).

- [ ] **Step 2: Sperrzone und Texte (`setup_paket8.py`, Abschnitte `zone`, `texte`)**

```python
if step("zone"):
    make_bp("/Game/Ash/Systems/Building/BP_AshNoBuildZone", ZONE_PARENT)   # ZONE_PARENT = Pfad der ESRPG-Sperrzone laut Vorab (k)

ROWS = {  # Schlüssel: (de, en); vorhandene Zeilen werden ersetzt, neue angehängt
    "w2_place_flag": ("Ohne Flagge nur Schlafrolle und Lagerfeuer", "Without a flag only bedroll and campfire"),
    "p8_flag_limit": ("Höchstens {0} Flaggen je Spieler – erst eine abreißen", "At most {0} flags per player – remove one first"),
    "p8_village": ("Im Dorf wird nicht gebaut", "No building in the village"),
    "me_saverule": ("nur im Bett, an der Schlafrolle oder im Dorf", "only in a bed, at a bedroll or in the village"),
    "me_tests": ("Testgelände", "Test grounds"),
    "me_tests_sub": ("nur im Editor · mit Speichern", "editor only · with saving"),
    "p8_load_stay": ("Gäste bleiben verbunden", "Guests stay connected"),
    "p8_load_rejoin": ("Gäste müssen danach neu beitreten", "Guests must rejoin afterwards"),
}
REJOIN = {"net_host_left": ("Der Host hat die Welt beendet oder einen Spielstand geladen – bitte neu beitreten.",
                            "The host closed the world or loaded a save – please rejoin.")}   # nur mit --rejoin (Task 8)
CSV = "G:/Game/Tools/ash_tables/ash_ui_strings.csv"
ST_ID = "/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI"
if step("texte"):
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    have = {r["Key"]: r for r in rows}
    for k, (de, en) in dict(ROWS, **(REJOIN if "--rejoin" in sys.argv else {})).items():
        if k in have:
            have[k]["de"], have[k]["en"] = de, en
        else:
            rows.append({"Key": k, "de": de, "en": en})
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["Key", "de", "en"], lineterminator="\n")
    w.writeheader(); w.writerows(rows)
    open(CSV, "w", encoding="utf-8", newline="").write(buf.getvalue())
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows([["Key", "SourceString"]] + [[r["Key"], r["de"]] for r in rows])
    cur = {k: unreal.StringTableLibrary.get_table_entry_source_string(ST_ID, k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)}
    if cur != {r["Key"]: r["de"] for r in rows}:
        unreal.load_asset(ST_ID.split(".")[0]).modify()
        if not unreal.StringTableLibrary.import_table_from_csv_string(ST_ID, out.getvalue()):
            raise RuntimeError(f"{TAG}: String Table nicht eingelesen")
        eal.save_asset(ST_ID.split(".")[0], only_if_is_dirty=False)
        print(f"{TAG} ST_Ash_UI: {len(rows)} Einträge")
```

Run: `… setup_paket8.py zone texte`.

- [ ] **Step 3: Zone, Hinweis, Kompass (DSL)**

`add_paket8.mjs` Schritt `zone`:

```js
const ZONE = "/Game/Ash/Systems/Building/BP_AshNoBuildZone.BP_AshNoBuildZone";
const ZONE_C = "/Game/Ash/Systems/Building/BP_AshNoBuildZone.BP_AshNoBuildZone_C";
const ZONE_BOX = "Box";   // Name des Kasten-Bauteils laut Vorab (k)
if (step("zone")) {
  await ensureVars(ZONE, [["AllowSave", "bool", { category: "Ash" }]]);
  await call("set_variable_instance_editable", { blueprint: { refPath: ZONE }, variable_name: "AllowSave", instance_editable: true });
  await compile(ZONE);
  await writeFn(BUILD, "IsInNoBuildZone", [], `(fn IsInNoBuildZone (Location)
  ; Liegt der Ort in einer Ash-Sperrzone (Dorf)? AllowSave = dort darf gespeichert werden (Dorf ja; spätere Zonen um Orte ggf. nein).
  ; Zonen sind Karten-Actors ohne Netz – sie stehen auf jedem Rechner.
  (for z (Actor|GetAllActorsofClass :ActorClass "${ZONE_C}")
    (bind box (Class|BPAshNoBuildZone|Get${ZONE_BOX} :self z))
    (if (Math|Box|IsPointInBoxWithTransform :Point Location :BoxWorldTransform (Transformation|GetWorldTransform :self box) :BoxExtent (Components|Box|GetUnscaledBoxExtent :self box))
      (return true (Class|BPAshNoBuildZone|GetAllowSave :self z))))
  (return false false))`);
  await compile(BUILD);
}
```

(Knoten-Kennungen laut Vorab (j); `IsPointInBoxWithTransform` erwartet die **unskalierte** Ausdehnung, weil die Skalierung in der Welt-Transform steckt.)

Setz-Hinweis in `Tools/add_windows2.mjs`, Widget `WBP_AshPlaceHint` (Z. 566 ff.): Funktion `ShowReason` ergänzen und `Refresh` anpassen.

```js
  funcs: [["Refresh", false, [], []], ["SetInfo", false, [["PartName", TEXT], ["Count", INT], ["Blocked", BOOL]], []],
          ["ShowReason", false, [["Reason", INT]], []]],
  // graphs: neu
    ["ShowReason", `(fn ShowReason (Reason)
  ; Paket 8: Grund aus BP_BuildingComponent.AshBuildReason (0 frei, 1 keine Flagge, 2 Flaggen-Grenze, 3 Dorf)
  ${SETV("FlagBlocked", "(> Reason 0)")}
  (bind t (Class|BFLAshBuild|ReasonText :Reason Reason))
  ${SETTEXT(V("FlagText"), "t")}
  ${VISIF(V("FlagText"), "(> Reason 0)", "HitTestInvisible")})`],
```

In `Refresh` direkt nach `${VIS("self", "HitTestInvisible")}` einfügen: `(CallFunction|ShowReason :Reason (Class|BPBuildingComponent|GetAshBuildReason :self bc))`; im `EventConstruct` die Zeile `${SETTEXT(V("FlagText"), ST("w2_place_flag"))}` entfernen (Text setzt jetzt `ShowReason`). Kopfkommentar Z. 570: „Flaggen-Zeile rot nur mit CanBuildHere (Paket 8, Soft)“ → „Flaggen-Zeile mit Grund aus BP_BuildingComponent.AshBuildReason (Paket 8)“.

Kompass in `Tools/add_hud.mjs`, `GetCompassMarkers` (Z. 846 ff.): den Zweig `(if (Actor|ActorHasTag :self a :Tag "AshFlag") ${MARKER("Flagge", …)} (elif …` durch die übrigen Zweige ersetzen (Grab, Questziel bleiben), und vor `(for a Tagged` einfügen:

```lisp
  ; Flaggen der Sitzung aus dem GameState (Paket 8: repliziert, auch ferne Flaggen; Actor-Tags kommen beim Gast nicht an)
  (bind ags (Utilities|Casting|CastToBP_AshGameState :Object (Game|GetGameState))
    (:then
      (for fs (Class|BPAshGameState|GetFlagSpots :self ags)
        (Utilities|Array|Add (Variables|Default|GetFound) (Utilities|Struct|MakeSAshCompassMarker fs "${MARK.Flagge}" ${TXT('""')} sGold)))
      (CallFunction|AddTaggedMarkers :Tagged Tagged))
    (:CastFailed
      (CallFunction|AddTaggedMarkers :Tagged Tagged)))
  (return (Variables|Default|GetFound)))
```

(Der Cast beendet den Block – darum wandert die bisherige `(for a Tagged …)`-Schleife unverändert in eine neue Funktion `AddTaggedMarkers(Tagged)` in `BFL_AshUI`, die in die Liste `Found` schreibt; Kopfkommentar „AshFlag -> Flagge (Gold; Paket 8 vergibt den Tag)“ → „Flaggen aus BP_AshGameState.FlagSpots (Paket 8)“. Hat Paket 7e diese Funktion schon umgebaut, deren Fassung als Ausgangspunkt nehmen.)

Runs (Editor offen, kein Play):

```bash
MSYS_NO_PATHCONV=1 node Tools/add_paket8.mjs zone
MSYS_NO_PATHCONV=1 node Tools/add_windows2.mjs WBP_AshPlaceHint
MSYS_NO_PATHCONV=1 node Tools/add_hud.mjs bfl
```

- [ ] **Step 4: Zone auf dem Testgelände (nur nach S7evens Ja)**

S7even fragen: „Darf ich L_AshTests speichern? Ich setze nur die Dorf-Sperrzone in den Raum ‚Später: Dorf‘.“ Bei Ja (Editor-Python, kein Play): Actor `BP_AshNoBuildZone` bei (5000, −2600, 0), Label `Ash_Test_P8_Dorf`, Kasten-Ausdehnung (600, 1300, 300) über das Kasten-Bauteil (nicht über die Skalierung), `AllowSave = true`, Karte speichern. Bei Nein: Anleitung in `docs/anleitungen/editor-einstellungen.md` (Task 9) – S7even zieht die Zone selbst aus dem Content-Browser in den Raum.

- [ ] **Step 5: Prüfungen grün**

Run: `bash Tools/run_check.sh "Tools/check_paket8.py regel" ASH-P8` → `PASSED (regel)`;
`bash Tools/run_check.sh Tools/check_windows2.py ASH-WINDOWS2` (Setz-Hinweis: SetInfo unverändert) und `bash Tools/run_check.sh Tools/check_hud.py ASH-HUD` → `PASSED` (falls `check_hud.py` die Flaggen-Marke über den Tag `AshFlag` erwartet, diese Erwartung auf `FlagSpots` umstellen).

- [ ] **Step 6: Commit**

```bash
git add Tools/setup_paket8.py Tools/add_paket8.mjs Tools/check_paket8.py Tools/add_windows2.mjs Tools/add_hud.mjs Tools/ash_tables/ash_ui_strings.csv Ash/Content/Ash/Systems/Building Ash/Content/Ash/UI/Windows/WBP_AshPlaceHint.uasset Ash/Content/Ash/Core/BFL_AshUI.uasset Ash/Content/Ash/Core/Localization/ST_Ash_UI.uasset
git commit -m "Paket 8 Task 4: Dorf-Sperrzone, Setz-Hinweis nennt den Grund, Flaggen-Marke aus dem GameState"
```

(`L_AshTests.umap` nur mit, wenn S7even in Step 4 Ja gesagt hat – und dann nur, wenn `git diff --stat` außer der Zone keine fremde Handarbeit zeigt; sonst S7even committen lassen.)

---

### Task 5: Testgelände mit Speichern starten (Hauptmenü-Knopf, nur im Editor)

**Files:**
- Modify: `Tools/add_menus.mjs` (Hauptmenü: `EventOnInitialized`, `MenuChosen`, `StartGame`, neues Ereignis `AshTestStart`; `AshHostStart`)
- Modify: `Tools/check_menus.py` (Liste der Einträge)
- Modify (Asset): `/Game/Ash/UI/Menus/WBP_AshMainMenu`

**Interfaces:**
- Consumes: Vorab (c) Startkarten-Variablen (Typ Name, `SingleplayerStartLevel`/`MultiplayerStartLevel`), (j) Knoten „nur im Editor“, (h) Sitzung im Editor-Play; Texte `me_tests`, `me_tests_sub` (Task 4).
- Produces: Eintrag „Testgelände“ (Kennung `Tests`) im Hauptmenü, nur im Editor; startet eine Koop-Welt auf `L_AshTests` mit Spielstand „Testgelände“. „Neues Spiel“ und „Welt eröffnen“ setzen die Startkarte vorher fest auf das Tal.

- [ ] **Step 1: Prüfung zuerst**

In `Tools/check_menus.py` Z. 143 die erwartete Liste um den Editor-Eintrag erweitern:

```python
    check(labels == ["WEITERSPIELEN", "NEUES SPIEL", "TESTGELÄNDE", "LADEN", "KOOP BEITRETEN", "EINSTELLUNGEN", "BEENDEN"], "Hauptmenü: 7 Einträge (Testgelände nur im Editor)", labels)
```

und im Kopfkommentar „6 Einträge“ → „7 Einträge (im Editor)“. Run: `bash Tools/run_check.sh "Tools/check_menus.py --widgets" ASH-MENUS` → FAILED (6 Einträge).

- [ ] **Step 2: Menü bauen**

In `Tools/add_menus.mjs`, Hauptmenü-`EventOnInitialized`, direkt nach `${ITEM("New", ST("me_new"))}`:

```lisp
      ; Paket 8: Testgelände mit Speichern – nur im Editor (ESRPG speichert nur bei Start übers Menü)
      (if (not (Development|IsPackagedforDistribution))
        ${ITEM("Tests", ST("me_tests"), ST("me_tests_sub"))})
```

(Kennung des Knotens laut Vorab (j); gibt es einen echten „nur Editor“-Knoten, den nehmen.) Neues Ereignis neben `AshHostStart` (gleicher `writeEventsConfirm`-Block):

```lisp
(event Custom|AshTestStart
  ; Paket 8: wie „Welt eröffnen“, aber Startkarte L_AshTests und Spielstand „Testgelände“ (Mitspieler über Koop beitreten)
  (bind agi (Utilities|Casting|CastToBP_AshGameInstance :Object ${GI}))
  (Class|BPGameInstance|SetSingleplayerStartLevel :self agi :SingleplayerStartLevel "L_AshTests")
  (Class|BPGameInstance|SetMultiplayerStartLevel :self agi :MultiplayerStartLevel "L_AshTests")
  (Online|Session|CreateSession (Widget|GetOwningPlayer) (Class|BPAshGameInstance|GetHostMaxPlayers :self agi)
    (:OnSuccess
      (Interfaces|BPIGameInstance|SaveAndLoad|CreateNewGameSaveSlotBPI(Message) :self ${GI} :SlotName "Testgelände" :IsMultiplayer true :NewPlayerData (CharacterSettings|GetNewPlayerData))
      (Interfaces|BPIGameInstance|LevelTransitions|StartNewGameBPI(Message) :self ${GI} :IsMultiplayer true))
    (:OnFailure
      (CallFunction|ShowError :Msg ${ST("net_lost")}))))
```

Ergab Vorab (h), dass Sitzungen im Editor-Play nicht gehen: statt `CreateSession` direkt `CreateNewGameSaveSlotBPI(… :IsMultiplayer false …)` + `StartNewGameBPI(… :IsMultiplayer false)` (Einzelspiel), Untertitel bleibt.
In `AshHostStart` und in `StartGame` als erste Zeilen dieselben zwei Setter mit `"L_AshValley"` (Konstante `VALLEY = "L_AshValley"` oben im Skript, Kommentar: „Tal am Schluss neu – Name hier ändern“). In `MenuChosen` den Fall ergänzen:

```lisp
    (:Tests
      (CallFunction|AshTestStart))
```

Run: `ONLYFN=WBP_AshMainMenu.MenuChosen,WBP_AshMainMenu.StartGame MSYS_NO_PATHCONV=1 node Tools/add_menus.mjs main` (Schrittname des Hauptmenü-Abschnitts laut Kopf von `add_menus.mjs`; der Ereignis-Graph wird von `writeEventsConfirm` als Ganzes geschrieben – so wie heute schon).

- [ ] **Step 3: Prüfungen grün + Handprobe**

Run: `bash Tools/run_check.sh "Tools/check_menus.py --widgets" ASH-MENUS` → `PASSED`; `bash Tools/run_check.sh "Tools/check_menus.py --karte" ASH-MENUS` → `PASSED`.
Handprobe (1 Spieler, Play auf `L_AshMainMenu`): „Testgelände“ → Ladebild → `L_AshTests`; Esc → Speichern ist gedimmt (Task 6) bzw. noch aktiv (vor Task 6); im Log keine Zeile „IsGameStarted“-Fehler. Danach Spielstand „Testgelände“ in der Lade-Liste sichtbar.

- [ ] **Step 4: Commit**

```bash
git add Tools/add_menus.mjs Tools/check_menus.py Ash/Content/Ash/UI/Menus/WBP_AshMainMenu.uasset
git commit -m "Paket 8 Task 5: Hauptmenü-Knopf Testgelände (nur im Editor) startet L_AshTests mit Speichern"
```

---

### Task 6: Speicher-Sperre (Bett, Schlafrolle, Dorf)

**Files:**
- Modify: `Tools/setup_paket8.py` (Abschnitt `save`), `Tools/add_paket8.mjs` (Schritt `speichern`), `Tools/check_paket8.py` (Modus `speichern`)
- Modify: `Tools/add_menus.mjs` (Pause: `EventOnInitialized` Speichern-Zeile, `MenuChosen :Save`; `HAS_SAVE_RULE`-Hinweise entfernen)
- Modify: `Tools/check_menus.py:307-308`
- Create (Asset): `/Game/Ash/Core/BFL_AshSave`
- Modify (Asset): `/Game/Ash/UI/Menus/WBP_AshPauseMenu`

**Interfaces:**
- Consumes: `IsInNoBuildZone` (Task 4), `SaveRadius` (Task 3), Vorab (l) Klasse `BP_Building_Bed`, (m) Pausemenü neu je Öffnen.
- Produces: `BFL_AshSave.CanSaveHere(Character: Pawn) -> bool` (Interface-Vertrag aus Paket 13).

- [ ] **Step 1: Prüfung schreiben – muss scheitern**

`check_paket8.py` Modus `speichern` (1 Spieler; Bett `Ash_Test_P6_Bett` bei (700, −2700, 0), Schlafrolle bei (1100, −2700, 0) im Raum „Schlafen“):

```python
SAVE = lambda: unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BFL_AshSave").generated_class())
def s_move(loc):
    _w, pc, _bc = server()
    pc.get_controlled_pawn().set_actor_location(loc, False, True)      # Funktion, kein set_editor_property
def s_can(want, what):
    w, pc, _bc = server()
    got = SAVE().call_method("CanSaveHere", (w, pc.get_controlled_pawn()))
    if bool(got) != want: err(f"CanSaveHere {what}: {got} statt {want}")
def s_pause(want_dim, what):
    w, pc, _bc = server()
    hud = pc.get_hud()
    hud.call_method("OpenPauseMenu")
    pm = hud.get_editor_property("PauseMenu")
    save = [i for i in items(pm.get_editor_property("Band")) if str(i.get_editor_property("ItemId")) == "Save"][0]   # items() wie check_menus.py
    if bool(save.get_editor_property("Dim")) != want_dim: err(f"Pause {what}: Speichern gedimmt {save.get_editor_property('Dim')}")
    pm.call_method("MenuChosen", (unreal.Name("Save"),))
    idx = pm.get_editor_property("Switcher").get_active_widget_index()   # Umschalter wie PAUSESW in add_menus.mjs
    if (idx == 2) == want_dim: err(f"Pause {what}: Speicher-Seite {'offen' if idx == 2 else 'zu'}")
    hud.call_method("ClosePauseMenu")
STEPS = [(5, lambda: s_move(unreal.Vector(700.0, -2550.0, 100.0))), (6, lambda: s_can(True, "1,5 m am Bett")),
         (6.5, lambda: s_pause(False, "am Bett")),
         (7.5, lambda: s_move(unreal.Vector(1100.0, -2550.0, 100.0))), (8.5, lambda: s_can(True, "1,5 m an der Schlafrolle")),
         (9, lambda: s_move(unreal.Vector(0.0, 0.0, 100.0))), (10, lambda: s_can(False, "Startraum, kein Bett")),
         (10.5, lambda: s_pause(True, "fern vom Bett")),                 # Review Focus 5: MenuChosen(Save) öffnet nichts
         (11.5, lambda: s_move(unreal.Vector(5000.0, -2600.0, 100.0))), (12.5, lambda: s_can(True, "Prüf-Dorfzone")),
         (13, None)]
```

(Vor dem Play wie in Task 4 eine Prüf-Zone `BP_AshNoBuildZone` mit Tag `AshPruefP8` bei (5000, −2600, 0) setzen, `AllowSave` = true; die Dorf-Zone aus Task 4 Step 4 tut es auch.)
Run: `bash Tools/run_check.sh "Tools/check_paket8.py speichern" ASH-P8` → FAILED (`BFL_AshSave` fehlt).

- [ ] **Step 2: Bibliothek**

`setup_paket8.py` Abschnitt `save`: `make_bp("/Game/Ash/Core/BFL_AshSave")`. `add_paket8.mjs` Schritt `speichern`:

```js
const SAVELIB = "/Game/Ash/Core/BFL_AshSave.BFL_AshSave";
const BED_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Bed.BP_Building_Bed_C";   // Vorab (l)
if (step("speichern")) {
  await ensureFn(SAVELIB, "CanSaveHere", [["Character", { class: "/Script/Engine.Pawn" }], ["CanSave", "bool", "out"]]);
  await writeFn(SAVELIB, "CanSaveHere", [], `(fn CanSaveHere (Character)
  ; Paket 8 (Spec §4.2): manuelles Speichern nur am Bett oder an der Schlafrolle (jede, Umkreis SaveRadius am BP_AshGameState,
  ; Annahme 2) oder in einer Sperrzone mit AllowSave (Dorf). Autospeichern ist davon nicht betroffen.
  (Utilities|IsValid Character
    (:"Is Valid"
      (bind loc (Transformation|GetActorLocation :self Character))
      (bind (inside allow) (Class|BFLAshBuild|IsInNoBuildZone :Location loc))
      (if (and inside allow)
        (return true)
        (else
          (bind gs (Utilities|Casting|CastToBP_AshGameState :Object (Game|GetGameState))
            (:then
              (for b (Actor|GetAllActorsofClass :ActorClass "${BED_C}")
                (if (and (Class|BPBuildingBaseObject|GetBuilt :self b) (<= (Actor|GetDistanceTo :self Character :OtherActor b) (Class|BPAshGameState|GetSaveRadius :self gs)))
                  (return true)))
              (return false))
            (:CastFailed
              (return false))))))
    (:"Is Not Valid"
      (return false))))`);
  await compile(SAVELIB);
}
```

(Sind `BP_AshBed`/`BP_AshBedroll` laut Vorab (l) keine Kinder von `BP_Building_Bed`, die Schleife zweimal mit beiden Ash-Klassen schreiben.)

- [ ] **Step 3: Pausemenü**

In `Tools/add_menus.mjs` (Pause, `EventOnInitialized`): Zeile 976–977 ersetzen durch

```lisp
      ; Speichern (Paket 8): nur Host und nur am Bett, an der Schlafrolle oder im Dorf (BFL_AshSave.CanSaveHere)
      (bind canSave (Class|BFLAshSave|CanSaveHere :Character (Widget|GetOwningPlayerPawn)))
      ${ITEM("Save", ST("me_save"), `(select host (select canSave ${TXT('""')} ${ST("me_saverule")}) ${ST("me_onlyhost")})`, "(or (not host) (not canSave))")}
```

In `MenuChosen` den Fall `:Save` so beginnen (Review Focus 5 – Menü kann offen bleiben, während die Figur weggetragen wird):

```lisp
    (:Save
      (if (Class|BFLAshSave|CanSaveHere :Character (Widget|GetOwningPlayerPawn))
        (Switcher|SetActiveWidgetIndex :self ${PAUSESW} :Index 2)
        … (bisheriger Inhalt von :Save ab UpdateGameSaves) …))
```

Zeilen 253–254 (`HAS_SAVE_RULE`) und 962 (Hinweis) entfernen; Kommentar „Speichern: Paket 8 (CanSaveHere) fehlt …“ entfällt. Ergab Vorab (m), dass das Pausemenü **nicht** bei jedem Öffnen neu entsteht, zusätzlich in `EventTick` des Pausemenüs nichts ändern – der Schutz in `MenuChosen` reicht, die gedimmte Zeile ist dann nur beim ersten Öffnen aktuell (im Ledger vermerken).
`Tools/check_menus.py` Z. 307–308: Host steht im Startraum (kein Bett) →

```python
    check(save is not None and save.get_editor_property("Dim") and text(save.get_editor_property("SubText")) == "nur im Bett, an der Schlafrolle oder im Dorf",
          "Host fern vom Bett: Speichern gedimmt mit Grund", text(save.get_editor_property("SubText")) if save else None)
```

Runs: `MSYS_NO_PATHCONV=1 node Tools/add_paket8.mjs speichern`, `ONLYFN=WBP_AshPauseMenu.MenuChosen MSYS_NO_PATHCONV=1 node Tools/add_menus.mjs pause` (Ereignis-Graph mit `EventOnInitialized` schreibt der Schritt `pause` ohnehin neu), `… setup_paket8.py save`.

- [ ] **Step 4: Prüfungen grün**

Run: `bash Tools/run_check.sh "Tools/check_paket8.py speichern" ASH-P8` → `PASSED (speichern)`; `bash Tools/run_check.sh "Tools/check_menus.py --widgets" ASH-MENUS` → `PASSED` (dieser Lauf hat 2 Spieler – zählt zu den drei der Sitzung).

- [ ] **Step 5: Commit**

```bash
git add Tools/setup_paket8.py Tools/add_paket8.mjs Tools/check_paket8.py Tools/add_menus.mjs Tools/check_menus.py Ash/Content/Ash/Core/BFL_AshSave.uasset Ash/Content/Ash/UI/Menus/WBP_AshPauseMenu.uasset
git commit -m "Paket 8 Task 6: Speichern nur am Bett, an der Schlafrolle oder im Dorf (Pausemenü gedimmt mit Grund)"
```

---

### Task 7: Werte je Spieler überleben Speichern und Laden (+ Aufwachpunkt, Grab, Spawnpunkt-Meldung)

**Files:**
- Modify: `Tools/setup_paket8.py` (Abschnitt `werte`), `Tools/add_paket8.mjs` (Schritt `werte`), `Tools/check_paket8.py` (Modus `werte`)
- Create (Asset): `/Game/Ash/Core/BP_AshPlayerValues` (Kind von `/Game/Ash/Core/BP_AshSaveActor`)
- Modify (Asset): `/Game/Ash/Core/BP_AshGameState` (`StartPaket8`)
- Create: `docs/tests/slice-loop-checkliste.md` (nur der Abschnitt „Bekannte Meldungen“, Rest in Task 9)

**Interfaces:**
- Consumes: `PlayerKey` (Task 3), `StartPaket8` (Task 3); 7e: `BP_AshPlayerState.AshWakeSpot`, `.AshGraveLocation`, `.bAshHasGrave` (Konstanten unten); Vorab (e) Spawnpunkt-Meldung, (i) SaveID, (j) Format-Helfer, (o) Wertebereiche.
- Produces: `BP_AshPlayerValues` (ein Actor je Welt, nur Server, SaveID −900010): `SavedVars: Array<String>` (Einträge `"<Feld>@<Spielerschlüssel>_/_<Wert>"`), `GetFormattedVariables_BPI`, `LoadData_BPI`, `ApplyPending()` (Takt 1 s), `DebugAddSaved(Line: String)` (nur für Prüfungen). Felder: `BodyTemperature`, `Fatigue`, `Wetness`, `AnchorX/Y/Z`, `GraveX/Y/Z`, `HasGrave`.

- [ ] **Step 1: Prüfung schreiben – muss scheitern**

`check_paket8.py` Modus `werte` (1 Spieler; Speichern/Laden wie `Tools/check_valley_save.py` Z. 107–120: `create_save_game_object(BP_GameSave_Session)`, `gi.call_method("SaveLevelData", (s,))`, `s.call_method("GetLevelData", …)`, `gi.call_method("LoadLevelData", (s, data))`):

```python
TEMP_C = unreal.load_asset("/Game/Ash/Systems/Survival/AC_AshTemperature").generated_class()
FAT_C = unreal.load_asset("/Game/Ash/Systems/Survival/AC_AshFatigue").generated_class()
WET_C = unreal.load_asset("/Game/Ash/Systems/Water/AC_AshWater").generated_class()
PV_C = unreal.load_asset("/Game/Ash/Core/BP_AshPlayerValues").generated_class()
TEST = {"BodyTemperature": 20.0, "Fatigue": 70.0, "Wetness": 60.0}   # weit weg vom Startwert; Wetness-Skala laut Vorab (o)
TOL = 5.0                                                            # Werte laufen je Sekunde etwas weiter (Vorab (o))
def comps():
    _w, pc, _bc = server()
    p = pc.get_controlled_pawn()
    return {"BodyTemperature": p.get_component_by_class(TEMP_C), "Fatigue": p.get_component_by_class(FAT_C), "Wetness": p.get_component_by_class(WET_C)}
def w_set(vals):
    for k, c in comps().items():
        c.call_method("AshDebugSet", (k, vals[k]))          # kleine Setz-Funktion je Bauteil, siehe Step 3 (Python darf im Play nichts setzen)
def w_flag_and_absent():
    build("Building_Totem", "/Game/Ash/Items/BP_AshFlag", FLAG_AT)
    pv = unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], PV_C)
    if len(pv) != 1: err(f"BP_AshPlayerValues {len(pv)} statt 1"); return
    pv[0].call_method("DebugAddSaved", ("Fatigue@Abwesend_/_42.000000",))   # Review Focus 4
def w_save():
    w = worlds()[0]
    st["s"] = unreal.GameplayStatics.create_save_game_object(SESSION)
    unreal.GameplayStatics.get_game_instance(w).call_method("SaveLevelData", (st["s"],))
def w_load():
    w = worlds()[0]
    s = st["s"]
    found, data = s.call_method("GetLevelData", (s.get_editor_property("CurrentLevel"),))
    unreal.GameplayStatics.get_game_instance(w).call_method("LoadLevelData", (s, data))
def w_verify():
    for k, c in comps().items():
        got = c.get_editor_property(k)
        if abs(got - TEST[k]) > TOL: err(f"{k} nach dem Laden {got:.1f} statt {TEST[k]}")
    pv = unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], PV_C)[0]
    if not any(str(v).startswith("Fatigue@Abwesend_/_42") for v in pv.get_editor_property("SavedVars")): err("Eintrag des abwesenden Spielers verloren")
    gs = unreal.GameplayStatics.get_game_state(worlds()[0])
    if len(gs.get_editor_property("FlagSpots")) != 1: err("Flagge nach dem Laden nicht in FlagSpots")   # Review Focus 3
    w, pc, _bc = server()
    if tuple(can(w, "Building_Modular_Wall", IN_10M, pc)) != (True, 0): err("nach dem Laden kein Bauen neben der Flagge")
    p = pc.get_controlled_pawn()
    anchor = p.get_editor_property(RESPAWN_VAR)
    if anchor is None or anchor.get_actor_label() != "Ash_Test_P6_Schlafrolle": err(f"Aufwachpunkt nach dem Laden {anchor}")
    if not p.get_editor_property(HASGRAVE_VAR) or (p.get_editor_property(GRAVE_VAR) - GRAVE_AT).length() > 50: err("Grab-Ort nach dem Laden")
STEPS = [(5, w_flag_and_absent), (6, lambda: w_set(TEST)), (6.5, w_anchor_grave_set), (7, w_save),
         (8, lambda: w_set({"BodyTemperature": 50.0, "Fatigue": 0.0, "Wetness": 0.0})), (8.5, w_anchor_grave_clear),
         (9, w_load), (11.5, w_verify), (12, None)]
```

```python
def w_anchor_grave_set():
    _w, pc, _bc = server()
    roll = [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor) if a.get_actor_label() == "Ash_Test_P6_Schlafrolle"]
    pc.get_controlled_pawn().call_method("AshDebugSetAnchor", (roll[0] if roll else None,))
    pc.get_controlled_pawn().call_method("AshDebugSetGrave", (GRAVE_AT, True))
def w_anchor_grave_clear():
    _w, pc, _bc = server()
    pc.get_controlled_pawn().call_method("AshDebugSetAnchor", (None,))
    pc.get_controlled_pawn().call_method("AshDebugSetGrave", (unreal.Vector(0.0, 0.0, 0.0), False))
```

(Labels gibt es im Play nicht immer – findet die Suche die Schlafrolle nicht, die nächste `BP_AshBedroll` zu (1100, −2700, 0) nehmen.)
Run: `bash Tools/run_check.sh "Tools/check_paket8.py werte" ASH-P8` → FAILED (`BP_AshPlayerValues 0 statt 1`).

- [ ] **Step 2: Asset und Standardwerte**

`setup_paket8.py`:

```python
if step("werte"):
    make_bp("/Game/Ash/Core/BP_AshPlayerValues", "/Game/Ash/Core/BP_AshSaveActor")
    cdo_set("/Game/Ash/Core/BP_AshPlayerValues", {"SaveID": -900010})   # feste negative Nummer: beim Laden nur Daten, kein Neu-Erzeugen
```

(SaveID laut Vorab (i) frei; sonst die nächste freie Zahl unter −900010 nehmen und hier eintragen.)

- [ ] **Step 3: Logik (`add_paket8.mjs` Schritt `werte`)**

```js
const PV = "/Game/Ash/Core/BP_AshPlayerValues.BP_AshPlayerValues";
const PV_C = "/Game/Ash/Core/BP_AshPlayerValues.BP_AshPlayerValues_C";
const PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const TEMP = "/Game/Ash/Systems/Survival/AC_AshTemperature.AC_AshTemperature";
const FAT = "/Game/Ash/Systems/Survival/AC_AshFatigue.AC_AshFatigue";
const WET = "/Game/Ash/Systems/Water/AC_AshWater.AC_AshWater";
// Paket 7e (Consumes): Namen am BP_AshPlayerState (Plan 7e Task 2/3) – laut Vorab (n) bestätigen
const RESPAWN_VAR = "AshWakeSpot", GRAVE_VAR = "AshGraveLocation", HASGRAVE_VAR = "bAshHasGrave";
const PSTATE = "/Game/Ash/Core/BP_AshPlayerState.BP_AshPlayerState";   // Pfad laut 7e Vorab (a) bestätigen
// ESRPG-Format "Name_/_Wert"; Schlüssel je Spieler: "<Feld>@<PlayerKey>" (Name-/String-Eingang laut Vorab (j))
const KEY = (field, key) => `(Utilities|String|Append "${field}@" ${key})`;
const PUT = (field, key, value) => `(Utilities|Array|Add (Variables|Default|GetOutVars) (SaveLibrary|Conversions|Float|FormatFloatVariabletoString ${KEY(field, key)} ${value}))`;
const GET = (field, key) => `(SaveLibrary|Conversions|Float|GetFormattedVariableFloatValue (Variables|Default|GetSavedVars) ${KEY(field, key)})`;
if (step("werte")) {
  await ensureVars(PV, [["SavedVars", "string", { container: "ARRAY" }], ["OutVars", "string", { container: "ARRAY" }],
    ["Present", "string", { container: "ARRAY" }], ["Applied", "string", { container: "ARRAY" }], ["TmpKeep", "bool"],
    ["TmpBest", { class: "/Script/Engine.Actor" }], ["TmpBestDist", "float"]]);
  // je Bauteil: Wert einsammeln / zurückgeben (Cast beendet den Block -> eine Funktion je Bauteil)
  for (const [fn, cls, field, cast] of [["Temperature", TEMP, "BodyTemperature", "AC_AshTemperature"], ["Fatigue", FAT, "Fatigue", "AC_AshFatigue"], ["Wetness", WET, "Wetness", "AC_AshWater"]]) {
    const C = cast.replace(/_/g, "");
    await ensureFn(PV, `Collect${fn}`, [["Pawn", { class: "/Script/Engine.Pawn" }], ["Key", "string"]]);
    await writeFn(PV, `Collect${fn}`, [], `(fn Collect${fn} (Pawn Key)
  (bind c (Utilities|Casting|CastTo${cast} :Object (Actor|GetComponentbyClass :self Pawn :ComponentClass "${cls}_C"))
    (:then
      ${PUT(field, "Key", `(Class|${C}|Get${field} :self c)`)})
    (:CastFailed)))`);
    await ensureFn(PV, `Apply${fn}`, [["Pawn", { class: "/Script/Engine.Pawn" }], ["Key", "string"]]);
    await writeFn(PV, `Apply${fn}`, [], `(fn Apply${fn} (Pawn Key)
  (bind (ok v) ${GET(field, "Key")})
  (if ok
    (bind c (Utilities|Casting|CastTo${cast} :Object (Actor|GetComponentbyClass :self Pawn :ComponentClass "${cls}_C"))
      (:then
        (Class|${C}|Set${field} :self c :${field} v))
      (:CastFailed))))`);
  }
```

Aufwachpunkt und Grab (7e) als je ein Paar `CollectRespawn`/`ApplyRespawn`, `CollectGrave`/`ApplyGrave` am Spielerstand
(`Pawn → GetPlayerState`, Cast auf `BP_AshPlayerState`):

```lisp
(fn CollectRespawn (Pawn Key)
  ; 7e: zuletzt benutztes Bett/Schlafrolle als Ort (der Actor wird beim Laden neu erzeugt, ein Verweis überlebt das nicht)
  (bind p (Utilities|Casting|CastToBP_AshPlayerState :Object (Pawn|GetPlayerState :self Pawn))
    (:then
      (bind a (Class|BPAshPlayerState|Get${RESPAWN_VAR} :self p))
      (if ${VALID("a")}
        (bind (lx ly lz) (Math|Vector|BreakVector (Transformation|GetActorLocation :self a)))
        ${PUT("AnchorX", "Key", "lx")}
        ${PUT("AnchorY", "Key", "ly")}
        ${PUT("AnchorZ", "Key", "lz")}))
    (:CastFailed)))
(fn ApplyRespawn (Pawn Key)
  ; nächstes Bett/Schlafrolle (BP_Building_Bed, Built) höchstens 1 m vom gespeicherten Ort
  (bind (okx x) ${GET("AnchorX", "Key")})
  (bind (oky y) ${GET("AnchorY", "Key")})
  (bind (okz z) ${GET("AnchorZ", "Key")})
  (if okx
    (Variables|Default|SetTmpBest None)
    (Variables|Default|SetTmpBestDist 100.0)
    (for b (Actor|GetAllActorsofClass :ActorClass "${BED_C}")
      (bind d (Math|Vector|Distance (Transformation|GetActorLocation :self b) (Math|Vector|MakeVector x y z)))
      (if (< d (Variables|Default|GetTmpBestDist))
        (Variables|Default|SetTmpBestDist d)
        (Variables|Default|SetTmpBest b)))
    (CallFunction|SetAnchor :Pawn Pawn :Anchor (Variables|Default|GetTmpBest))))
```

(`SetAnchor` = eigene kleine Funktion: `Pawn → GetPlayerState`, Cast auf `BP_AshPlayerState`, `Set${RESPAWN_VAR}`.) `CollectGrave`/`ApplyGrave` genauso mit `GraveX/Y/Z` und `HasGrave` (1/0), Setzen über `Set${GRAVE_VAR}` und `Set${HASGRAVE_VAR}`.

Speicher-Funktionen (Overrides, vollständiger Ersatz wie beim Wettermanager):

```js
  await writeFn(PV, "GetFormattedVariables_BPI", [], `(fn GetFormattedVariables_BPI ()
  ; Server, beim Speichern: Werte aller anwesenden Spieler neu einsammeln; Einträge abwesender Spieler aus dem letzten Laden
  ; behalten (Review Focus 4). Schlüssel = ESRPG-Spielerschlüssel (wie dessen eigene Spielerdaten).
  (Utilities|Array|Clear (Variables|Default|GetOutVars))
  (Utilities|Array|Clear (Variables|Default|GetPresent))
  (for ps (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState))
    (bind pawn (PlayerState|GetPawn :self ps))
    (if (Utilities|IsValid? pawn)
      (bind key (Class|BFLAshBuild|PlayerKey :Pawn pawn))
      (Utilities|Array|Add (Variables|Default|GetPresent) key)
      (CallFunction|CollectTemperature :Pawn pawn :Key key)
      (CallFunction|CollectFatigue :Pawn pawn :Key key)
      (CallFunction|CollectWetness :Pawn pawn :Key key)
      (CallFunction|CollectRespawn :Pawn pawn :Key key)
      (CallFunction|CollectGrave :Pawn pawn :Key key)))
  (for s (Variables|Default|GetSavedVars)
    (Variables|Default|SetTmpKeep true)
    (for k (Variables|Default|GetPresent)
      (if (> (Utilities|String|FindSubstring :SearchIn s :Substring (Utilities|String|Append (Utilities|String|Append "@" k) "_/_")) -1)
        (Variables|Default|SetTmpKeep false)))
    (if (Variables|Default|GetTmpKeep)
      (Utilities|Array|Add (Variables|Default|GetOutVars) s)))
  (Variables|Default|SetSavedVars (Variables|Default|GetOutVars))
  (return (Variables|Default|GetOutVars)))`);
  await writeFn(PV, "LoadData_BPI", [], `(fn LoadData_BPI (SaveData)
  ; Gespeicherte Einträge übernehmen; ApplyPending verteilt sie im nächsten Takt neu an alle anwesenden Spieler.
  ; Immer "true" (ein "false" meldet ESRPG rot).
  (bind (found data) (Interfaces|BPIGameSave|Load|GetActorSaveDataBPI(Message) SaveData (Variables|SaveSystem|GetSaveID)))
  (if found
    (bind (cls transform vars) (Utilities|Struct|BreakSTRSaveDataActor data))
    (Variables|Default|SetSavedVars vars)
    (Utilities|Array|Clear (Variables|Default|GetApplied))
    (return true)
    (else
      (return true))))`);
  await writeFn(PV, "ApplyPending", [], `(fn ApplyPending ()
  ; Server, jede Sekunde: Spieler, die noch keine Werte bekommen haben (neu verbunden, oder nach dem Laden), bekommen ihre
  ; gespeicherten Werte. Ein Eintrag fehlt (neues Spiel, neuer Spieler) -> Bauteil behält seinen Startwert.
  (for ps (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState))
    (bind pawn (PlayerState|GetPawn :self ps))
    (if (Utilities|IsValid? pawn)
      (bind key (Class|BFLAshBuild|PlayerKey :Pawn pawn))
      (if (not (Utilities|Array|ContainsItem (Variables|Default|GetApplied) key))
        (CallFunction|ApplyTemperature :Pawn pawn :Key key)
        (CallFunction|ApplyFatigue :Pawn pawn :Key key)
        (CallFunction|ApplyWetness :Pawn pawn :Key key)
        (CallFunction|ApplyRespawn :Pawn pawn :Key key)
        (CallFunction|ApplyGrave :Pawn pawn :Key key)
        (Utilities|Array|Add (Variables|Default|GetApplied) key)))))`);
  await writeFn(PV, "DebugAddSaved", [["Line", "string"]], `(fn DebugAddSaved (Line)
  ; nur für Tools/check_paket8.py (abwesender Spieler)
  (Utilities|Array|Add (Variables|Default|GetSavedVars) Line))`);
  await writeFn(PV, "Start", [], `(fn Start ()
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ApplyPending" :Time 1.0 :bLooping true))`);
  await compile(PV);
  await writeFn(GS, "StartPaket8", [], `(fn StartPaket8 ()
  ; Server: Takt der Flaggen-Listen; ein Speicher-Actor für Werte je Spieler (feste SaveID: beim Laden nur Daten)
  (if (Networking|HasAuthority)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "RefreshFlags" :Time 2.0 :bLooping true)
    (bind pv (Game|SpawnActorfromClass :Class "${PV_C}" :SpawnTransform (Math|Transform|MakeTransform) :CollisionHandlingOverride "AlwaysSpawn"))
    (Class|BPAshPlayerValues|Start :self pv)))`);
  await compile(GS);
```

(`(Utilities|IsValid? x)` = reiner Gültigkeits-Test als Wert; gibt es den im Katalog nicht, die Form `VALID(...)` aus `add_hud.mjs` nehmen.)
Prüf-Setzer (Python darf im Play nichts setzen), je mit Kommentar „nur für Tools/check_paket8.py“: in `AC_AshTemperature`, `AC_AshFatigue`, `AC_AshWater` je `AshDebugSet(Field: String, Value: float)` – z. B. `(fn AshDebugSet (Field Value) (Variables|Default|SetBodyTemperature Value))` (Field wird nicht ausgewertet, ein Wert je Bauteil); in `BP_AshPlayerCharacter` `AshDebugSetAnchor(Anchor: Actor)` = `(Variables|Default|Set${RESPAWN_VAR} Anchor)` und `AshDebugSetGrave(Location: Vector, Has: bool)` = `Set${GRAVE_VAR}` + `Set${HASGRAVE_VAR}`. `BP_AshPlayerCharacter.uasset` in den Commit von Step 6 aufnehmen. **Achtung:** `add_paket6.mjs`/`add_water.mjs` schreiben diese Bauteile neu, aber nur ihre eigenen Funktionen – `AshDebugSet` bleibt.

Runs: `… setup_paket8.py werte`, `MSYS_NO_PATHCONV=1 node Tools/add_paket8.mjs werte`, `… setup_paket8.py werte` (SaveID setzen, speichern).

- [ ] **Step 4: Prüfung grün + vorhandene Speicher-Prüfung**

Run: `bash Tools/run_check.sh "Tools/check_paket8.py werte" ASH-P8` → `PASSED (werte)`.
`Tools/check_valley_save.py` läuft nur im Tal (nicht anfassen) – stattdessen im Log des Laufs nach `Issue in the` suchen: neue Zeilen mit `BP_AshPlayerValues` = Fehler.

- [ ] **Step 5: Spawnpunkt-Meldung (Plan Teil 1, Schritt 5)**

Laut Vorab (e): ist die Meldung `Issue in the LoadData_BPI … BP_SpawnPoint_C` harmlos (kein Verlust), in `docs/tests/slice-loop-checkliste.md` Abschnitt „Bekannte Meldungen“ mit Ursache in einem Satz eintragen. Geht dabei etwas verloren (Gegner doppelt, Spawner leer): **nicht** hier beheben – S7even fragen und als eigenen kleinen Task in die Roadmap „Offen“ schreiben (ESRPG-Spawner gehören zu 7b/7d).

- [ ] **Step 6: Commit**

```bash
git add Tools/setup_paket8.py Tools/add_paket8.mjs Tools/check_paket8.py docs/tests/slice-loop-checkliste.md Ash/Content/Ash/Core/BP_AshPlayerValues.uasset Ash/Content/Ash/Core/BP_AshGameState.uasset Ash/Content/Ash/Systems/Survival/AC_AshTemperature.uasset Ash/Content/Ash/Systems/Survival/AC_AshFatigue.uasset Ash/Content/Ash/Systems/Water/AC_AshWater.uasset Ash/Content/Ash/Characters/Player/BP_AshPlayerCharacter.uasset
git commit -m "Paket 8 Task 7: Temperatur, Müdigkeit, Nässe, Aufwachpunkt und Grab-Ort je Spieler im Spielstand"
```

---

### Task 8: Koop-Laden aus dem Pausemenü

**Files:**
- Modify: `Tools/add_paket8.mjs` (Schritt `koop`), `Tools/check_paket8.py` (Modus `koop`), `Tools/add_menus.mjs` (Pause: Untertitel von „Laden“)
- Modify (Asset), **Weg A**: ESRPG `UI_LoadGameMenu` (Pfad laut Vorab (d)); **Weg B**: `/Game/Ash/UI/Menus/WBP_AshSaveList` (über `add_menus.mjs` Schritt `saves`)
- Modify (nur Rückfall): `Tools/ash_tables/ash_ui_strings.csv` (`net_host_left`), `ST_Ash_UI`

**Interfaces:**
- Consumes: Vorab (c) Ladeweg, (d) Weg A/B, (g) Probe „Gast bleibt“ ja/nein; Texte `p8_load_stay`, `p8_load_rejoin`.
- Produces: Laden im Koop übergibt `IsMultiplayer` der laufenden Sitzung; Pausemenü zeigt unter „Laden“ beim Host im Koop, was mit den Gästen passiert.

- [ ] **Step 1: Prüfung schreiben (Modus `koop`, 2 Spieler) – muss scheitern**

```python
# koop (2 Spieler, L_AshTests): A) Gast baut im Flaggen-Gebiet des Hosts (Review Focus 2): Host-Flagge per FinishBuild; dann
#    CanBuildHere mit dem Controller des Gasts in BEIDEN Welten gleich (innen (True,0), außen (False,1)), und FinishBuild auf der
#    Server-Kopie der Bau-Komponente des Gasts baut innen, außen nicht.
# B) Koop-Laden: Host legt Spielstand an (wie Vorab-Probe), speichert, lädt über den Lade-Weg des Pausemenüs (IsMultiplayer der
#    Sitzung). Erwartet je nach Entscheidung in docs/analysis/2026-10-10-paket8-vorabpruefung.md (g):
#    „bleibt“  -> nach 15 s zwei Play-Welten, Gast-Controller hat eine Figur, Temperatur des Gasts wie vor dem Speichern (±5)
#    „Hinweis“ -> Gast-Welt getrennt, BP_AshGameInstance.LastNetError des Gasts = net_host_left („… bitte neu beitreten.“)
EXPECT = "bleibt"   # bzw. "Hinweis" – aus der Vorab-Datei abschreiben
def k_guest_build():
    ws = worlds()
    guest_on_server = unreal.GameplayStatics.get_player_controller(ws[0], 1)
    guest_local = unreal.GameplayStatics.get_player_controller(ws[1], 0)
    for loc, want in ((IN_10M, (True, 0)), (OUT_30M, (False, 1))):
        a = tuple(can(ws[0], "Building_Modular_Wall", loc, guest_on_server))
        b = tuple(can(ws[1], "Building_Modular_Wall", loc, guest_local))
        if a != want or b != want: err(f"Gast @ {loc.x:.0f}: Server {a}, Gast {b}, erwartet {want}")
    bc = guest_on_server.get_components_by_class(BC_C)[0]
    for loc in (IN_10M, OUT_30M):
        bc.call_method("FinishBuild", (unreal.load_asset(WALL[1]).generated_class(), unreal.DataTableRowHandle(data_table=DT_BO, row_name=WALL[0]), unreal.Transform(location=loc), None))
```

Weitere Schritte: `k_verify_build` (Wand innen 1, außen 0), Lade-Teil wie Vorab-Probe (Aufrufnamen aus der Vorab-Datei), dann Urteil nach `EXPECT`.
Run: `bash Tools/run_check.sh "Tools/check_paket8.py koop" ASH-P8` → FAILED im Lade-Teil (Gast fliegt raus und `LastNetError` hat noch den alten Text, bzw. Gast-Werte fehlen).

- [ ] **Step 2: IsMultiplayer übergeben**

**Weg A** (`UI_LoadGameMenu` ist noch das Lade-Fenster): Sicherung der `.uasset` nach `Tools/ash_tables/backup/UI_LoadGameMenu_Paket8_<Zeit>.uasset`; dann in `add_paket8.mjs` Schritt `koop` (Muster Verdrahtung aus Task 3):

```js
if (step("koop")) {
  const LGM = "/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_LoadGameMenu.UI_LoadGameMenu";   // Vorab (d)
  const graph = { refPath: `${LGM}:EventGraph` };                                                        // Graph laut Vorab (d)
  const [load] = await call("find_nodes", { graph, title: "Load Game BPI" });
  const li = await info(load);
  const pinIdx = idx(li.input_pins, "IsMultiplayer");
  if (!li.input_pins[pinIdx].linked) {
    const mp = await call("create_node", { graph, type_id: "Interfaces|BPIGameInstance|Game|IsMultiplayerBPI(Message)", pos: { x: -300, y: 200 } });
    const mi = await info(mp);
    // Ziel (self) der Nachricht = GetGameInstance
    const gi = await call("create_node", { graph, type_id: "Game|GetGameInstance", pos: { x: -600, y: 200 } });
    const gii = await info(gi);
    await call("connect_pins", { output_pin: pin(gi, "out", idx(gii.output_pins, "ReturnValue")), input_pin: pin(mp, "in", idx(mi.input_pins, "self")) });
    await call("connect_pins", { output_pin: pin(mp, "out", idx(mi.output_pins, "IsMultiplayer")), input_pin: pin(load, "in", pinIdx) });
    console.log("ASH-P8 UI_LoadGameMenu: LoadGame_BPI.IsMultiplayer <- IsMultiplayer_BPI der Sitzung");
  }
  await compile(LGM);
}
```

(`info`, `idx`, `pin` wie in Task 3 oben im Skript als gemeinsame Helfer definieren; Pin- und Knotennamen aus `get_node_infos` laut Vorab (d) bestätigen.) `docs/reference/esrpg-lehren.md`: „| <Tag des Baus> | UI_LoadGameMenu | Paket 8 Koop-Laden: Eingang `IsMultiplayer` von `LoadGame_BPI` hängt an `IsMultiplayer_BPI` der GameInstance (vorher fest false → Gäste flogen raus); Quelle `Tools/add_paket8.mjs koop`, Sicherung `backup/UI_LoadGameMenu_Paket8_*.uasset` | Spec §4.2 Koop-Laden |“
**Weg B** (`WBP_AshSaveList` gebaut): in `add_menus.mjs` Schritt `saves`, Funktion `Confirm`, beim Laden `:IsMultiplayer (Interfaces|BPIGameInstance|Game|IsMultiplayerBPI(Message) :self ${GI})` statt `false`; keine ESRPG-Änderung.

Pausemenü (`add_menus.mjs`, Pause-`EventOnInitialized`, Zeile `ITEM("Load", …)`):

```lisp
      ${ITEM("Load", ST("me_load"), `(select host (select mp ${ST(LOAD_NOTE)} ${TXT('""')}) ${ST("me_onlyhost")})`, "(not host)")}
```

mit `const LOAD_NOTE = "p8_load_stay";` (Entscheidung „bleibt“) bzw. `"p8_load_rejoin"` (Entscheidung „Hinweis“) oben im Pause-Abschnitt.

- [ ] **Step 3: Rückfall „bitte neu beitreten“ (nur bei Entscheidung „Hinweis“)**

Trennt ESRPG die Gäste auch mit `IsMultiplayer=true` (Karte wird neu geöffnet): `… setup_paket8.py texte --rejoin` (setzt `net_host_left` auf „Der Host hat die Welt beendet oder einen Spielstand geladen – bitte neu beitreten.“). Der Gast landet über `BP_AshGameInstance.EventNetworkError` (ConnectionLost) im Hauptmenü und sieht diesen Kasten; er tritt über „Koop beitreten“ neu bei. Automatisches Neu-Beitreten bleibt für Paket 14 (Ledger + `docs/analysis/2026-10-08-gesamtueberblick-roadmap.md` §5 „Offene Entscheidungen“ eine Zeile).

- [ ] **Step 4: Läufe und Prüfung grün**

Runs: `MSYS_NO_PATHCONV=1 node Tools/add_paket8.mjs koop` (Weg A) bzw. `node Tools/add_menus.mjs saves` (Weg B); `ONLYFN=WBP_AshPauseMenu.MenuChosen MSYS_NO_PATHCONV=1 node Tools/add_menus.mjs pause`.
Run: `bash Tools/run_check.sh "Tools/check_paket8.py koop" ASH-P8` → `PASSED (koop)` (2-Spieler-Lauf).
Handprobe Wiederbeitritt (nur „Hinweis“, gleicher Lauf oder S7even in Task 9): Gast tritt neu bei → seine Temperatur/Müdigkeit/Nässe wie vor dem Laden (Task 7 verteilt nach Schlüssel).

- [ ] **Step 5: Commit**

```bash
git add Tools/add_paket8.mjs Tools/check_paket8.py Tools/add_menus.mjs Tools/setup_paket8.py Tools/ash_tables/ash_ui_strings.csv docs/reference/esrpg-lehren.md Ash/Content/Ash/UI/Menus Ash/Content/Ash/Core/Localization/ST_Ash_UI.uasset
# Weg A zusätzlich: Ash/Content/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_LoadGameMenu.uasset Tools/ash_tables/backup/UI_LoadGameMenu_Paket8_*.uasset
git commit -m "Paket 8 Task 8: Koop-Laden übergibt die Sitzung, Pausemenü sagt, was mit den Gästen passiert"
```

---

### Task 9: Spielschleifen-Test, Anleitung, Tag `slice-loop`

**Files:**
- Modify: `docs/tests/slice-loop-checkliste.md` (vollständig)
- Modify: `docs/anleitungen/editor-einstellungen.md` (neuer Abschnitt)
- Modify: `docs/analysis/2026-10-08-gesamtueberblick-roadmap.md` (§4 Schritt E „Stand“)

**Interfaces:**
- Consumes: alles aus Task 2–8 und den Paketen 7c, 7d, 7e; Vorab (h) für den Weg des Koop-Tests.

- [ ] **Step 1: Gesamtprüfung (ein Spieler, dann zwei)**

Nacheinander, alle `PASSED`:
`check_build_items.py`, `check_build_refund.py`, `check_item_bps.py`, `check_windows2.py`, `check_menus.py --karte`, `check_paket8.py regel`, `check_paket8.py speichern`, `check_paket8.py werte`, `check_survival.py`, `check_temperature.py`, `check_water.py` (Urteils-Kennungen laut Kopf der Skripte, z. B. `ASH-WATERCHECK`), dazu die Prüfungen aus 7c/7d/7e laut deren Plänen.
Zwei Spieler (höchstens drei Läufe in dieser Sitzung): `check_paket8.py koop`, `check_hud.py`, `check_windows.py`.
Kompilieren aller Ash-Blueprints mit `warnings_as_errors` (Muster `Tools/check_ui_style.py` bzw. `compile_blueprint` über `/Game/Ash`).

- [ ] **Step 2: Checkliste schreiben**

`docs/tests/slice-loop-checkliste.md`:

```markdown
# Zwischenstand „Spielschleife“ (Koop, 20 Minuten) – Tag `slice-loop`

Start: Weg laut docs/analysis/2026-10-10-paket8-vorabpruefung.md (h):
- **über das Hauptmenü** (Play auf L_AshMainMenu, 2 Spieler): Host „Testgelände“, Gast „Koop beitreten“; oder
- **Rückfall:** Koop-Teil mit 2 Spielern direkt auf L_AshTests (ohne Speichern), Speichern/Laden-Teil (Punkt 8) mit 1 Spieler über „Testgelände“.

- [ ] 1. Start nur mit Fackel; V wechselt die Sicht.
- [ ] 2. Holz/Stein/Fasern sammeln → Werkbank → Steinaxt, Speer, Bogen + Pfeile, Schwert oder Kampfaxt (7c).
- [ ] 3. Lagerfeuer, Kleidung → Nacht überstehen (Temperatur sichtbar).
- [ ] 4. Wölfe nachts im Rudel, Kadaver mit dem Messer zerlegen (7d); Banditen zu zweit.
- [ ] 5. Ausweichen/Parieren/Ausdauer fühlbar; Sterben → Grab mit Inventar + Schnellleiste, Ausrüstung bleibt, Aufwachen an der zuletzt benutzten Schlafrolle/am Bett; im Koop hebt der Mitspieler auf (E halten) (7e).
- [ ] 6. Flagge setzen → Hütte aus Hausteilen (aus dem Inventar, Wand 3 kg) im Umkreis von 25 m; außerhalb rote Vorschau „Ohne Flagge nur Schlafrolle und Lagerfeuer“; Schlafrolle und Lagerfeuer gehen überall; vierte Flagge gesperrt; im Raum „Später: Dorf“ geht gar nichts („Im Dorf wird nicht gebaut“).
- [ ] 7. Der Gast baut im Flaggen-Gebiet des Hosts; die Kompass-Marke der Flagge sieht auch der Gast aus großer Entfernung.
- [ ] 8. Speichern nur am Bett/an der Schlafrolle/im Dorf (sonst gedimmt mit Grund); Laden im Koop: Gast bleibt verbunden bzw. sieht „bitte neu beitreten“ und tritt neu bei; danach Temperatur, Müdigkeit, Nässe, Aufwachpunkt, Grab-Marke und Flaggen wie vorher.
- [ ] 9. Müdigkeit → beide schlafen → Morgen.
- [ ] 10. Alle Blueprints kompilieren ohne Warnung, alle Prüfungen grün, Log ohne rote Fehler (außer „Bekannte Meldungen“ unten), ≥ 60 fps auf dem Testgelände.

## Bekannte Meldungen
(aus Task 7 Step 5)
```

- [ ] **Step 3: Anleitung (stehender Wunsch von S7even)**

`docs/anleitungen/editor-einstellungen.md`, neuer Abschnitt „Bauen, Flagge, Speichern: wo stelle ich was ein?“:
- Flaggen-Umkreis, Flaggen je Spieler, Teile ohne Flagge, Speicher-Umkreis am Bett: `/Game/Ash/Core/BP_AshGameState` → Class Defaults → Kategorie **Ash|Tuning** (`FlagRadius` in cm, `FlagsPerPlayer`, `FreeBuildRows`, `SaveRadius`). Zahl im Text „Höchstens 3 Flaggen“ steht in `BFL_AshBuild.ReasonText` – mitändern.
- Dorf-Sperrzone setzen: `/Game/Ash/Systems/Building/BP_AshNoBuildZone` in die Karte ziehen, Größe am Kasten-Bauteil (Box Extent, nicht Skalierung), Haken `AllowSave` = hier darf gespeichert werden.
- Gewicht der Hausteile: `Tools/archiv-altes-ash/build_items_plan.py` `WALL_KG`, dann `gen_build_items.py` + `apply_items.py`.
- Testgelände mit Speichern: Play auf `L_AshMainMenu` → „Testgelände“ (nur im Editor).

- [ ] **Step 4: Spielschleifen-Test mit S7even**

S7even spielt die Checkliste (20 min, zwei Fenster oder mit einem Freund); Befunde als Ledger-Zeilen, Fehler vor dem Tag beheben (je Befund: Prüfung rot → Fix → grün). Kein Play bei ausgeschaltetem Bildschirm.

- [ ] **Step 5: Abschluss-Commit und Tag (erst nach S7evens „alle zehn Punkte ok“)**

Roadmap §4 Schritt E: „Stand“ → „erledigt, Tag `slice-loop`“.

```bash
git fetch
git add docs/tests/slice-loop-checkliste.md docs/anleitungen/editor-einstellungen.md docs/analysis/2026-10-08-gesamtueberblick-roadmap.md
git commit -m "Paket 8 Task 9: Spielschleifen-Test bestanden, Anleitung Bauen/Flagge/Speichern"
git tag slice-loop
```

Danach: frischer Prüfer für den ganzen Zweig (`vor-paket-8..HEAD`), Gedächtnis-Einträge („Flaggen-Regel: GameState-Listen statt Actor-Tags“, „Werte je Spieler in BP_AshPlayerValues“), Zweig mit S7even zusammenführen.

## Hinweis aus Paket 7e (10.10.2026)

Grab-Liste (`AshGraves`, Ort `AshGraveLocation`), Aufwachpunkt (`AshWakeSpot`/`AshWakeLocation`/`AshWakeKind`) und gemerkte Ausrüstung
(`AshKeptEquipment`) stehen am `BP_AshPlayerState` und müssen in Paket 8 gespeichert/geladen werden; die Gräber selbst (`BP_AshGrave`,
`OwnerState`) ebenso. Den Flaggen-Ort dort mit ablegen (`AshFlagLocation`, repliziert – Kompass/Karte lesen ihn wie das Grab über eine
`BFL_AshUI`-Funktion statt über Actor-Tags). Netz-Falle für Prüfungen: Netz-Nachrichten aus Python-Aufrufen kommen beim Mitspieler nie an.
