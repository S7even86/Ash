# Ash Slice v2, Teil 1: Umsetzungsplan Pakete 1–8 (bis Zwischenstand „Spielschleife“)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Aus dem heutigen Stand (Woche 1 fertig, `L_AshValley` angelegt) wird ein 20-Minuten-Koop-Spielkreis im Tal: MetaHuman-Spieler mit First Person, Sammeln/Herstellen, Tag/Nacht/Wetter mit Temperatur und Müdigkeit, Soulslike-Kampf gegen Banditen und Wölfe, Bauen, Speichern/Laden im Koop – die Basis für Siegel, Fertigkeiten und Questkette in Teil 2.

**Architecture:** Reines Blueprint-Projekt auf ESRPG-V5-Basis. Neue Logik liegt unter `Content/Ash/` nach der Struktur der Spec §3.1 (Systems/…, Characters/…, Items/, World/); ESRPG wird über Kind-Blueprints, neue Komponenten und Tabellenzeilen erweitert, jede Änderung an ESRPG-Assets steht in `docs/esrpg-changes.md`. Claude arbeitet über Epics Unreal MCP (Blueprint-DSL, DataTable-, Asset-, Editor-Werkzeuge) und Python Remote Execution; S7even übernimmt Editor-Arbeit mit Klicks oder Augen (Fab-Migration, Level-Gestaltung, MetaHuman-Creator, Spielen).

**Tech Stack:** Unreal Engine 5.8.3 (Blueprints, World Partition, Data Layers, Niagara, OnlineSubsystemSteam), Epic Unreal MCP + All Toolsets, Python 3.11 (Engine-Python, `Tools/ue_remote.py`), Git + Git LFS, GitHub `S7even86/Ash`.

**Spec:** `docs/superpowers/specs/2026-09-28-ash-slice-v2-design.md` (Pakete 1–8 aus §5; Systeme aus §4.2–4.5; Assets aus §4.7)

## Global Constraints

- Engine **5.8.3** unter `G:\Unreal Engine\UE_5.8`; Editor-Sprache **Englisch** (`[Internationalization] Language=en`), sonst liefert die Blueprint-DSL leeren Text.
- Projekt `G:\Game\Ash\Ash.uproject`. Neue Inhalte nur unter `Content/Ash/` nach Spec §3.1: `Core/`, `Systems/<System>/`, `Characters/{Player,MetaHumans,Enemies,NPCs,Animations}/`, `Items/`, `World/{Maps,Regions}/`, `UI/`, `Shared/`, `Dev/`. Fremdes nach `Content/Vendor/<Paket>/`; `Content/EasySurvivalRPG/` bleibt, wo es ist; `Content/MetaHumans/` bleibt im Wurzel. Keine Nicht-Asset-Dateien unter `Content/` (CSV/JSON/Notizen → `Tools/` oder `docs/`).
- Blueprints, kein C++ (keine Build Tools). Kein GAS, keine Modular Game Features. C++ nur nach Entscheidung in `docs/decisions/`.
- Präfixe: `BP_Ash*`, `AC_Ash*`, `BPI_Ash*`, `BFL_Ash*`, `DT_Ash*`, `DA_Ash*`, `ST_Ash_*`, `L_Ash*`, `WBP_Ash*`, `FT_Ash*`, `ANS_Ash*`, `NS_Ash*`. Log-Kategorie `LogAsh`, Präfix `Ash:`.
- ESRPG-Kern unverändert, wo möglich; **jede Änderung an einem Asset unter `Content/EasySurvivalRPG/` wird in `docs/esrpg-changes.md` eingetragen** (Asset, Was, Warum, Datum).
- Assets: nur Fab-Bibliothek (`docs/fab-library/owned-titles_2026-09-28.csv`, 532 Titel); Pakete unterhalb 5.8 über ein Zwischenprojekt der freigegebenen Version migrieren. Unsichere Lizenzen (❓/⚠️) nur als Platzhalter, im Inventar geführt, vor Release ersetzt.
- Tabellen: Quelle `Tools/ash_tables/*.csv|json`; Änderungen per `DataTableTools.set_rows`/Python; **vor jedem Commit `Tools/export_tables.py` laufen lassen**.
- Koop-Regel: 4 Spieler im Slice, Auslegung für 8; ein Arbeitspaket ist erst fertig, wenn es mit Host und Client (PIE, 2 Spieler, Listen Server) lief.
- Ein Commit pro Arbeitspaket, Tags `week-NN`, Zwischenstand-Tag `slice-loop`. Nie `--dangerously-skip-permissions`.
- Vor jeder Claude-Sitzung: S7even speichert alles (Strg+Shift+S) und committet. Claude nennt vorab die Assets, die er anfasst. Nach dem Lesen von ESRPG-Blueprints per DSL: beim Schließen „Don't Save“ für nur gelesene Assets.
- `SteamDevAppId` bleibt `480` (Test).

## Review Focus

Diese Fälle deckt keine Aufgabe von allein ab; jede Zeile bekommt ihren Test in der genannten Aufgabe:

1. **Content-Umzug bricht Verweise:** Nach dem Umzug der Quixel-Ordner nach `Vendor/` und von `L_AshValley` nach `World/Maps/` fehlen Meshes oder die Karte lädt nicht; erwartet: `L_AshValley` lädt mit 6.061 Actor-Deskriptoren, Viewport zeigt das Dorf, Log ohne „Failed to load“/„Redirector“. → Task 1, Schritt 3.
2. **Karten-Pfade in der Config:** `GameDefaultMap`, `EditorStartupMap`, `ServerDefaultMap` zeigen nach dem Umzug noch auf `/Game/Ash/Maps/…`; erwartet: PIE-Log „LoadMap /Game/Ash/World/Maps/L_AshValley“. → Task 1, Schritt 3.
3. **Temperatur ohne Wettermanager:** Auf einer Karte ohne `BP_AshWeatherManager` (z. B. `L_AshTests`) darf `AC_AshTemperature` nicht abstürzen; erwartet: Basis 15 °C, Wetter-Modifikator 0, Log-Warnung `Ash: no weather manager`. → Task 6, Schritt 7.
4. **Dodge während Angriff oder Abklingzeit:** `TryDodge` während einer laufenden Angriffs-Montage oder innerhalb 0,8 s nach dem letzten Dodge; erwartet: `false`, keine Ausdauer abgezogen. → Task 7, Schritt 3.
5. **Zeit überspringen mit abgemeldetem Client:** Ein Spieler verlässt die Session, während die anderen im Bett liegen; erwartet: nur verbundene `PlayerState`s zählen, der Zeitsprung passiert. → Task 6, Schritt 8 (PIE-Prüfung).

---

## Arbeitsweise mit den Werkzeugen (für jede Aufgabe)

**MCP-Aufrufe** über `mcp__unreal-mcp__call_tool` mit `toolset_name`, `tool_name`, `arguments`; Objekte als `{"refPath": "<Pfad>"}`. Toolsets wie im Plan vom 27.09. (`editor_toolset.toolsets.blueprint.BlueprintTools`, `…data_table.DataTableTools`, `…asset.AssetTools`, `EditorToolset.EditorAppToolset`, `EditorToolset.LogsToolset`, `AutomationTestToolset.AutomationTestToolset`, `MetaHumanToolset`, `ConfigSettingsToolset`). Neue oder unbekannte Tools vorher mit `describe_toolset` nachschlagen.

**Python im Editor:** `& "G:\Unreal Engine\UE_5.8\Engine\Binaries\ThirdParty\Python3\Win64\python.exe" G:\Game\Tools\ue_remote.py G:\Game\Tools\<skript>.py` (PowerShell).

**DSL-Schritte:** Wo eine Funktion in ESRPG erst gelesen werden muss (Signatur, Knoten-IDs), nennt der Schritt das Asset, das Werkzeug (`list_functions`, `read_graph_dsl`, `find_node_types`) und das erwartete Ergebnis; die DSL wird dann mit `write_graph_dsl` geschrieben und mit `compile_blueprint(warnings_as_errors=true)` geprüft. Das ist die im Projekt etablierte Arbeitsweise (Plan 27.09., Tasks 7/8).

**Bekannte Pfade:** ESRPG-Tabellen `/Game/EasySurvivalRPG/Blueprints/DataTables/DT_*`; Spieler `/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player`, Kinder `…/Characters/Players/BP_Character_Player_{Survivor,…}`; Komponenten `/Game/EasySurvivalRPG/Blueprints/Components/BP_{Attributes,Building,Container,Crafting,DamageSystem,Equipment,Hotbar,Interaction,PlayerManager,Trade}Component`; Spielklassen `…/Game/GameModes/BP_GameMode_Game`, `…/Game/GameInstance/BP_GameInstance`, `…/Game/GameStates/BP_GameState_Base`, `…/Game/GameSaves/BP_GameSave_{Session,Settings}`; Bauteile `…/InteractionObjects/BuildingObjects/`; Bett `BP_Building_Bed`, Lagerfeuer `BP_Building_Campfire`, Loot-Container `BP_LootContainer`, Spawner `BP_SpawnPoint`; Status-Effekte `…/Abilities/StatusEffects/BP_StatusEffect_{Base,TickDamage,OverrideSpeed,ChangeState}`; MGE-Tag/Nacht `/Game/Blueprints/BP_TimeOfDay` (nach Umzug `/Game/Vendor/MedievalGameEnvironment/Blueprints/BP_TimeOfDay`).

---

## Paket 1

### Task 1: Task 6 abschließen – Content-Umzug, Bereinigungen, Tal spielbereit, `week-02`

**Files:**
- Create: `G:\Game\Tools\move_content.py`, `G:\Game\Tools\set_spatial_loading.py`, `G:\Game\docs\esrpg-changes.md`, `G:\Game\docs\tests\week-02-checkliste.md`, ggf. `G:\Game\docs\decisions\0003-vendor-ordner.md`
- Modify: `G:\Game\Tools\setup_valley.py`, `G:\Game\.gitignore`, `G:\Game\README.md`, `G:\Game\Ash\Config\DefaultEngine.ini`, `Tools/ash_tables/DT_Skills.*`, `Tools/ash_tables/DT_CraftingLists.*`, `Tools/ash_tables/DT_LootLists.*`, `Tools/ash_tables/DT_TradeLists.*`
- Delete: `G:\Game\Ash\Content\Ash\Spike\Demo_WP.ini`

**Interfaces:**
- Consumes: `L_AshValley` (6.061 Actor-Deskriptoren, 2 PlayerStarts), `Tools/setup_valley.py`, `Tools/export_tables.py`, `Tools/check_disabled.mjs`.
- Produces: Karte `/Game/Ash/World/Maps/L_AshValley` (Standard-, Editor- und Server-Karte) mit `BP_GameMode_Game`, PlayerStarts auf dem Dorfplatz, ESRPG-Ressourcen; Quixel unter `/Game/Vendor/MedievalGameEnvironment/…` (oder Rückfall dokumentiert); `docs/esrpg-changes.md` als laufendes Protokoll; Tag `week-02`.

- [ ] **Schritt 1: Stand sichern** (Claude) — `git status` sauber? sonst commit „WIP vor Content-Umzug“. Editor geschlossen. `Demo_WP.ini` löschen (`rm Ash/Content/Ash/Spike/Demo_WP.ini`).

- [ ] **Schritt 2: Umzug per Python** (Claude, Editor offen, S7even schaut zu) — `Tools/move_content.py`:

```python
import unreal
EAL = unreal.EditorAssetLibrary
MOVES = [("/Game/Ash/Maps", "/Game/Ash/World/Maps")]
MGE = ["Audio","Blueprints","Cinematics","Effects","Environment","Maps","Materials","Megascans","Meshes","MSPresets","PhysMat","Textures","ThirdParty"]
MOVES += [(f"/Game/{d}", f"/Game/Vendor/MedievalGameEnvironment/{d}") for d in MGE]
for src, dst in MOVES:
    if not EAL.does_directory_exist(src):
        print("ASH-MOVE skip (missing):", src); continue
    ok = EAL.rename_directory(src, dst)   # legt Redirectors an, passt Verweise an
    print("ASH-MOVE", src, "->", dst, "ok=", ok)
EAL.save_directory("/Game/Ash", recursive=True)
EAL.save_directory("/Game/Vendor", recursive=True)
print("ASH-MOVE done")
```

Erwartet: 14 Zeilen `ok= True`. Dauer: einige Minuten (17 GB werden nicht kopiert, nur umbenannt; Redirectors entstehen). Danach S7even im Content Browser: Rechtsklick auf `Content` → **Fix Up Redirectors in Folder** (löscht die Redirectors und schreibt Verweise, auch in den externen Actor-Dateien von `L_AshValley`, um). Erwartung im Output Log: keine „Failed to load“-Zeilen.

**Rückfall (Spec §7):** Zeigt `L_AshValley` danach fehlende Meshes oder dauert das Fixup länger als 30 Minuten: `git checkout -- Ash/Content` + `robocopy` aus `I:\MedievalGameEnvironment\Content` erneut, Quixel bleibt im Wurzel, nur `L_AshValley` zieht nach `World/Maps`; Entscheidung in `docs/decisions/0003-vendor-ordner.md` („Vendor/ nur für neue Pakete“).

- [ ] **Schritt 3: Verweise und Config prüfen** (Review-Focus 1 + 2; Claude) — `DefaultEngine.ini`: `EditorStartupMap`, `GameDefaultMap`, `ServerDefaultMap` alle auf `/Game/Ash/World/Maps/L_AshValley`. Dann `Tools/wp_count.py` mit `MAP = "/Game/Ash/World/Maps/L_AshValley"`: erwartet `6061` (+ 2 PlayerStarts = 6063 Dateien in `__ExternalActors__/Ash/World/Maps/L_AshValley`). `EditorAppToolset.StartPIE` → `LogsToolset`: Zeile `LoadMap /Game/Ash/World/Maps/L_AshValley`, keine `Failed to load`, keine `LogRedirectors`-Fehler; `CaptureViewport` zeigt das Dorf. `StopPIE`.

- [ ] **Schritt 4: `.gitignore`, README, esrpg-changes** (Claude) — In `.gitignore` die 13 MGE-Muster von `Ash/Content/<Ordner>/` auf `Ash/Content/Vendor/MedievalGameEnvironment/<Ordner>/` ändern, `__ExternalActors__/Maps/` → `__ExternalActors__/Vendor/MedievalGameEnvironment/Maps/` (gleich für `__ExternalObjects__`). README-Abschnitt „MGE wiederherstellen“: `robocopy "I:\MedievalGameEnvironment\Content" "G:\Game\Ash\Content\Vendor\MedievalGameEnvironment" /E /XO` und Hinweis, dass danach einmal `Tools/move_content.py` **nicht** nötig ist (Zielpfad direkt). `docs/esrpg-changes.md` anlegen:

```markdown
# Änderungen an ESRPG-Assets (Content/EasySurvivalRPG)
| Datum | Asset | Änderung | Grund |
|---|---|---|---|
| 2026-09-27 | DT_CraftingLists, DT_LootLists, DT_StartingEquipment | 18 moderne Items + 4 Rezepte entfernt (Tools/disabled_items.csv) | Fantasy-Setting |
```

`git status`: die Umbenennung von `__ExternalActors__/Ash/Maps/…` → `…/Ash/World/Maps/…` erscheint als Rename (LFS-Pointer unverändert).

- [ ] **Schritt 5: Bereinigungen in Tabellen** (Claude, MCP) — `DataTableTools.remove_rows` auf `DT_Skills`: Zeilen `Firearms`, `Blunderbuss` (Namen vorher mit `list_rows` bestätigen). `Teleportation`: in `Tools/ash_tables/DT_Items.json` den Zeilennamen suchen (`grep -i teleport Tools/ash_tables/*.json`), dann mit `Tools/find_refs.mjs` alle Vorkommen in `DT_CraftingLists`, `DT_LootLists`, `DT_TradeLists` finden und per `set_rows` entfernen (Muster wie `Tools/build_disable_payloads.mjs`); `DT_Items` bleibt. `Tools/disabled_items.csv` um die Zeile `Usable_Teleportation,magie` (tatsächlicher Name) ergänzen; `node Tools/check_disabled.mjs` → `DISABLED CHECK PASSED`. `Tools/export_tables.py` laufen lassen. Einträge in `docs/esrpg-changes.md`.

- [ ] **Schritt 6: VSM einschalten und messen** (Claude + S7even) — `DefaultEngine.ini`: `r.Shadow.Virtual.Enable=1`. S7even startet PIE auf `L_AshValley`, Konsole `stat fps`, 30 s auf dem Dorfplatz stehen und einmal drehen: FPS-Wert vorher (VSM aus, aus Schritt 3) und nachher notieren in `docs/tests/week-02-checkliste.md`. Bleibt ≥ 60 → VSM bleibt an; sonst zurück auf 0 und Notiz in der Checkliste.

- [ ] **Schritt 7: GameMode-Override und PlayerStarts** (Claude, Python) — `Tools/setup_valley.py` anpassen: `MAP = "/Game/Ash/World/Maps/L_AshValley"`, GameMode über `world.get_world_settings().set_editor_property("default_game_mode", gm)`, vorher die zwei alten PlayerStarts löschen (`unreal.EditorLevelLibrary.get_all_level_actors()` filtern nach Label `PlayerStart_Ash_*` → `destroy_actor`), dann zwei neue an den Dorfplatz-Koordinaten spawnen. Koordinaten: Claude nimmt `EditorAppToolset.CaptureViewport` von oben über dem Dorfplatz, S7even bestätigt die Stelle oder nennt eine bessere; Claude liest die Weltposition per Python (`unreal.EditorLevelLibrary.get_selected_level_actors()` nach Klick von S7even auf ein Objekt am Platz). Ausgabe erwartet: `ASH-VALLEY gamemode= <Class '…BP_GameMode_Game_C'> startup= /Game/Ash/World/Maps/L_AshValley`.

- [ ] **Schritt 8: ESRPG-Ressourcen platzieren** (S7even 30 min, dann Claude) — Claude nennt Klassen per `AssetTools.find_assets {"folder_path": "/Game/EasySurvivalRPG/Blueprints/InteractionObjects", "name": "Tree"}` bzw. `Mine`, `Collectable`. S7even zieht 5 Bäume (`BP_Tree_Palm*` als Platzhalter, in Paket 5 ersetzt), 3 Erz-Felsen (`BP_Mine_Iron`), 3 Sammelobjekte am Waldrand und eine Werkbank + ein Lagerfeuer am Dorfplatz in die Karte. Danach `Tools/set_spatial_loading.py`:

```python
import unreal
MAP = "/Game/Ash/World/Maps/L_AshValley"
unreal.EditorLevelLibrary.load_level(MAP)
iface = unreal.load_object(None, "/Game/EasySurvivalRPG/Blueprints/Interfaces/BPI_SaveData.BPI_SaveData")
n = 0
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.get_class().implements_interface(iface) if hasattr(a.get_class(), "implements_interface") else unreal.SystemLibrary.does_implement_interface(a, iface):
        if a.get_editor_property("is_spatially_loaded"):
            a.set_editor_property("is_spatially_loaded", False); n += 1
unreal.EditorLevelLibrary.save_current_level()
print("ASH-SPATIAL set false on", n, "actors")
```

Erwartet: `n` = Anzahl der platzierten ESRPG-Actors (Regel 1 aus DEC1). Pfad von `BPI_SaveData` vorher mit `find_assets` bestätigen.

- [ ] **Schritt 9: Koop-Test** (S7even spielt, Claude prüft Log) — `docs/tests/week-02-checkliste.md`:

```markdown
# Woche 2: Tal-Karte im Koop (2 Fenster, L_AshValley)
- [ ] FPS Dorfplatz: VSM aus ___ / VSM an ___ (Ziel ≥ 60)
- [ ] Beide Spieler spawnen frei auf dem Dorfplatz
- [ ] Beide sehen Nanite-Gebäude und Wald ohne Löcher (World Partition streamt)
- [ ] Spieler 1 fällt einen Baum, Spieler 2 sieht Holz droppen
- [ ] Spieler 2 baut ein Fundament vor der Schmiede
- [ ] Speichern, PIE neu, laden: Fundament da, Bäume/Erz da
- [ ] Output Log ohne rote Fehler (Claude)
```

- [ ] **Schritt 10: Commit und Tag** (Claude) — `Tools/export_tables.py`; dann

```bash
cd /g/Game && git add -A Ash/Content/Ash Ash/Content/__ExternalActors__/Ash Ash/Config Tools docs .gitignore README.md && git commit -q -m "Ash: Content-Struktur (World/Maps, Vendor), Bereinigungen, L_AshValley spielbereit, VSM" && git tag -a week-02 -m "Woche 2: Tal-Karte spielbereit" && git push origin phase0-fundament week-02
```

**Abnahme:** Checkliste Woche 2 komplett; Karte unter `/Game/Ash/World/Maps/`; Quixel unter `Vendor/` oder Entscheidung 0003; `check_disabled.mjs` grün; `docs/esrpg-changes.md` vorhanden.

---

## Paket 2

### Task 2: MetaHuman-Spielercharakter mit ESRPG-Animationen (übernommen aus Plan 27.09., Task 7)

**Files:**
- Create (Editor): `/Game/Ash/Characters/MetaHumans/{MH_Ash_M, MH_Ash_F}`, `/Game/Ash/Characters/Player/BP_AshPlayerCharacter`, `/Game/Ash/Characters/Animations/{IK_Jess, RTG_Jess_To_MH, ABP_Jess_MH, Retargeted/…}`, `/Game/Ash/Characters/Animations/DT_AshAnimations_Player`
- Create: `G:\Game\Tools\retarget_anims.py`, `G:\Game\docs\tests\week-03-checkliste.md`, ggf. `G:\Game\docs\decisions\0004-charakter.md`
- Modify: `G:\Game\Ash\Ash.uproject` (Plugins), `BP_GameInstance` Default-Werte (ESRPG → Eintrag in `docs/esrpg-changes.md`)

**Interfaces:**
- Consumes: `BP_Character_Player_Survivor`, `ABP_Jess`, `SK_Jess_Skeleton` (UE4-Knochennamen), `DT_Animations_Player` (132 Zeilen), Sockets `socket_weapon_r, socket_backpack, hand_r_magic, hand_l_magic, hand_r_torch` (Befunde Plan 27.09., Task 7).
- Produces: `BP_AshPlayerCharacter` (Kind von `BP_Character_Player_Survivor`) als Spielerklasse in `BP_GameInstance.PlayerCharacterClass(es)`; alle Jess-Animationen retargetet mit Suffix `_MH` unter `Animations/Retargeted/`; `ABP_Jess_MH`; `DT_AshAnimations_Player`.

**Vorbereitung (S7even, vor der Woche):** GASP (`Game Animation Sample`) auf Fab kostenlos beziehen (nicht in der Bibliothek) – wird nur für den Rückfall gebraucht.

- [ ] **Schritt 1: Plugins** (Claude, Editor geschlossen) — in `Ash.uproject` `MetaHumanCharacter`, `MetaHumanSDK`, `MetaHumanGenerator` auf `Enabled`. S7even öffnet den Editor. Prüfen: `list_toolsets` enthält `MetaHumanToolset`.
- [ ] **Schritt 2: Zwei MetaHumans** (Claude über MCP, S7even im Creator) — `MetaHumanToolset.create` → `begin_edit` → `set_body_shape` → `set_skin_tone` → `set_eye_color` → `end_edit` für `MH_Ash_M` (athletisch) und `MH_Ash_F` (normal). Gesicht, Haare, Kleidung wählt S7even im MetaHuman Creator (Doppelklick auf das Asset; Claude beschreibt jeden Klick), dann **Assemble** (Qualität „Optimized“). Zu Wochenbeginn: Name des Assemble-Knopfes und entstehender Blueprint per `describe_toolset MetaHumanToolset` und Sichtprüfung bestätigen.
- [ ] **Schritt 3: IK Rig Jess** (Claude, Python) — `IKRigDefinition` `/Game/Ash/Characters/Animations/IK_Jess`, Vorschau-Mesh `SK_Jess_Body_001`, `apply_auto_generated_retarget_definition()`, `apply_auto_fbik()`. Prüfen: `get_retarget_chains()` enthält Spine, Neck, Head, LeftArm, RightArm, LeftLeg, RightLeg, Finger.
- [ ] **Schritt 4: Retargeter** (Claude, Python) — `IKRetargeter` `RTG_Jess_To_MH`: Quelle `IK_Jess`, Ziel `/MetaHumanCharacter/Animation/Retargeting/RTG_MH_IKRig` bzw. auto-generiertes Rig des MetaHuman-Körpers; `add_default_ops()`, `auto_map_chains()`, `auto_align_all_bones()` (Jess in A-Pose). Sichtprüfung durch S7even (Arme, Finger, Füße).
- [ ] **Schritt 5: Batch-Retarget** (Claude, Python `Tools/retarget_anims.py`) — Quellen = alle Anim-Assets, die `ABP_Jess` oder `DT_Animations_Player` referenzieren (`AssetTools.get_dependencies`); `IKRetargetBatchOperation.duplicate_and_retarget(assets, source_mesh, target_mesh, retargeter, suffix="_MH", folder="/Game/Ash/Characters/Animations/Retargeted")`; `ABP_Jess` → `ABP_Jess_MH`. `DT_AshAnimations_Player` = Kopie von `DT_Animations_Player` mit `_MH`-Pfaden (CSV aus `Tools/ash_tables`, Python-Ersetzung, `DataTableTools.import_file`). Prüfen: Anzahl retargeteter Assets = Anzahl Quellen; `ABP_Jess_MH` kompiliert.
- [ ] **Schritt 6: `BP_AshPlayerCharacter`** (Claude, MCP) — `BlueprintTools.create("/Game/Ash/Characters/Player", "BP_AshPlayerCharacter", parent "BP_Character_Player_Survivor")`; Leader-`Mesh` = MetaHuman-Körper mit `ABP_Jess_MH`; Jess-Folge-Meshes leeren; MetaHuman-Gesicht/Haare als Folge-Meshes (Leader Pose); Sockets aus der Befundliste am MetaHuman-Körper (`SkeletalMeshTools.add_socket`); Animationstabelle auf `DT_AshAnimations_Player` (Variable per `list_variables` ermitteln). `BP_GameInstance.PlayerCharacterClass(es)` → `BP_AshPlayerCharacter` (Default-Wert; Eintrag in `docs/esrpg-changes.md`). `compile_blueprint(warnings_as_errors=true)`.
- [ ] **Schritt 7: Test** (S7even, Claude prüft Log/FPS) — `docs/tests/week-03-checkliste.md`: Gehen, Sprinten, Springen, Schlagen, Baum fällen, Bauen, Fackel in der Hand ohne T-Pose; 2 Spieler sehen einander korrekt; `stat fps` ≥ 60 mit beiden MetaHumans im Bild.
- [ ] **Schritt 8: Commit** — Assets unter `Ash/Content/Ash/Characters`, `Tools/retarget_anims.py`, Checkliste; Tag erst nach Task 3.

**Abnahme:** wie Checkliste Woche 3, Teil Charakter. **Rückfall:** Manny/Quinn + GASP, Entscheidung `docs/decisions/0004-charakter.md`.

---

## Paket 3

### Task 3: First-Person-Kamera (übernommen aus Plan 27.09., Task 8)

**Files:**
- Create (Editor): `/Game/Ash/Systems/Camera/AC_AshCameraMode`
- Modify: `G:\Game\Ash\Config\DefaultInput.ini`, `DT_StanceCameraSettings` (neue Zeile, ESRPG → `esrpg-changes.md`), `BP_AshPlayerCharacter` (Override `SetAimingCamera`, Input-Event), `BP_GameSave_Settings` (Bool `AshFirstPerson`, ESRPG → `esrpg-changes.md`), `docs/tests/week-03-checkliste.md`

**Interfaces:**
- Produces: `AC_AshCameraMode` mit `bFirstPerson (bool, lokal, nicht repliziert)`, `ToggleCameraMode()`, Dispatcher `OnCameraModeChanged(bFirstPerson)`.

- [ ] **Schritt 1: Taste** — `DefaultInput.ini`: `+ActionMappings=(ActionName="AshToggleCamera",bShift=False,bCtrl=False,bAlt=False,bCmd=False,Key=V)`.
- [ ] **Schritt 2: Kamera-Werte** — `set_rows` auf `DT_StanceCameraSettings`, Zeile `Player_FirstPerson`: `CameraLength 0`, `CameraOffset (X=15,Y=0,Z=70)`, `CameraLag 0`, `MinPitch -80`, `MaxPitch 80`; `AimingCameraSettings` identisch. Export.
- [ ] **Schritt 3: `AC_AshCameraMode`** (DSL) — Variable `bFirstPerson`; `ToggleCameraMode`: `bFirstPerson = !bFirstPerson`; bei `true`: Gesicht/Haar-Meshes `SetOwnerNoSee(true)`, `bUseControllerRotationYaw = true`, `CharacterMovement.bOrientRotationToMovement = false`; bei `false` zurück; danach `SetAimingCamera(IsAimingCamera)` am Besitzer, `OnCameraModeChanged` feuern.
- [ ] **Schritt 4: Override `SetAimingCamera`** in `BP_AshPlayerCharacter` — wenn `AC_AshCameraMode.bFirstPerson`: `TargetCameraSettings` aus Zeile `Player_FirstPerson` (`GetDataTableRow`), sonst Elternaufruf. Signatur vorher mit `list_functions BP_Character_Player` lesen.
- [ ] **Schritt 5: Eingabe** — Event `InputAction AshToggleCamera` → `AC_AshCameraMode.ToggleCameraMode`.
- [ ] **Schritt 6: Speichern** — `BP_GameSave_Settings`: Bool `AshFirstPerson` (`add_variable`); beim Spawn (`BeginPlay` von `BP_AshPlayerCharacter`, nur lokal) anwenden, beim Toggle schreiben (Speicherfunktion per `list_functions` auf `BP_GameSave_Settings`/`BP_SaveLibrary`).
- [ ] **Schritt 7: Test** (S7even) — V wechselt weich; kein Kopf/Haar im Bild, Arme sichtbar; Baum-Interaktion und Bau-Vorschau zielen auf die Bildschirmmitte; Modus bleibt nach Speichern/Laden; im Koop sieht der andere den ganzen Körper.
- [ ] **Schritt 8: Commit und Tag `week-03`.**

**Abnahme:** wie Schritt 7. Kopf-Kamera nur nach Spieltest als Nachrüstung (Spec §4.2).

---

## Paket 4

### Task 4: Spikes (je ≤ 1 Tag) mit Entscheidungsdokumenten

**Files:**
- Create: `docs/decisions/0002-fertigkeiten.md`, `docs/decisions/0005-data-layers.md`, `docs/decisions/0006-dialog-bedingungen.md`, `docs/decisions/0007-esrpg-version.md`; Spike-Assets nur unter `/Game/Ash/Dev/Spike/` (lokal)

**Interfaces:**
- Produces: vier Entscheidungen, die Task 5–8 und Teil 2 (Fertigkeiten, Siegel/Data Layers, Dialoge) festlegen.

- [ ] **Spike A: Fertigkeiten ohne Level** (Claude) — Fragen: Wo prüft ESRPG `RequiredCharacterLevel` und `RequiredSkillPoints`? Woher kommen Skillpunkte? Vorgehen: `AssetTools.find_assets name:"SkillTree"` und `"AbilitySystem"`; `list_functions`/`read_graph_dsl` auf `UI_SkillTree`, `UI_SkillSlot`, `BP_AbilitySystemComponent`, `BP_Ability_AddExperience`; Testzeile `Ash_TestSkill` in `DT_Skills` mit `RequiredCharacterLevel 0`, `RequiredSkillPoints 0` → im PIE freischaltbar? Ergebnis in `0002-fertigkeiten.md`: **Variante A** (ESRPG-Skilltree bleibt; `AC_AshSkills` liefert Stufen, Sperre per Override auf `RequiredSkillLevel`) oder **Variante B** (eigenes `WBP_AshSkills`, ESRPG-Skilltree ungenutzt). Testzeile danach entfernen.
- [ ] **Spike B: Runtime-Data-Layer + Speichern** (Claude, auf `/Game/Ash/Dev/Spike/Demo_WP`) — Data Layer Asset `DL_SpikeCorrupted` (Runtime), 3 StaticMesh-Actors zuordnen, Initial State `Unloaded`; Level-Blueprint: Taste K → `SetDataLayerRuntimeState(Activated)`; ESRPG speichern, Neustart, laden: Ist der Layer nach dem Laden wieder aus (erwartet, weil ESRPG ihn nicht kennt) → dann muss der Weltzustand den Layer-Zustand beim Laden wiederherstellen (Teil 2). Ergebnis in `0005-data-layers.md` mit dem gemessenen Verhalten.
- [ ] **Spike C: Dialog-Bedingungen** (Claude) — `DataTableTools.get_schema DT_DialogueReplies` und `read_graph_dsl BP_Dialogue_Base` (Antwort-Filterung): Gibt es Felder wie `RequiredQuest`, `RequiredItem`, `Condition`? Ergebnis in `0006-dialog-bedingungen.md`: **ESRPG erweitern** (neue Spalte `AshCondition` + Prüfung in einer Kind-Klasse `BP_AshDialogue_Base`) oder **Defender Dialogue System** (Fab 5.8 ✅) mit Begründung.
- [ ] **Spike D: ESRPG-Fassung** (S7even 10 min, Claude) — S7even öffnet im Epic-Launcher/Fab die Bibliothek → „Easy Survival RPG V5“ → Version für 5.8 und Datum notieren. Claude vergleicht mit `Tools/ash_tables`-Export (Zeilenzahlen) und dem Projekt (`DefaultEngine.ini` Kommentar-Version, falls vorhanden). Ergebnis in `0007-esrpg-version.md`: neuer Stand ja/nein; wenn ja: Migrationsweg (frische 5.8-Kopie → unsere Änderungen aus `esrpg-changes.md` erneut anwenden) und Zeitpunkt (vor Task 7).
- [ ] **Commit** — nur `docs/decisions/*`; Spike-Assets bleiben lokal.

**Abnahme:** vier Entscheidungsdokumente mit Frage, Vorgehen, Messung, Entscheidung, Kosten bei Irrtum.

---

## Paket 5

### Task 5: Überleben-Content – Ressourcen, Zerlegen, Rezepte, Kleidung, Schlafrolle

**Files:**
- Create (Editor): `/Game/Ash/Items/Resources/{BP_AshTree_Spruce, BP_AshTree_Oak, BP_AshMine_Copper, BP_AshCollectable_Herb_{Yarrow,Nettle,Moss}, BP_AshCollectable_Berry}` (Kinder von `BP_Tree_Base`, `BP_Mine_Iron`, `BP_Collectable_*`), `/Game/Ash/Items/BP_AshCarcass` (Kind von `BP_LootContainer`), `/Game/Ash/Items/DT_AshItemExt` (Struct `S_AshItemExt`), `/Game/Ash/Items/BP_AshBedroll` (Bauteil), Icons unter `/Game/Ash/Items/Icons/`
- Modify: `DT_Items`, `DT_Blueprints`, `DT_CraftingLists`, `DT_LootLists`, `DT_StartingEquipment`, `DT_BuildingObjects`, `DT_BuildingLists` (alle ESRPG → `esrpg-changes.md`; Quelle `Tools/ash_tables/`)
- Create: `Tools/ash_tables/ash_items_slice.csv` (Quelle der neuen Zeilen), `docs/tests/week-05-checkliste.md`

**Interfaces:**
- Consumes: Stationen `Workbench`, `Campfire`, `Mortar` (Zeilen in `DT_CraftingLists`); ESRPG-Ernte-Logik (`BP_Tree_Base`, `BP_Mine_*`, Loot-Listen `Tree_Hit`, `Tree_Destruct`, `Mine_DestructStage_*`).
- Produces: Item-Zeilen `Ash_*` (Holz Fichte/Eiche, Kupfererz, 3 Kräuter, Beeren, Fell, Fleisch, Sehne, Knochen, Leinen, Wolle, Leder, Verband, Kräutertrank, Fackel, Schlafrolle, Kleidung `Ash_Cloth_{Linen,Wool,Leather}_{Body,Legs}`), Rezepte `Ash_Recipe_*` (~25), `DT_AshItemExt` mit `Insulation` pro Kleidungszeile (Leinen 5, Wolle 15, Leder 10 je Teil), `BP_AshCarcass` mit `RequiredToolTag = Ash.Tool.Knife`, `BP_AshBedroll` mit `BedQuality = 0.3` (Bett 1.0), `Item_AshBedroll` (Gewicht 8).

- [ ] **Schritt 1: Tabellen-Quelle** (Claude) — `Tools/ash_tables/ash_items_slice.csv` nach ESRPG-Schema (`get_schema DT_Items`) mit den Zeilen oben (Gewicht, Stapel, Kategorie, Icon-Pfad, `CanDecay` bei Fleisch/Beeren, `MaxDurability` bei Werkzeugen/Kleidung). Rezepte in `DT_Blueprints` (`RequiredTime` 3–10 s, `Experience` 5–20 → später Handwerk) und Zuordnung in `DT_CraftingLists` (Workbench/Campfire/Mortar/Character). `DT_StartingEquipment`: Zeile `Ash_Start` = nur Fackel. Import per `DataTableTools.add_rows`/`set_rows`; Export; Einträge in `esrpg-changes.md`.
- [ ] **Schritt 2: Ressourcen-Blueprints** (Claude, MCP) — Kinder anlegen, Meshes zuweisen (Fichte/Eiche: Megascans Trees bzw. MGE-Fichte; Kupfer: `BP_Mine_Iron`-Mesh mit Kupfer-Material; Kräuter/Beeren: Megascans-Pflanzen), Loot-Listen `Ash_Tree_Spruce_Hit/Destruct`, `Ash_Mine_Copper_*`, `Ash_Herb_*` in `DT_LootLists`. S7even ersetzt danach die Palmen-Platzhalter aus Task 1 im Tal durch die neuen Bäume und setzt 20 Kräuter/Beeren (Claude zählt mit `get_all_level_actors`, setzt `is_spatially_loaded=false` mit `Tools/set_spatial_loading.py`).
- [ ] **Schritt 3: Zerlegen** (Claude, DSL) — `BP_AshCarcass`: Variable `RequiredToolTag (GameplayTag)`; Interaktions-Funktion von `BP_LootContainer` per `list_functions` ermitteln (die, die `UI_LootContainer` öffnet) und in der Kindklasse überschreiben: hat der Spieler ein ausgerüstetes Item mit Tag `Ash.Tool.Knife` (Hotbar/Equipment per `BP_EquipmentComponent`-Funktion) → Eltern-Aufruf, sonst Meldung `Ash: Messer nötig` (ESRPG-Notify-Widget, Funktion per `find_node_types "Notification"`). Tiere (Paket 7) spawnen beim Tod `BP_AshCarcass` statt des Standard-Loot-Bags – Hook wird in Task 7 gesetzt; hier reicht ein Test-Spawn in `L_AshTests`.
- [ ] **Schritt 4: Kleidung mit Isolation** (Claude) — `S_AshItemExt {Insulation: float, HeatResist: float}`; `DT_AshItemExt` (RowName = Item-Zeile) mit den Werten oben; `BFL_AshItems.GetInsulation(Character) → float` summiert über alle Equipment-Slots (Slots per `BP_EquipmentComponent` `list_functions` lesen). Wird in Task 6 konsumiert.
- [ ] **Schritt 5: Schlafrolle** (Claude) — `BP_AshBedroll` als Kind von `BP_Building_Bed`: Variable `BedQuality = 0.3`, Mesh (Fell-Rolle aus MGE oder Free Fantasy Weapon Sample Pack Prop), `DT_BuildingObjects`-Zeile `Ash_Bedroll` (`MaxDurability 100`, kein Upgrade), Rezept `Ash_Recipe_Bedroll` (2 Fell + 4 Leinen). Aufnehmen: ESRPG „Remove“ liefert das Item zurück (Spalte `RepairBlueprint`/Rückgabe prüfen; sonst `OnRemoved` → `AddItem Item_AshBedroll`). `BP_Building_Bed` bekommt in `BP_AshBedroll` keine Respawn-Bindung (Funktion `BPI_RespawnPoint` in der Kindklasse leer überschreiben).
- [ ] **Schritt 6: Test** (S7even) — `docs/tests/week-05-checkliste.md`: Start nur mit Fackel; Fichte/Eiche geben verschiedene Hölzer; Kupfer abbaubar; 3 Kräuter + Beeren sammelbar; Werkbank/Lagerfeuer/Mörser: je 3 Rezepte probiert; Kleidung anlegbar; Schlafrolle bauen, schlafen, aufnehmen; Hunger/Durst sinken und füllen; alles im Koop.
- [ ] **Schritt 7: Commit und Tag `week-05`** (Export vorher).

**Abnahme:** Checkliste Woche 5 komplett.

---

## Paket 6

### Task 6: Wettermanager, Temperatur, Müdigkeit, Schlafen überspringt Zeit, Lagerfeuer

**Files:**
- Create (Editor): `/Game/Ash/Core/BP_AshGameState` (Kind von `BP_GameState_Base`), `/Game/Ash/Systems/Weather/{BP_AshWeatherManager, DT_AshWeather, E_AshWeatherState, E_AshSeason}`, `/Game/Ash/Systems/Survival/{AC_AshTemperature, BPI_AshHeatSource, BFL_AshTemperature, DT_AshTemperature, AC_AshFatigue, BP_AshStatusEffect_Cold, BP_AshStatusEffect_Freezing, BP_AshStatusEffect_Exhausted}`, `/Game/Ash/Items/BP_AshCampfire` (Kind von `BP_Building_Campfire`), `/Game/Ash/UI/WBP_AshThermometer`, `/Game/Ash/Dev/Tests/{L_AshTests, FT_AshTemperature, FT_AshWeather}`
- Modify: `BP_AshPlayerCharacter` (Komponenten anhängen), `BP_GameMode_Game` GameState-Klasse → `BP_AshGameState` (ESRPG-Default-Wert → `esrpg-changes.md`; Alternative: Kind `BP_AshGameMode` in `Core/` und `GlobalDefaultGameMode` umstellen – bevorzugt, kein ESRPG-Eingriff), `DT_Attributes` (Zeile `Fatigue` → `esrpg-changes.md`), `DT_BuildingObjects` (Lagerfeuer-Zeile auf `BP_AshCampfire`)
- Create: `docs/tests/week-06-checkliste.md`

**Interfaces:**
- Consumes: MGE `BP_TimeOfDay` (Variablen per `list_variables`; erwartet ein Zeitwert 0–24 und ein Update), `BFL_AshItems.GetInsulation` (Task 5), ESRPG-Status-Effekt-Basis, Bett-Interaktion in `BP_Building_Bed` (Funktion per `list_functions`, die die Schlaf-Montage startet).
- Produces: `BP_AshWeatherManager` (repliziert, `BPI_SaveData`): `TimeOfDay (float 0–24, rep)`, `DayCount (int, rep)`, `Season (E_AshSeason, rep)`, `WeatherState (E_AshWeatherState {Clear, Rain, Fog}, rep)`; Funktionen `GetTimeOfDay() → float`, `GetWeatherState() → E_AshWeatherState`, `GetTemperatureModifier() → float` (Clear 0, Fog −3, Rain −6; nachts 22–6 Uhr zusätzlich −8), `GetSeason()`, `GetGrowthFactor() → float` (Herbst 0,7), `SkipToMorning()` (Server: `TimeOfDay = 6`, `DayCount += 1`), Dispatcher `OnHourPassed(Hour)`. Zugriff über `BFL_AshWorld.GetWeatherManager(WorldContext) → BP_AshWeatherManager` (kann `null` sein).
- `AC_AshTemperature` (repliziert, Server-Tick 1 s): `BodyTemperature (float, RepNotify)`, Dispatcher `OnTemperatureStateChanged(State: Normal|Cold|Freezing)`; `BFL_AshTemperature.CalcBodyTemperature(BaseTemp, WeatherMod, HeatFromSources, Insulation, bSheltered) → float`.
- `BPI_AshHeatSource`: `GetHeatRadius() → float`, `GetHeatStrength() → float`, `IsBurning() → bool`.
- `AC_AshFatigue` (repliziert): `Fatigue (float 0–100, RepNotify)`, `+4 pro Spielstunde` (über `OnHourPassed`), Schlaf: `−(30 × BedQuality) pro übersprungener Stunde`; > 80 → `BP_AshStatusEffect_Exhausted` (Ausdauer-Maximum −30 %).
- `BP_AshGameState`: `SleepingPlayers (Set<PlayerState>)`, `RegisterSleeping(PlayerState, bSleeping)` (Server); wenn alle verbundenen PlayerStates schlafen → `WeatherManager.SkipToMorning()` und `AC_AshFatigue.OnSlept(Hours)` bei allen.

- [ ] **Schritt 1: Enums, Tabellen, GameState** (Claude) — `E_AshWeatherState`, `E_AshSeason {Spring, Summer, Autumn, Winter}`; `DT_AshWeather` (Struct `S_AshWeather {State, Weight_Autumn, TempMod, FogDensity, RainIntensity, MinMinutes, MaxMinutes}`): Clear 0,6/0/0,02/0/20/60; Fog 0,2/−3/0,12/0/10/25; Rain 0,2/−6/0,05/1/10/30. `DT_AshTemperature` (`S_AshTemperatureSettings {ColdBelow 30, FreezingBelow 15, FreezingDamagePerSec 1, BaseTempAutumnDay 12, BaseTempAutumnNight 4}`). `BP_AshGameMode` (Kind von `BP_GameMode_Game`) mit `GameStateClass = BP_AshGameState`; `DefaultEngine.ini` `GlobalDefaultGameMode` → `BP_AshGameMode`; `setup_valley.py` erneut für den Karten-Override.
- [ ] **Schritt 2: `BP_AshWeatherManager`** (Claude, DSL) — vom `BP_AshGameState` auf dem Server gespawnt (`BeginPlay`, `HasAuthority`), Variablen wie oben; Tick (Server, 1 s): `TimeOfDay += DeltaSeconds × (24 / DayLengthMinutes×60)` mit `DayLengthMinutes = 40`; bei Stundenwechsel `OnHourPassed`; Wetterwechsel: nach Ablauf der aktuellen Dauer neuen Zustand gewichtet aus `DT_AshWeather` ziehen. `RepNotify_TimeOfDay` und `RepNotify_WeatherState` auf allen Clients: MGE `BP_TimeOfDay` setzen (Variable/Funktion aus `list_variables`/`list_functions` des MGE-Blueprints; erwartet etwa `TimeOfDay`/`SetTime`), Height-Fog-Dichte, Regen-Niagara (`NS_Rain` aus ProceduralBiomes, Fab 5.8 ✅, am Spieler-Pawn angehängt) ein/aus. `BPI_AshSaveData`: `TimeOfDay`, `DayCount`, `WeatherState` werden über ESRPG-`BPI_SaveData` gespeichert (Funktionen `SaveData_BPI`/`LoadData_BPI` per `list_functions` auf einem ESRPG-Save-Actor, z. B. `BP_Building_Campfire`, abschreiben).
- [ ] **Schritt 3: `BFL_AshTemperature` + `AC_AshTemperature`** (Claude, DSL) — Formel `clamp(50 + (Base + Weather − 15) × 1,5 + Heat + Insulation × 0,5 + (Sheltered ? 10 : 0), 0, 100)`. Komponente: Server-Timer 1 s: `Base` = Tag/Nacht aus `DT_AshTemperature` (Wettermanager: nachts 22–6 Uhr Nachtwert), `Weather` = `GetTemperatureModifier()` oder 0 ohne Manager (+ Log-Warnung, Review-Focus 3), `Heat` = Summe über `BPI_AshHeatSource`-Actors in Radius (`SphereOverlapActors`, Stärke × (1 − Distanz/Radius), nur `IsBurning`), `Insulation` = `BFL_AshItems.GetInsulation`, `Sheltered` = LineTrace nach oben 400 cm trifft etwas. Zustandswechsel → Status-Effekte `Cold`/`Freezing` (Kinder von `BP_StatusEffect_OverrideSpeed` bzw. `BP_StatusEffect_TickDamage`, Werte aus der Tabelle) über ESRPG-Ability-System anwenden (Funktion per `list_functions BP_AbilitySystemComponent`, erwartet `AddStatusEffect`/`RemoveStatusEffect`).
- [ ] **Schritt 4: HUD** (Claude) — `WBP_AshThermometer` (Zahl + Icon, blau < 30, rot < 15) an `UI_HUD` nur über `BP_AshPlayerCharacter` (Widget wird vom Charakter erzeugt und ins HUD-Overlay eingehängt, kein Eingriff in `UI_HUD`).
- [ ] **Schritt 5: Müdigkeit** (Claude, DSL) — `DT_Attributes` Zeile `Fatigue` (Min 0, Max 100, keine Regeneration) oder eigene Variable in `AC_AshFatigue` (Entscheidung nach `get_schema DT_Attributes`: Zeile bevorzugt, wenn die UI-Anzeige gratis ist). `OnHourPassed` → +4; Bett-Interaktion: `BP_Building_Bed`-Schlaffunktion in `BP_AshPlayerCharacter` abfangen (Kind-Override der Interaktion, wenn sie am Charakter liegt; sonst `BP_AshBed` als Kind von `BP_Building_Bed` und Bauteil-Zeile umbiegen) → `BP_AshGameState.RegisterSleeping(true)`; Aufstehen → `false`.
- [ ] **Schritt 6: Lagerfeuer** (Claude, DSL) — `BP_AshCampfire`: implementiert `BPI_AshHeatSource` (`Radius 600`, `Stärke 25`, `IsBurning` = ESRPG-`BP_FuelGeneratorComponent` aktiv); Timer 10 s: `WeatherState == Rain` und nicht überdacht (Trace nach oben) → Feuer aus (Fuel-Komponente stoppen, Funktion per `list_functions`). `DT_BuildingObjects` Lagerfeuer-Zeile → `BP_AshCampfire`; Fackel (`BP_UsableItem_Torch` o. ä.) bekommt in Teil 2 ebenfalls das Interface (Radius 150, Stärke 8) – hier nur Lagerfeuer.
- [ ] **Schritt 7: Tests** (Claude) — `L_AshTests` (leere Karte ohne Wettermanager) mit `FT_AshTemperature`: `CalcBodyTemperature(15,0,0,0,false) == 50`, `(-10,0,0,0,false) == 12.5`, `(-10,0,25,20,true) == 57.5`; zusätzlich: `AC_AshTemperature` an einem Test-Pawn ohne Manager → nach 2 s `BodyTemperature == 50` und Log enthält `Ash: no weather manager` (Review-Focus 3). `FT_AshWeather` (Karte mit Manager, `DayLengthMinutes = 1`): nach `SkipToMorning()` ist `TimeOfDay == 6` und `DayCount` um 1 höher; `GetTemperatureModifier()` bei `WeatherState = Rain` und `TimeOfDay = 23` == −14. `AutomationTestToolset.RunTests` Filter `Ash.` → grün.
- [ ] **Schritt 8: Test im Spiel** (S7even, Review-Focus 5) — `docs/tests/week-06-checkliste.md`: Tag/Nacht läuft (40 min), Nebel und Regen kommen; nachts sinkt die Temperatur, am Lagerfeuer steigt sie, Regen löscht das Feuer im Freien, unter Dach nicht; Kleidung wärmt; Müdigkeit steigt, Schlafen senkt sie; beide im Bett → Morgen; **Client verlässt die Session, Host allein im Bett → Morgen**; Speichern/Laden behält Uhrzeit und Tag; Koop synchron (beide sehen Regen gleichzeitig).
- [ ] **Schritt 9: Commit und Tag `week-06`** (Export vorher).

**Abnahme:** Tests grün; Checkliste Woche 6 komplett.

---

## Paket 7

### Task 7: Kampf – Dodge, Parry, Ausdauer, Tuning, 4 Waffen, Banditen und Wolf, Grab-Regel

> **Übernommen aus Test Woche 3 (30.09., Befund f3):** In der Ich-Sicht sieht man Fackel/Axt/Spitzhacke kaum – die rechte Hand liegt 60° seitlich und 60° unter der Blickrichtung (ESRPG-Animationen sind für die Schulter-Sicht gemacht). Hier mitlösen: Halte-Pose für die Ich-Sicht (Two-Bone-IK auf `hand_r` in `ABP_Jess_MH`, Ziel im Raum des Kopf-Knochens, nur lokal, nur mit Einhand-Gegenstand, während Schlag-Montagen aus), vorher 2–3 Hand-Positionen als Bildvergleich. Ebenfalls hier prüfen: Körper-Gleichlauf der Ich-Sicht auf dem Server (Ledger Task 3, zurückgestellt). Details: `docs/tests/week-03-checkliste.md` Befund 5.

**Files:**
- Create (Editor): `/Game/Ash/Systems/Combat/{AC_AshDodge, ANS_AshParryWindow, DT_AshCombatTuning, BP_AshStatusEffect_Staggered, AM_AshDodge_{F,B,L,R}}`, `/Game/Ash/Items/Weapons/{BP_AshWeapon_SwordShield, BP_AshWeapon_Axe, BP_AshWeapon_Spear, BP_AshWeapon_Bow}` (Kinder der ESRPG-Waffen-Items) + Tabellenzeilen, `/Game/Ash/Characters/Enemies/{BP_AshEnemy_Bandit_Melee, BP_AshEnemy_Bandit_Archer, BP_AshEnemy_Bandit_Leader, BP_AshEnemy_Wolf}`, `/Game/Ash/World/Regions/BP_AshSpawnPoint` (Kind von `BP_SpawnPoint`), `/Game/Ash/Dev/Tests/{FT_AshDodge, FT_AshParry}`
- Modify: `BP_AshPlayerCharacter` (Dodge-Input, Komponenten, Tod-Override), `DefaultInput.ini` (`AshDodge` = Left Alt), `DT_Attributes` Presets `Ash_Bandit_*`, `Ash_Wolf`, `DT_Relationships` (Fraktion `Ash_Bandits`), `DT_SpawnSettings`, `DT_LootLists` (ESRPG → `esrpg-changes.md`); `BP_DamageSystemComponent` **nur wenn nötig** (Dodge-Unverwundbarkeit; bevorzugt in `BP_AshPlayerCharacter` über die Schadens-Eingangsfunktion abfangen)
- Create: `docs/tests/week-08-checkliste.md`

**Interfaces:**
- Consumes: ESRPG-Kampf (`BP_DamageSystemComponent`, Angriffs-Montagen `A_Jess_Combat_*`, Block-Montagen), Ability-Cost-Pipeline (`AbilitySystem.Cost.*`-Tags), `BT_Human`, `BT_Base` mit Subtree Melee, Loot-Listen, `BP_AshCarcass` (Task 5), Wettermanager (Task 6) für Spawn-Bedingungen.
- Produces: `AC_AshDodge`: `TryDodge(Direction: Vector2D) → bool` (Server-RPC; `false` bei Ausdauer < 20, Abklingzeit < 0,8 s oder laufender Angriffs-Montage), `bInvulnerable (bool, rep)` 0,3 s, Dispatcher `OnDodged`. `ANS_AshParryWindow`: setzt `bParrying` am Charakter für die Notify-Dauer (0,2 s ab Block-Beginn); Treffer während `bParrying` → Angreifer erhält `BP_AshStatusEffect_Staggered` (1,5 s, keine Aktion), kein Schaden. `DT_AshCombatTuning` (`S_AshCombatTuning {PlayerMaxHealth 100, StaminaCostLight 15, StaminaCostHeavy 30, StaminaCostBlock 10, StaminaCostDodge 20, StaminaRegenDelay 1.0, BanditDamage 30, LeaderDamage 40, WolfDamage 20, BanditHealth 120, LeaderHealth 250, WolfHealth 80}`). `BP_AshSpawnPoint`: `ActiveFromHour`, `ActiveToHour`, `MinDayCount` – spawnt nur, wenn die Uhrzeit des Wettermanagers im Fenster liegt. Grab-Regel: Tod droppt nur Inventar/Hotbar, Ausrüstung bleibt.

- [ ] **Schritt 1: Tuning-Tabelle und Ausdauerkosten** (Claude) — `DT_AshCombatTuning` (eine Zeile `Default`), `BFL_AshCombat.GetTuning()`. Ausdauerkosten: Angriffs-Abilities in `DT_Abilities` per `get_rows` lesen (Kosten-Feld, Tag `AbilitySystem.Cost.Energy` oder Äquivalent) und für Spieler-Angriffe auf `StaminaCostLight/Heavy` setzen, Block auf `StaminaCostBlock` (ESRPG-Tabelle → `esrpg-changes.md`). Regenerations-Pause: `DT_Attributes` `EnergyRegeneration` bleibt, Pause über `AC_AshDodge`/Angriff: `SetEnergyRegenPaused`-Äquivalent per `list_functions BP_AttributesComponent` – falls es das nicht gibt, Attribut-Regeneration 1 s nach jeder Aktion über eine kleine Timer-Logik in `BP_AshPlayerCharacter` unterdrücken (Regeneration-Wert temporär 0 setzen).
- [ ] **Schritt 2: `AC_AshDodge`** (Claude, DSL) — Input `AshDodge` (Left Alt) + Bewegungsrichtung → `TryDodge` (Server-RPC): Prüfungen wie in der Schnittstelle (Angriffs-Montage: `IsAnyMontagePlaying` auf der Angriffs-Slot-Gruppe bzw. ESRPG-Variable `IsAttacking` per `list_variables`); Ausdauer −20 über ESRPG-Attribut-Funktion; Montage `AM_AshDodge_{F,B,L,R}` (Close Combat Animset, retargetet auf MetaHuman mit `RTG_Jess_To_MH` bzw. UE5-Retargeter, in `Animations/Retargeted/`); `bInvulnerable = true` für 0,3 s (repliziert). Schaden ignorieren: Eingangsfunktion in `BP_AshPlayerCharacter` (die ESRPG-Schadensfunktion, die `BP_DamageSystemComponent` aufruft; per `read_graph_dsl` auf `BP_Character_Player` finden) überschreiben: wenn `bInvulnerable` → return.
- [ ] **Schritt 3: `FT_AshDodge`** (Claude, Review-Focus 4) — Test-Pawn mit `AC_AshDodge`: Ausdauer 10 → `TryDodge` = `false`; Ausdauer 100 → `true`, `bInvulnerable` nach 0,1 s `true`, nach 0,4 s `false`, Ausdauer 80; sofortiger zweiter `TryDodge` (innerhalb 0,8 s) → `false`, Ausdauer unverändert; Angriffs-Montage spielt → `false`.
- [ ] **Schritt 4: Parry** (Claude, DSL) — `ANS_AshParryWindow` (AnimNotifyState) in den Block-Montagen (Kopien `AM_AshBlock_*` in `Animations/`, damit ESRPG-Montagen unverändert bleiben; `DT_AshAnimations_Player` auf die Kopien zeigen lassen): `NotifyBegin` → `bParrying = true` am Charakter, `NotifyEnd` → `false`. In der Schadens-Eingangsfunktion (Schritt 2): wenn `bParrying` und Angreifer im 90°-Frontkegel → Angreifer `BP_AshStatusEffect_Staggered` (Kind von `BP_StatusEffect_ChangeState`, 1,5 s, Montage `A_Jess_Combat_OH_Hit_02` als Taumeln), Sound, kein Schaden. `FT_AshParry`: Angreifer-Dummy trifft während `bParrying` → Leben unverändert, Dummy hat Effekt `Staggered`; außerhalb des Fensters → Leben −30.
- [ ] **Schritt 5: Waffen** (Claude + S7even) — Vier Item-Zeilen in `DT_Items`/`DT_UsableItems` (Kopien der ESRPG-Zeilen Einhand-Schwert, Zweihand-Axt, Speer, Bogen; Namen `Ash_Weapon_SwordShield`, `Ash_Weapon_Axe`, `Ash_Weapon_Spear`, `Ash_Weapon_Bow`), Meshes aus Free Fantasy Weapon Sample Pack (S7even lädt es aus Fab, 5.8 ✅) bzw. Third Person Archery (Bogen). Schwert & Schild: Waffen-Blueprint `BP_AshWeapon_SwordShield` (Kind der ESRPG-Einhand-Waffe) mit zusätzlichem Schild-Mesh am Socket `hand_l` (Socket am MetaHuman anlegen), Block-Montagen mit Schild (Close Combat Animset „Sword & Shield“-Block falls enthalten, sonst ESRPG-Block). Rezepte in `DT_Blueprints` (Werkbank: Holz/Kupfer/Leder), Banditen-Loot-Listen `Ash_Bandit_*`.
- [ ] **Schritt 6: Gegner** (Claude, MCP) — `BP_AshEnemy_Bandit_Melee/Archer` als Kinder von `BP_Character_Human_Melee/Archer`, `Leader` als Kind von `Human_Melee` mit `LeaderHealth/LeaderDamage`; Meshes: Fantasy Characters Pack (S7even lädt aus Fab) oder MetaHuman-NPC mit ROG-Robes; Attribut-Presets `Ash_Bandit`, `Ash_Bandit_Leader`, `Ash_Wolf` in `DT_AttributesPresets`; Fraktion `Ash_Bandits` in `DT_Relationships` (Feind: Player; Freund: Ash_Bandits) und `Ash_Wildlife` (Wolf; Feind: Player, Ash_Bandits). `BP_AshEnemy_Wolf` als Kind des ESRPG-Tier-Charakters mit `BT_Base`-Subtree Melee (Basis: `BP_Character_Rat`-Aufbau per `list_variables`; Mesh + Animationen aus Animal Variety Pack, 5.5 → S7even migriert über Zwischenprojekt), Tod → `BP_AshCarcass` (Task 5) statt Loot-Bag (Tod-Funktion per `list_functions` ermitteln, in der Kindklasse überschreiben). `BP_AshSpawnPoint`: Wölfe `ActiveFromHour 21`, `ActiveToHour 5`, Anzahl 2; Banditenlager 3 Melee + 2 Archer + 1 Leader (immer). S7even setzt Spawner im Tal (Lager am Waldrand, Wölfe im Wald), Claude `is_spatially_loaded=false`.
- [ ] **Schritt 7: Grab-Regel** (Claude, DSL) — Tod-/Drop-Funktion des Spielers per `read_graph_dsl BP_Character_Player` finden (die, die `BP_LootContainer` mit dem Inventar spawnt); in `BP_AshPlayerCharacter` überschreiben: nur Container- und Hotbar-Items übergeben, Equipment-Slots auslassen.
- [ ] **Schritt 8: Test im Spiel** (S7even) — `docs/tests/week-08-checkliste.md`: Dodge rollt, Treffer während der Rolle tun nichts; Parry im richtigen Moment lässt den Banditen taumeln; Ausdauer begrenzt Angriffsketten; Bandit stirbt nach 5–6 Treffern, Spieler ebenso; vier Waffen herstellbar und benutzbar; Banditenlager (6) zu zweit schaffbar; Wölfe nur nachts, zu zweit; Wolf zerlegbar nur mit Messer; Tod hinterlässt Grab mit Inventar, Ausrüstung bleibt; im Koop keine Doppelgänger/Teleports; Tests `Ash.` grün.
- [ ] **Schritt 9: Commit und Tag `week-08`** (Export vorher; Einträge in `esrpg-changes.md`).

**Abnahme:** Checkliste Woche 8 komplett; `FT_AshDodge`, `FT_AshParry` grün.

---

## Paket 8

### Task 8: Bauen, Speicher-Sperre, Koop-Laden, Zwischenstand „Spielschleife“

**Files:**
- Create (Editor): `/Game/Ash/Items/Building/{SM_Ash_Wood_*}` (Duplikate der ESRPG-Holz-Meshes mit Megascans-Materialien) oder Material-Instanzen `MI_Ash_Wood_*` unter `/Game/Ash/Shared/Materials/`, Bauteil-Zeilen `Ash_Wood_{Foundation,Wall,Door,Roof,Stairs,Fence}` in `DT_BuildingObjects`/`DT_BuildingLists`, `BP_AshBlockZone_Village` (Instanz von `BP_BlockBuildingZone_Box` in der Karte), `/Game/Ash/Core/BFL_AshSave` (`CanSaveHere(Character) → bool`)
- Modify: `BP_AshPlayerCharacter` (Speicher-Sperre), ESRPG `UI_PauseMenu`/`UI_SaveGameMenu`-Aufruf und Koop-Laden (`LoadGame_BPI IsMultiplayer`) – **Eingriffe in ESRPG-Widgets nur über `esrpg-changes.md`**, bevorzugt Kind-Widgets `WBP_AshPauseMenu` mit Umbiegen der HUD-Referenz in `BP_AshPlayerCharacter`
- Create: `docs/tests/slice-loop-checkliste.md`

**Interfaces:**
- Consumes: ESRPG-Bausystem, `BP_Building_Chest`, `BP_Building_Bed`, `BP_AshBedroll`, `BP_AshCampfire`, Speichersystem (`BP_SaveLibrary`, `BP_GameSave_Session`), Session-Info (`BP_GameInstance.IsMultiplayer` o. ä. per `list_variables`).
- Produces: sechs Holz-Bauteile mit realistischer Optik; Dorf als Bau-Sperrzone; manuelles Speichern nur wenn `CanSaveHere` (Spieler innerhalb 300 cm eines eigenen Betts/Schlafrolle oder innerhalb der Dorf-Zone); Koop-Laden aus dem Pausemenü (Host lädt, Clients bleiben verbunden).

- [ ] **Schritt 1: Bauteil-Optik** (S7even + Claude) — S7even wählt Megascans-Holz-Materialien aus dem MGE-Bestand (Claude listet `find_assets folder:/Game/Vendor/MedievalGameEnvironment/Megascans name:Wood`); Claude dupliziert die sechs ESRPG-Holz-Meshes nach `/Game/Ash/Items/Building/` (`AssetTools.duplicate`), weist Material-Instanzen zu (Python `set_material`), legt `DT_BuildingObjects`-Zeilen `Ash_Wood_*` als Kopien der ESRPG-Zeilen mit neuen Meshes an, `DT_BuildingLists` Kategorie `Ash_Wood`; Rezepte in `DT_Blueprints` (Holz Fichte). ESRPG-Bauteile bleiben unverändert (nur ausgeblendet über die Liste).
- [ ] **Schritt 2: Sperrzone** (Claude, Python) — `BP_BlockBuildingZone_Box` um das Dorf spawnen (Box-Ausdehnung nach Sichtprüfung mit S7even), Label `BP_AshBlockZone_Village`, `is_spatially_loaded=false`.
- [ ] **Schritt 3: Speicher-Sperre** (Claude, DSL) — `BFL_AshSave.CanSaveHere(Character)`: `SphereOverlapActors` 300 cm nach `BP_Building_Bed`/`BP_AshBedroll` mit Besitz = Spieler (ESRPG `BPI_Ownership`), oder Position in `BP_AshBlockZone_Village`. Pausemenü: Funktion, die `UI_SaveGameMenu` öffnet, per `read_graph_dsl UI_PauseMenu` finden; in `WBP_AshPauseMenu` (Kind) überschreiben: `CanSaveHere` false → Knopf deaktiviert + Tooltip `ST_Ash_UI:SaveOnlyAtBed`. HUD-Referenz auf das Pausemenü in `BP_AshPlayerCharacter` (bzw. `BP_HUD_Game`-Kind `BP_AshHUD` in `Core/`) umbiegen.
- [ ] **Schritt 4: Koop-Laden** (Claude, DSL) — Befund Woche 1: `LoadGame_BPI` wird mit `IsMultiplayer=false` aufgerufen → Clients fliegen raus. `read_graph_dsl` auf `UI_LoadGameMenu`/`UI_PauseMenu` (Aufruf von `LoadGame_BPI`): Parameter aus `BP_GameInstance`-Session-Zustand setzen (`IsMultiplayer = true`, wenn eine Session läuft; Variable per `list_variables BP_GameInstance`, erwartet `IsMultiplayer`/`SessionName`). Änderung in `WBP_AshPauseMenu`/`WBP_AshLoadGameMenu` (Kinder), nicht im Original. Falls das Laden im Koop dann Clients trotzdem trennt (ESRPG lädt per `OpenLevel`): Rückfall Spec §7 – Host lädt, Clients treten neu bei; dann Hinweis-Text im Menü.
- [ ] **Schritt 5: `LoadData_BPI`-Meldungen** (Claude) — Befund Woche 1 (`Issue in the LoadData_BPI … BP_SpawnPoint_C`): `read_graph_dsl BP_SpawnPoint LoadData_BPI` → Ursache (vermutlich fehlende Zeile beim Laden gespawnter Actors); wenn harmlos, in `docs/tests/slice-loop-checkliste.md` als bekannt vermerken; wenn Daten verloren gehen, in `BP_AshSpawnPoint` beheben.
- [ ] **Schritt 6: Zwischenstand „Spielschleife“** (S7even + 1 Freund oder 2 Fenster, 20 Minuten) — `docs/tests/slice-loop-checkliste.md`:

```markdown
# Zwischenstand „Spielschleife“ (Koop, 20 Minuten)
- [ ] Start nur mit Fackel, MetaHuman, V wechselt die Sicht
- [ ] Holz/Stein/Kräuter sammeln → Werkbank → Steinaxt, Speer, Bogen
- [ ] Lagerfeuer, Kleidung → Nacht überstehen (Temperatur sichtbar), Regen löscht Feuer im Freien
- [ ] Wölfe nachts, Wolf zerlegen mit Messer; Banditenlager zu zweit
- [ ] Dodge/Parry/Ausdauer fühlbar; 5–6 Treffer bis zum Tod
- [ ] Sterben → Grab (Inventar), Ausrüstung bleibt → Respawn im Bett
- [ ] Hütte aus 6 Ash_Wood-Teilen, Kiste, Bett; im Dorf nicht baubar
- [ ] Speichern nur am Bett/Schlafrolle/Dorf; Laden im Koop ohne Verbindungsabbruch
- [ ] Müdigkeit → beide schlafen → Morgen
- [ ] Alle Blueprints kompilieren (warnings_as_errors), Tests `Ash.` grün, Log ohne rote Fehler, ≥ 60 FPS
```

- [ ] **Schritt 7: Commit und Tags `week-09`, `slice-loop`** (Export vorher).

**Abnahme:** Checkliste „Spielschleife“ komplett mit Host und Client.

---

## Self-Review (Ergebnis)

- **Spec-Abdeckung (Pakete 1–8):** §3.1 Content-Struktur/Umzug → Task 1; §3.3 Bereinigungen → Task 1; §4.3 Charakter → Task 2; Kamera → Task 3; Spikes (Fertigkeiten, Data Layers, Dialog, ESRPG-Fassung) → Task 4; §4.2 Überleben (Temperatur, Müdigkeit, Camping, Härte über Status-Effekte) → Task 5/6; Wetter/Tag/Nacht/Jahreszeit-Variable/Zeit überspringen → Task 6; Kampf (Dodge, Parry, Ausdauer, Tuning, Waffen, Schild-Kompromiss) → Task 7; §4.4 Gegner Banditen/Wolf, Spawn nach Tageszeit, Zerlegen → Task 5/7; Bauen, Sperrzone, Grab-Regel, Speicher-Sperre, Koop-Laden → Task 7/8; Zwischenstand → Task 8. Nicht in Teil 1 (Teil 2): Weltzustand, Siegel, Mana-Sicht, Fertigkeiten-Umsetzung, Ruine/General, Questkette, Politur, Freundes-Test.
- **Platzhalter:** Keine „TBD“. Schritte, die ESRPG-Signaturen brauchen, nennen Asset, Werkzeug und Erwartung (etablierte Arbeitsweise).
- **Typ-Konsistenz:** `BFL_AshItems.GetInsulation` (Task 5 → 6); `BPI_AshHeatSource.{GetHeatRadius,GetHeatStrength,IsBurning}` (Task 6); `BP_AshWeatherManager.{GetTimeOfDay,GetWeatherState,GetTemperatureModifier,SkipToMorning,OnHourPassed}` (Task 6 → 7 Spawn-Fenster); `BP_AshCarcass.RequiredToolTag` (Task 5 → 7); `AC_AshDodge.TryDodge/bInvulnerable` (Task 7); `BFL_AshSave.CanSaveHere` (Task 8); `BP_AshGameState.RegisterSleeping` (Task 6).
- **Review Focus:** 1/2 → Task 1 Schritt 3; 3 → Task 6 Schritt 7; 4 → Task 7 Schritt 3; 5 → Task 6 Schritt 8.
- **Entscheidungsnummern:** 0001 WP (vorhanden), 0002 Fertigkeiten, 0003 Vendor-Rückfall, 0004 Charakter-Rückfall, 0005 Data Layers, 0006 Dialog-Bedingungen, 0007 ESRPG-Version.
