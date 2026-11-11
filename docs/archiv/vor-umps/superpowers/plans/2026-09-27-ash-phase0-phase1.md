# Ash Vertical Slice: Umsetzungsplan Phase 0 und Phase 1 (Woche 1–6)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Aus der Easy-Survival-RPG-V5-Kopie wird das Projekt „Ash“ mit Git LFS, aufgeräumtem Inhalt, geprüfter World-Partition-Strategie, dem Quixel-Tal als Karte und den drei Kernsystemen Überleben, Kampf und Bauen im lokalen Koop.

**Architecture:** Ash ist ein reines Blueprint-Projekt auf ESRPG-Basis. Claude arbeitet über Epics Unreal MCP (Blueprint-DSL, DataTable-, Asset- und Editor-Werkzeuge) und über Python Remote Execution für alles, was die MCP-Werkzeuge nicht abdecken. Neue Logik liegt unter `Content/Ash/` mit Präfix `Ash`; ESRPG-Inhalte werden erweitert, nicht umgebaut. S7even übernimmt Editor-Arbeit, die Klicks oder Augen braucht (Migration aus Fab, Level-Gestaltung, MetaHuman, Spielen).

**Tech Stack:** Unreal Engine 5.8.3 (Blueprints, World Partition, Enhanced Input, OnlineSubsystemSteam), Epic Unreal MCP + All Toolsets, Python 3.11 (Engine-Python, `remote_execution.py`), Git + Git LFS, GitHub (privates Repo `S7even86/Ash`).

**Spec:** `docs/archiv/vor-umps/superpowers/specs/2026-09-27-ash-vertical-slice-design.md`

## Global Constraints

- Engine: Unreal Engine **5.8.3** unter `G:\Unreal Engine\UE_5.8`; Editor-Sprache **Englisch** (`[Internationalization] Language=en`), sonst liefert die Blueprint-DSL leeren Text.
- Projekt: `G:\Game\Ash\Ash.uproject`, Kopie von `E:\Unreal Projekte Clean\EasySurvivalRPGV5`. Neue Inhalte nur unter `Content/Ash/`; `Content/EasySurvivalRPG/` bleibt unverändert, wo möglich.
- Content-Ordner: Die Struktur unter `Content/` legt S7even fest (Vorschlag `docs/proposals/2026-09-28-content-struktur.md`). Bis dahin keine neuen Content-Ordner ohne Rückfrage. Nicht-Asset-Dateien (CSV, JSON, Notizen, Skripte) liegen nie unter `Content/`, sondern in `Tools/` oder `docs/`.
- Blueprints, kein C++ (Visual Studio ist nicht installiert). C++ nur nach dokumentierter Entscheidung in `docs/decisions/`.
- Präfixe: neue Blueprints `BP_Ash*`, Komponenten `AC_Ash*`, Interfaces `BPI_Ash*`, Funktionsbibliotheken `BFL_Ash*`, DataTables `DT_Ash*`, StringTables `ST_Ash_*`, Karten `L_Ash*`. Log-Präfix `Ash:`.
- Assets: nur Inhalte aus der eigenen Epic/Fab-Bibliothek (`docs/fab-library/owned-titles_2026-09-27.csv`) gehen ins Projekt; alles andere ist 🟡 Platzhalter und wird in `docs/reference/asset-inventory.md` als solcher geführt.
- Versionierung: Git LFS für Binärdateien; ein Commit pro Arbeitspaket; Wochenstand als Tag `week-NN`; nie `--dangerously-skip-permissions`.
- Koop-Regel: Ein Arbeitspaket ist erst fertig, wenn es mit Host und Client (PIE, 2 Spieler, Listen Server) lief.
- Vor jeder Claude-Sitzung: S7even speichert alles (Strg+Shift+S) und committet. Claude nennt vorab die Assets, die er anfasst.
- Steam-AppID bleibt `480` (Test) bis zum eigenen Steamworks-Konto.

## Review Focus

Diese Fälle deckt keine Aufgabe von allein ab; jede Zeile bekommt ihren Test in der genannten Aufgabe:

1. **Umbenennung bricht Konfigurations-Pfade:** Nach dem Umbenennen der `.uproject` müssen `GameDefaultMap`, `GlobalDefaultGameMode` und `GameInstanceClass` weiter auf ESRPG-Assets zeigen; erwartet: PIE startet mit `BP_GameMode_Game`, Log ohne „Failed to load“. → Task 1, Schritt 7.
2. **LFS-Lücken:** Binärtypen außerhalb der Muster (`.ubulk`, `.uexp`, `.upayload`, `.png`, `.wav`) landen als normale Git-Blobs und sprengen das Repo; erwartet: `git check-attr` meldet für jede Beispieldatei `filter: lfs`. → Task 2, Schritt 5.
3. **Verwaiste Tabellen-Referenzen:** Deaktivierte moderne Items werden noch in Loot-, Handels-, Startausrüstungs- oder Spawn-Tabellen referenziert; erwartet: PIE-Log ohne „Row … not found“/„Invalid row“, Startausrüstung ohne Schusswaffe. → Task 3, Schritt 6.
4. **Zwei Spieler, ein PlayerStart:** Bei 2 PIE-Spielern spawnt der zweite im ersten oder gar nicht; erwartet: beide Charaktere stehen frei, Log ohne „Couldn't spawn player“. → Task 4, Schritt 3 und Task 6, Schritt 5.
5. **World Partition speichert nur geladene Zellen:** Gebaute Teile außerhalb der Ladezone fehlen nach Laden; erwartet: Bauteile 300 m vom Spawn entfernt sind nach Speichern, Kartenwechsel und Laden wieder da. → Task 5, Schritt 6.

---

## Arbeitsweise mit den Werkzeugen (für jede Aufgabe)

**MCP-Aufrufe** laufen über `mcp__unreal-mcp__call_tool` mit `toolset_name`, `tool_name`, `arguments`. Objekte werden als `{"refPath": "<Pfad>"}` übergeben. Wichtige Toolsets (Namen exakt so):

| Toolset | Zweck | Wichtige Tools |
|---|---|---|
| `editor_toolset.toolsets.blueprint.BlueprintTools` | Blueprints | `create(folder_path, asset_name, asset_type)`, `add_variable(blueprint, name, type_name)`, `add_object_variable`, `add_struct_variable`, `set_variable_replication(blueprint, variable_name, replication)`, `add_function_graph(blueprint, graph_name)`, `add_function_param(graph, param_name, param_type, input_param)`, `write_graph_dsl(graph, code)`, `read_graph_dsl(graph)`, `get_graph_dsl_docs()`, `find_node_types(graph, type_id_filter, context_pins)`, `list_events(blueprint)`, `compile_blueprint(blueprint, warnings_as_errors)` |
| `editor_toolset.toolsets.data_table.DataTableTools` | Tabellen | `list_rows(data_table)`, `get_schema(data_table)`, `get_rows(data_table, row_names)`, `set_rows(data_table, values)`, `add_rows`, `remove_rows`, `create(folder_path, asset_name, schema)`, `import_file(folder_path, asset_name, source_file, schema)`, `search_row_structs(struct_name)` |
| `editor_toolset.toolsets.asset.AssetTools` | Assets/Dateien | `find_assets(folder_path, name, asset_type?, recursive)`, `exists(path)`, `duplicate(path, new_path)`, `move`, `delete`, `save_assets(asset_paths)` (leere Liste = alles), `write_file`, `read_file`, `create_folder(path)`, `get_referencers(asset_path)` |
| `EditorToolset.EditorAppToolset` | Editor | `StartPIE(options{bSimulate, playMode, warmupSeconds})`, `StopPIE()`, `IsPIERunning()`, `CaptureViewport(...)`, `OpenEditorForAsset(assetPath)` |
| `EditorToolset.LogsToolset` | Log lesen | Tools per `describe_toolset` nachschlagen |
| `AutomationTestToolset.AutomationTestToolset` | Tests | `DiscoverTests`, `ListTests`, `RunTests`, `GetTestResults` |

**Python im Editor** (alles, was MCP nicht kann): Skript `G:\Game\Tools\ue_remote.py` (Task 1) schickt eine Python-Datei an den laufenden Editor. Aufruf:

```powershell
& "G:\Unreal Engine\UE_5.8\Engine\Binaries\ThirdParty\Python3\Win64\python.exe" G:\Game\Tools\ue_remote.py G:\Game\Tools\<skript>.py
```

**Bekannte ESRPG-Pfade** (im Editor bestätigt): Karten `/Game/EasySurvivalRPG/Maps/{Demo_Singleplayer, Demo_Multiplayer, Demo_Blank, Demo_Menu}`; Tabellen `/Game/EasySurvivalRPG/Blueprints/DataTables/{DT_Items, DT_CraftingLists, DT_LootLists, DT_TradeLists, DT_StartingEquipment, DT_SpawnSettings, DT_BuildingObjects, DT_BuildingLists, DT_Attributes, DT_Skills, DT_Abilities, DT_Dialogues, DT_UsableItems, DT_Projectiles}`; Spiel-Klassen `/Game/EasySurvivalRPG/Blueprints/Game/GameModes/BP_GameMode_Game`, `.../GameInstance/BP_GameInstance`, `.../GameStates/BP_GameState_Base`, `.../HUDs/BP_HUD_Game`; Spieler-Komponente `/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent`.

---

## Phase 0, Woche 1

### Task 1: Projekt „Ash“ anlegen und konfigurieren

**Files:**
- Create: `G:\Game\Ash\` (Kopie), `G:\Game\Ash\Ash.uproject`, `G:\Game\Ash\Config\DefaultEditorPerProjectUserSettings.ini`, `G:\Game\Tools\ue_remote.py`, `G:\Game\Tools\probe_project.py`
- Modify: `G:\Game\Ash\Config\DefaultGame.ini`, `G:\Game\Ash\Config\DefaultEngine.ini`, `G:\Game\.gitignore`

**Interfaces:**
- Produces: Projektpfad `G:\Game\Ash\Ash.uproject`; MCP-Server auf `http://127.0.0.1:8000/mcp`; Python-Fernzugriff über `Tools\ue_remote.py <skript.py>` (gibt Ausgabe des Skripts auf stdout aus, Exit-Code 1 bei Fehler).

- [ ] **Schritt 1: Saubere Kopie anlegen** (Claude, Editor geschlossen)

```powershell
robocopy "E:\Unreal Projekte Clean\EasySurvivalRPGV5" "G:\Game\Ash" /E /MT:16 /R:1 /W:1 /NFL /NDL /NJH /NP
Rename-Item "G:\Game\Ash\EasySurvivalRPGV5.uproject" "Ash.uproject"
```

Erwartet: `G:\Game\Ash` enthält `Ash.uproject`, `Config`, `Content` (0,88 GB). Robocopy-Exitcode 1 bedeutet „kopiert“.

- [ ] **Schritt 2: Projektdatei mit Plugins schreiben** (Claude)

Inhalt von `G:\Game\Ash\Ash.uproject`:

```json
{
	"FileVersion": 3,
	"EngineAssociation": "5.8",
	"Category": "",
	"Description": "Ash - Survival RPG",
	"Plugins": [
		{ "Name": "FMODStudio", "Enabled": false },
		{ "Name": "OnlineSubsystemSteam", "Enabled": true },
		{ "Name": "ModelContextProtocol", "Enabled": true },
		{ "Name": "AllToolsets", "Enabled": true },
		{ "Name": "PythonScriptPlugin", "Enabled": true },
		{ "Name": "Water", "Enabled": true },
		{ "Name": "PCG", "Enabled": true },
		{ "Name": "Landmass", "Enabled": true }
	]
}
```

MetaHuman-Plugins kommen erst in Task 7 dazu (sie ziehen RigLogic, HairStrands und LiveLink mit; vorher nicht nötig).

- [ ] **Schritt 3: Konfiguration ergänzen** (Claude)

An `G:\Game\Ash\Config\DefaultEngine.ini` anhängen:

```ini

[/Script/PythonScriptPlugin.PythonScriptPluginSettings]
bRemoteExecution=True
RemoteExecutionMulticastGroupEndpoint=239.0.0.1:6766
RemoteExecutionMulticastBindAddress=127.0.0.1

; Editor-Sprache Englisch: Epics Blueprint-DSL vergleicht englische Knoten-/Pin-Namen
[Internationalization]
Language=en
Locale=en
```

Neue Datei `G:\Game\Ash\Config\DefaultEditorPerProjectUserSettings.ini`:

```ini
[/Script/ModelContextProtocolEngine.ModelContextProtocolSettings]
bAutoStartServer=True
ServerPortNumber=8000
ServerUrlPath=/mcp
bEnableToolSearch=True
```

In `G:\Game\Ash\Config\DefaultGame.ini` im Abschnitt `[/Script/EngineSettings.GeneralProjectSettings]` die Zeile `ProjectName=...` durch `ProjectName=Ash` ersetzen (Abschnitt anlegen, falls er fehlt); `ProjectVersion=0.1.0` setzen.

- [ ] **Schritt 4: Fernzugriffs-Skript anlegen** (Claude)

`G:\Game\Tools\ue_remote.py`:

```python
"""Führt eine Python-Datei im laufenden Unreal Editor aus (Python Remote Execution).
Aufruf: <Engine-Python> ue_remote.py <skript.py> [--project Ash]
Exit-Code 0 bei Erfolg, 1 bei Fehler; die Ausgabe des Skripts wird durchgereicht."""
import sys, time, argparse
sys.path.insert(0, r"G:\Unreal Engine\UE_5.8\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as rex

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--project", default="Ash", help="Projektname des Ziel-Editors")
    ap.add_argument("--timeout", type=float, default=8.0)
    args = ap.parse_args()

    session = rex.RemoteExecution()
    session.start()
    deadline = time.time() + args.timeout
    node = None
    while time.time() < deadline and node is None:
        for n in session.remote_nodes:
            if n.get("project_name") == args.project:
                node = n
        time.sleep(0.2)
    if node is None:
        print(f"Ash: kein laufender Editor mit Projekt '{args.project}' gefunden", file=sys.stderr)
        session.stop()
        return 1
    session.open_command_connection(node["node_id"])
    try:
        result = session.run_command(args.script, exec_mode=rex.MODE_EXEC_FILE)
    finally:
        session.close_command_connection()
        session.stop()
    for entry in result.get("output", []):
        stream = sys.stderr if entry.get("type") in ("Error", "Warning") else sys.stdout
        print(entry.get("output", ""), file=stream, end="")
    if not result.get("success"):
        print(f"Ash: Skript fehlgeschlagen: {result.get('result')}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

`G:\Game\Tools\probe_project.py`:

```python
import unreal
print("ASH-PROBE project_dir=", unreal.Paths.project_dir())
print("ASH-PROBE engine=", unreal.SystemLibrary.get_engine_version())
print("ASH-PROBE editor_language=", unreal.Paths.project_config_dir())
```

- [ ] **Schritt 5: `.gitignore` erweitern** (Claude)

`G:\Game\.gitignore` vollständig:

```gitignore
# Unreal: generierte Ordner
Ash/Saved/
Ash/Intermediate/
Ash/DerivedDataCache/
Ash/Binaries/
Ash/.vs/
Ash/*.sln
Ash/*.VC.db
Ash/*.opensdf
Ash/*.sdf
Ash/.idea/

# Spike-Projekte (Kopien fremder Vorlagen, ohne LFS nicht versionieren)
Spike/

# Unlazy-Ledger und Hook-Zustand (lokal, nicht versionieren)
.unlazy/
.unlazy-hook-state.json
.claude/settings.local.json
```

- [ ] **Schritt 6: Projekt öffnen** (S7even)

Doppelklick auf `G:\Game\Ash\Ash.uproject`. Falls Windows fragt: Unreal Engine 5.8. Dialog „update project file?“ → Ja. Warten, bis Shader kompiliert sind. Editor-Oberfläche muss **englisch** sein.

- [ ] **Schritt 7: Verbindung und Konfiguration prüfen** (Claude)

MCP: `mcp__unreal-mcp__list_toolsets` → Liste enthält `editor_toolset.toolsets.blueprint.BlueprintTools`.
MCP: `AssetTools.exists` mit `{"path": "/Game/EasySurvivalRPG/Blueprints/Game/GameModes/BP_GameMode_Game"}` → `true`.
Python: `python.exe G:\Game\Tools\ue_remote.py G:\Game\Tools\probe_project.py` → Ausgabe enthält `ASH-PROBE project_dir= ../../../../../Game/Ash/` und `5.8.3`.
Review-Focus 1: `EditorAppToolset.StartPIE` mit `{"options": {"bSimulate": false, "playMode": "PlayMode_InViewPort", "warmupSeconds": 5}}` auf der Karte `Demo_Singleplayer` (vorher per `OpenEditorForAsset` öffnen), dann `LogsToolset` lesen und prüfen: keine Zeile mit `Failed to load`, `GameMode` ist `BP_GameMode_Game_C`. Danach `StopPIE`.

- [ ] **Schritt 8: Commit** (Claude)

```bash
cd /g/Game && git add .gitignore Tools Ash/Ash.uproject Ash/Config && git commit -m "Ash: Projekt aus ESRPG V5 angelegt, MCP/Python/Sprache konfiguriert"
```

(Der `Content`-Ordner kommt erst nach Task 2 mit LFS ins Repo.)

### Task 2: Git LFS und Remote-Repo

> *Ausgeführt 2026-09-27 mit GitHub statt Azure DevOps* (Azure verlangt für neue Organisationen ein Abonnement mit Kreditkarte): privates Repo `https://github.com/S7even86/Ash`, Remote per `gh repo create`. Die Azure-Schritte unten sind nur noch Referenz.

**Files:**
- Create: `G:\Game\.gitattributes`
- Modify: Git-Remote-Konfiguration

**Interfaces:**
- Consumes: `G:\Game\Ash` aus Task 1.
- Produces: Remote `origin` auf Azure DevOps; jede Binärdatei als LFS-Objekt.

- [ ] **Schritt 1: `.gitattributes` schreiben** (Claude)

```gitattributes
# Unreal-Binärdateien über Git LFS
*.uasset filter=lfs diff=lfs merge=lfs -text
*.umap filter=lfs diff=lfs merge=lfs -text
*.ubulk filter=lfs diff=lfs merge=lfs -text
*.uexp filter=lfs diff=lfs merge=lfs -text
*.upayload filter=lfs diff=lfs merge=lfs -text
*.uptnl filter=lfs diff=lfs merge=lfs -text
*.umeta filter=lfs diff=lfs merge=lfs -text
# Quellmedien
*.fbx filter=lfs diff=lfs merge=lfs -text
*.png filter=lfs diff=lfs merge=lfs -text
*.jpg filter=lfs diff=lfs merge=lfs -text
*.jpeg filter=lfs diff=lfs merge=lfs -text
*.tga filter=lfs diff=lfs merge=lfs -text
*.psd filter=lfs diff=lfs merge=lfs -text
*.exr filter=lfs diff=lfs merge=lfs -text
*.hdr filter=lfs diff=lfs merge=lfs -text
*.wav filter=lfs diff=lfs merge=lfs -text
*.mp3 filter=lfs diff=lfs merge=lfs -text
*.ogg filter=lfs diff=lfs merge=lfs -text
*.mp4 filter=lfs diff=lfs merge=lfs -text
*.ttf filter=lfs diff=lfs merge=lfs -text
*.otf filter=lfs diff=lfs merge=lfs -text
*.bnk filter=lfs diff=lfs merge=lfs -text
*.zip filter=lfs diff=lfs merge=lfs -text
*.7z filter=lfs diff=lfs merge=lfs -text
*.dll filter=lfs diff=lfs merge=lfs -text
*.pdb filter=lfs diff=lfs merge=lfs -text
*.exe filter=lfs diff=lfs merge=lfs -text
# Textdateien mit LF
*.ini text eol=lf
*.py text eol=lf
*.md text eol=lf
*.csv text eol=lf
*.uproject text eol=lf
```

- [ ] **Schritt 2: LFS aktivieren und Inhalt committen** (Claude)

```bash
cd /g/Game && git lfs install && git add .gitattributes && git commit -m "Git LFS für Unreal-Binärdateien" && git add Ash/Content && git commit -q -m "Ash: ESRPG-V5-Inhalte (LFS)"
git lfs ls-files | wc -l
```

Erwartet: mehr als 4.500 LFS-Dateien.

- [ ] **Schritt 3: Azure-DevOps-Projekt anlegen** (S7even)

1. https://dev.azure.com → mit Microsoft-Konto anmelden → „Create new organization“ (Name frei, z. B. `s7even-games`, Region Europe).
2. „New project“: Name `Ash`, Visibility **Private**, Version control **Git**.
3. Im Projekt: Repos → „Clone“ → HTTPS-URL kopieren (Form `https://<org>@dev.azure.com/<org>/Ash/_git/Ash`) → „Generate Git Credentials“ → Passwort notieren (nicht im Chat posten; Git fragt beim ersten Push danach und speichert es im Windows Credential Manager).
4. Claude die Clone-URL nennen.

- [ ] **Schritt 4: Remote setzen und pushen** (Claude; S7even gibt beim Push das Passwort ein, falls gefragt)

```bash
cd /g/Game && git branch -M main && git remote add origin <CLONE-URL> && git push -u origin main
```

Erwartet: Push endet mit `Uploading LFS objects: 100%`; Azure zeigt den Ordner `Ash/Content`.

- [ ] **Schritt 5: LFS-Abdeckung prüfen** (Review-Focus 2, Claude)

```bash
cd /g/Game && git check-attr filter -- Ash/Content/EasySurvivalRPG/Maps/Demo_Singleplayer.umap Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_Items.uasset && find Ash/Content -type f \( -name '*.ubulk' -o -name '*.uexp' -o -name '*.png' -o -name '*.wav' \) | head -n 4 | xargs -r git check-attr filter -- && git lfs status | tail -n 3
```

Erwartet: jede Zeile endet auf `filter: lfs`; `git lfs status` meldet keine „not tracked“-Dateien. Fehlt ein Typ: Muster in `.gitattributes` ergänzen, `git add --renormalize Ash/Content`, erneut committen.

- [ ] **Schritt 6: Tag setzen** (Claude)

```bash
cd /g/Game && git tag -a week-01-start -m "Ash: Projekt und LFS stehen" && git push origin week-01-start
```

### Task 3: ESRPG aufräumen (moderne Inhalte deaktivieren)

**Files:**
- Create: `G:\Game\Tools\disabled_items.csv` (Liste der deaktivierten Zeilen; ursprünglich unter `Content/Ash/Data`, am 2026-09-28 verschoben, weil der Editor CSVs in Content zum Import anbietet), `G:\Game\Tools\export_tables.py`, `G:\Game\Tools\ash_tables\` (CSV-Exporte)
- Modify (im Editor): `DT_CraftingLists`, `DT_LootLists`, `DT_TradeLists`, `DT_StartingEquipment`, `DT_SpawnSettings` (Zeilen, die moderne Items referenzieren)

**Interfaces:**
- Produces: `Tools/archiv-altes-ash/export_tables.py` exportiert jede ESRPG-DataTable nach `Tools/ash_tables/<Name>.csv` (Text im Repo, Grundlage für alle späteren Inhaltsänderungen).

- [ ] **Schritt 1: Tabellen als CSV exportieren** (Claude)

`G:\Game\Tools\export_tables.py`:

```python
"""Exportiert alle DataTables unter /Game/EasySurvivalRPG/Blueprints/DataTables als CSV nach G:/Game/Tools/ash_tables."""
import os, unreal
OUT = r"G:/Game/Tools/ash_tables"
os.makedirs(OUT, exist_ok=True)
registry = unreal.AssetRegistryHelpers.get_asset_registry()
filt = unreal.ARFilter(package_paths=["/Game/EasySurvivalRPG/Blueprints/DataTables"], recursive_paths=True,
                       class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "DataTable")])
count = 0
for data in registry.get_assets(filt):
    table = unreal.load_asset(str(data.package_name))
    path = os.path.join(OUT, f"{data.asset_name}.csv")
    ok = unreal.DataTableFunctionLibrary.export_data_table_to_csv(table, path) if hasattr(unreal.DataTableFunctionLibrary, "export_data_table_to_csv") else False
    if not ok:
        # Rückfall: über Editor-Export
        ok = unreal.EditorAssetLibrary.export_asset(table, path)  # nutzt den CSV-Exporter des DataTable-Typs
    print(f"ASH-EXPORT {data.asset_name}: {'ok' if ok else 'FEHLER'}")
    count += 1 if ok else 0
print(f"ASH-EXPORT gesamt {count}")
```

Ausführen: `python.exe G:\Game\Tools\ue_remote.py G:\Game\Tools\export_tables.py`. Erwartet: `ASH-EXPORT gesamt 38` (ein CSV je Tabelle). Schlägt der Export für einzelne Tabellen fehl, deren Zeilen stattdessen über MCP `DataTableTools.get_rows` mit allen Namen aus `list_rows` holen und als JSON nach `Tools/ash_tables/<Name>.json` schreiben.

- [ ] **Schritt 2: Moderne Items finden** (Claude)

In `Tools/ash_tables/DT_Items.csv` alle Zeilen suchen, deren Name oder Anzeigetext auf dieses Muster passt (Groß-/Kleinschreibung egal): `pistol|revolver|rifle|shotgun|smg|assault|grenade|launcher|c5|c4|dynamite|molotov|ammo|bullet|magazine|flashlight|kevlar|gasmask|soda|canned|pizza|walkie`. Liste nach `Tools/disabled_items.csv` mit Spalten `RowName,Reason` schreiben.

- [ ] **Schritt 3: Referenzen finden** (Claude)

Für jede Zeile aus `disabled_items.csv` in den CSVs `DT_CraftingLists`, `DT_LootLists`, `DT_TradeLists`, `DT_StartingEquipment`, `DT_SpawnSettings` nach dem RowName suchen und die betroffenen Zeilen notieren (Tabelle → Zeilenname → Spalte).

- [ ] **Schritt 4: Referenzen entfernen** (Claude, über MCP)

Pro betroffener Zeile: `DataTableTools.get_rows` holen, das Item aus der jeweiligen Liste entfernen und mit `DataTableTools.set_rows` zurückschreiben (`values` ist ein JSON-String `{"<RowName>": {"<spalteCamelCase>": <neuerWert>}}`). Zeilen, die nur aus modernen Items bestehen (z. B. ein Rezept „Pistole“), mit `remove_rows` löschen. `DT_Items` selbst bleibt unverändert, damit keine Referenz bricht. Danach `AssetTools.save_assets` mit `{"asset_paths": []}`.

- [ ] **Schritt 5: Export erneuern und Diff prüfen** (Claude)

`export_tables.py` erneut ausführen; `git diff --stat Tools/ash_tables` zeigt nur die fünf bearbeiteten Tabellen.

- [ ] **Schritt 6: PIE-Prüfung** (Review-Focus 3, Claude + S7even)

`OpenEditorForAsset` `/Game/EasySurvivalRPG/Maps/Demo_Singleplayer`, `StartPIE` (warmupSeconds 10). S7even: Inventar öffnen (Tab), Crafting-Menü öffnen, Händler ansprechen falls in der Demo vorhanden. Claude liest das Log: keine Zeile mit `not found in DataTable`, `Invalid row`, `Row .* not found`. Startausrüstung (Hotbar) enthält keine Schusswaffe. `StopPIE`.

- [ ] **Schritt 7: Commit** (Claude)

```bash
cd /g/Game && git add Tools Ash/Content/EasySurvivalRPG/Blueprints/DataTables && git commit -m "Ash: moderne ESRPG-Inhalte deaktiviert, Tabellen als CSV exportiert"
```

### Task 4: Lokaler Koop-Test (Woche-1-Abschluss)

**Files:**
- Create: `G:\Game\Tools\pie_two_players.py`, `docs/archiv/vor-umps/tests/week-01-checkliste.md`

**Interfaces:**
- Produces: `Tools/archiv-altes-ash/pie_two_players.py` setzt die PIE-Einstellungen auf 2 Spieler / Listen Server; wiederverwendbar in jeder Koop-Prüfung.

- [ ] **Schritt 1: PIE-Einstellungen setzen** (Claude)

`G:\Game\Tools\pie_two_players.py`:

```python
import unreal
settings = unreal.LevelEditorPlaySettings.get_default_object()
settings.set_editor_property("play_number_of_clients", 2)
settings.set_editor_property("play_net_mode", unreal.PlayNetMode.PIE_LISTEN_SERVER)
settings.set_editor_property("run_under_one_process", True)
settings.save_config()
print("ASH-PIE clients=", settings.get_editor_property("play_number_of_clients"), "netmode=", settings.get_editor_property("play_net_mode"))
```

Ausführen mit `ue_remote.py`. Erwartet: `ASH-PIE clients= 2 netmode= PlayNetMode.PIE_LISTEN_SERVER`. Schlägt `get_default_object` fehl: S7even stellt es im Editor ein: Play-Dropdown (Pfeil neben Play) → Number of Players **2**, Net Mode **Play As Listen Server**.

- [ ] **Schritt 2: Checkliste anlegen** (Claude)

`docs/archiv/vor-umps/tests/week-01-checkliste.md`:

```markdown
# Woche 1: Koop-Test (2 Fenster, Demo_Multiplayer)
- [ ] Beide Fenster zeigen je einen Charakter, keiner steckt im anderen
- [ ] Spieler 2 sieht, wie Spieler 1 sich bewegt (und umgekehrt)
- [ ] Spieler 1 hebt ein Item auf, Spieler 2 sieht es verschwinden
- [ ] Spieler 2 baut ein Fundament, Spieler 1 sieht es
- [ ] Spieler 1 schlägt Spieler 2 (Freundbeschuss egal), Lebensbalken sinkt bei beiden Ansichten
- [ ] Speichern über das ESRPG-Menü, PIE beenden, neu starten, laden: Fundament ist da
- [ ] Kein roter Fehler im Output Log (Claude prüft)
```

- [ ] **Schritt 3: Test durchführen** (S7even spielt, Claude beobachtet; Review-Focus 4)

`OpenEditorForAsset` `/Game/EasySurvivalRPG/Maps/Demo_Multiplayer` → Play. S7even geht die Checkliste durch und meldet Ergebnisse. Claude liest nach `StopPIE` das Log: keine Zeile `Couldn't spawn player`, keine `LogNet: Error`. Ergebnis in die Checkliste eintragen (✅/❌ mit Notiz).

- [ ] **Schritt 4: Commit und Tag** (Claude)

```bash
cd /g/Game && git add Tools/archiv-altes-ash/pie_two_players.py docs/tests && git commit -m "Ash: PIE-Koop-Setup und Woche-1-Checkliste" && git tag -a week-01 -m "Woche 1: Projekt, LFS, Aufräumen, lokaler Koop" && git push origin main week-01
```

## Phase 0, Woche 2

### Task 5: Spike (b): World Partition und ESRPG-Speichersystem

**Files:**
- Create (Editor): `/Game/Ash/Spike/Demo_WP` (Kopie von `Demo_Singleplayer`, konvertiert), `docs/decisions/0001-world-partition.md`
- Create: `G:\Game\Tools\count_actors.py`

**Interfaces:**
- Produces: Entscheidung „WP“ oder „Level Streaming“ für den Slice, dokumentiert mit Messwerten; bei WP zusätzlich die Liste der ESRPG-Speicherfunktionen, die angepasst werden müssen.

- [ ] **Schritt 1: Map-Kopie anlegen** (Claude)

MCP `AssetTools.create_folder` `{"path": "/Game/Ash/Spike"}`, dann `AssetTools.duplicate` `{"path": "/Game/EasySurvivalRPG/Maps/Demo_Singleplayer", "new_path": "/Game/Ash/Spike/Demo_WP"}`, `save_assets` `[]`.

- [ ] **Schritt 2: Editor schließen und konvertieren** (S7even schließt; Claude führt aus)

```powershell
& "G:\Unreal Engine\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "G:\Game\Ash\Ash.uproject" -run=WorldPartitionConvertCommandlet /Game/Ash/Spike/Demo_WP -SCCProvider=None -AllowCommandletRendering -unattended -log=WPConvert.log
Get-Content "G:\Game\Ash\Saved\Logs\WPConvert.log" | Select-String -Pattern "LogWorldPartitionConvertCommandlet|Error|Warning" | Select-Object -Last 30
```

Erwartet: Log endet ohne `Error`, Ordner `G:\Game\Ash\Content\Ash\Spike\__ExternalActors__\Demo_WP` existiert. Rückfall bei Fehler: Editor öffnen, `Demo_WP` laden, Menü **Tools → Convert Level…** (World Partition), Standardoptionen, dann speichern.

- [ ] **Schritt 3: Actor-Zähler anlegen** (Claude)

`G:\Game\Tools\count_actors.py`:

```python
import unreal
world = unreal.EditorLevelLibrary.get_editor_world()
actors = unreal.EditorLevelLibrary.get_all_level_actors()
by_class = {}
for a in actors:
    by_class[a.get_class().get_name()] = by_class.get(a.get_class().get_name(), 0) + 1
print("ASH-ACTORS world=", world.get_name(), "total=", len(actors))
for name, n in sorted(by_class.items(), key=lambda kv: -kv[1])[:15]:
    print("ASH-ACTORS", name, n)
```

- [ ] **Schritt 4: Vergleich Original vs. Kopie** (Claude; S7even öffnet den Editor wieder)

`OpenEditorForAsset` `/Game/EasySurvivalRPG/Maps/Demo_Singleplayer` → `count_actors.py` → Zahl notieren. Dann `/Game/Ash/Spike/Demo_WP` → `count_actors.py`. Erwartet: gleiche Gesamtzahl ±0 (WP lädt im Editor standardmäßig alles). Abweichung heißt: Actors gingen bei der Konvertierung verloren → im Entscheidungsdokument festhalten.

- [ ] **Schritt 5: Speicher-Funktionen von ESRPG lesen** (Claude)

`BlueprintTools.list_functions` auf `/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Session.BP_GameSave_Session` und auf `/Game/EasySurvivalRPG/Blueprints/Game/GameModes/BP_GameMode_Game.BP_GameMode_Game`; die Graphen mit `Save` oder `Load` im Namen per `read_graph_dsl` lesen und die Stellen notieren, die `GetAllActorsOfClass`/`GetAllActorsWithInterface` nutzen (das sind die WP-kritischen Stellen). Ergebnis als Abschnitt „Betroffene Funktionen“ ins Entscheidungsdokument.

- [ ] **Schritt 6: Speichertest** (Review-Focus 5; S7even spielt, Claude prüft)

Auf `Demo_WP`: PIE (1 Spieler). S7even baut 2 Fundamente direkt am Spawn und läuft dann mindestens 300 m weit (HUD-Kompass/Karte) und baut dort 2 weitere, speichert über das ESRPG-Menü, beendet PIE. Claude: `count_actors.py` vor und nach; dann PIE erneut, Spielstand laden, S7even prüft beide Baustellen. Erwartet für „WP ok“: alle 4 Fundamente vorhanden. Zusätzlich Log nach `LogWorldPartition` Warnungen prüfen.

- [ ] **Schritt 7: Entscheidung dokumentieren** (Claude)

`docs/decisions/0001-world-partition.md` mit: Datum, Messwerte aus Schritt 4 und 6, Liste aus Schritt 5, Entscheidung (**WP** wenn Schritt 6 bestanden oder die Anpassung auf höchstens 3 Funktionen begrenzt ist; sonst **Level Streaming** für den Slice), Folgen für Task 6 (bei Level Streaming: `L_AshValley` wird aus `MedievalVillage_P` ohne WP aufgebaut, Sub-Levels `L_AshValley_Village`, `L_AshValley_Forest`).

- [ ] **Schritt 8: Commit** (Claude)

```bash
cd /g/Game && git add Tools/archiv-altes-ash/count_actors.py docs/decisions && git commit -m "Ash: Spike World Partition mit Entscheidung"
```

### Task 6: Medieval Game Environment migrieren und `L_AshValley` anlegen

**Files:**
- Create (Editor): `/Game/Ash/Maps/L_AshValley`, `/Game/MedievalGameEnvironment/...` (migriert), `docs/tests/week-02-checkliste.md`
- Create: `G:\Game\Tools\setup_valley.py`

**Interfaces:**
- Consumes: Entscheidung aus Task 5.
- Produces: Karte `/Game/Ash/Maps/L_AshValley` mit ESRPG-GameMode und zwei PlayerStarts; Standard-Karte des Projekts.

- [x] **Schritt 1: MGE-Inhalte ins Projekt** (Claude) — *ausgeführt 2026-09-28 abweichend:* `I:\MedievalGameEnvironment\Content` per `robocopy` direkt nach `G:\Game\Ash\Content` kopiert (Pfade `/Game/Maps`, `/Game/Megascans` … bleiben wie im Sample), kein Zwischenprojekt, kein Klick für S7even. Die Ordner sind per `.gitignore` vom Repo ausgeschlossen (Wiederherstellung: `README.md`). Die spätere Ordnerstruktur (`docs/proposals/2026-09-28-content-struktur.md`) kann sie per Editor-„Move“ unter einen Vendor-Ordner verschieben.

- [x] **Schritt 2: Karte anlegen** (Claude) — *ausgeführt:* `/Game/Maps/MedievalVillage_P_WP` geladen und per `EditorLoadingAndSavingUtils.save_map` als `/Game/Ash/Maps/L_AshValley` gespeichert (`Tools/archiv-altes-ash/copy_valley.py`); 6.061 Actor-Deskriptoren wie in der Quelle (`Tools/archiv-altes-ash/wp_count.py`).

- [ ] **Schritt 3: GameMode, PlayerStarts, Standardkarte setzen** (Claude) — *teilweise:* Standardkarten und DX12/SM6 in `DefaultEngine.ini` gesetzt, zwei PlayerStarts bei (0,0,220)/(0,400,220) gespawnt. **Offen:** GameMode-Override der Karte prüfen (`world.get_world_settings()`), PlayerStarts auf den Dorfplatz verschieben (S7even bestätigt anhand eines Viewport-Bildes).

`G:\Game\Tools\setup_valley.py`:

```python
import unreal
MAP = "/Game/Ash/Maps/L_AshValley"
unreal.EditorLevelLibrary.load_level(MAP)
world = unreal.EditorLevelLibrary.get_editor_world()
ws = world.get_world_settings()
gm = unreal.load_class(None, "/Game/EasySurvivalRPG/Blueprints/Game/GameModes/BP_GameMode_Game.BP_GameMode_Game_C")
ws.set_editor_property("default_game_mode", gm)
# Zwei PlayerStarts, 4 m auseinander, 1 m über dem Boden am Dorfplatz (Koordinaten nach Sichtprüfung anpassen)
for i, y in enumerate((0.0, 400.0)):
    ps = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0.0, y, 100.0))
    ps.set_actor_label(f"PlayerStart_Ash_{i+1}")
unreal.EditorLevelLibrary.save_current_level()
# Standardkarten des Projekts
gms = unreal.GameMapsSettings.get_game_maps_settings()
gms.set_editor_property("editor_startup_map", unreal.SoftObjectPath(MAP))
gms.set_editor_property("game_default_map", unreal.SoftObjectPath(MAP))
gms.save_config()
print("ASH-VALLEY gamemode=", ws.get_editor_property("default_game_mode"), "startup=", gms.get_editor_property("editor_startup_map"))
```

Ausführen mit `ue_remote.py`. Erwartet: `ASH-VALLEY gamemode= <Class '/Game/.../BP_GameMode_Game_C'>`. Die PlayerStart-Position auf den Dorfplatz legen: Claude nimmt `EditorAppToolset.CaptureViewport` mit Annotationen, S7even bestätigt oder nennt eine bessere Stelle; Koordinaten im Skript anpassen und erneut laufen lassen (vorher die zwei alten PlayerStarts löschen).

- [ ] **Schritt 4: ESRPG-Ressourcen platzieren** (S7even, 30 Minuten)

Aus `/Game/EasySurvivalRPG/Blueprints/...` je 5 Bäume (`BP_...Tree`), 5 Felsen und 3 Beerenbüsche (Namen nennt Claude nach `find_assets` `{"folder_path": "/Game/EasySurvivalRPG/Blueprints", "name": "Harvest"}`) am Waldrand des Dorfes ablegen. Danach setzt Claude bei allen platzierten ESRPG-Actors mit Speicher-Interface `Is Spatially Loaded = false` (Regel 1 aus `docs/decisions/0001-world-partition.md`), sonst fehlen sie beim Speichern, wenn ihre Zelle entladen ist.

- [ ] **Schritt 5: Koop-Test auf der neuen Karte** (Review-Focus 4; S7even spielt, Claude prüft)

Checkliste `docs/tests/week-02-checkliste.md`:

```markdown
# Woche 2: Tal-Karte im Koop (2 Fenster, L_AshValley)
- [ ] Beide Spieler spawnen frei auf dem Dorfplatz (zwei PlayerStarts)
- [ ] Beide sehen Nanite-Gebäude und Wald ohne Löcher (World Partition streamt)
- [ ] Spieler 1 fällt einen Baum, Spieler 2 sieht Holz droppen
- [ ] Spieler 2 baut ein Fundament vor der Schmiede
- [ ] Speichern, PIE neu, laden: Fundament da
- [ ] Bildrate im Host-Fenster ≥ 60 FPS (Konsole `stat fps`)
- [ ] Output Log ohne rote Fehler (Claude)
```

- [ ] **Schritt 6: Commit und Tag** (Claude)

```bash
cd /g/Game && git add Tools docs/tests Ash/Content/Ash/Maps Ash/Content/__ExternalActors__/Ash Ash/Config && git commit -q -m "Ash: L_AshValley spielbereit (GameMode, PlayerStarts, Ressourcen)" && git tag -a week-02 -m "Woche 2: Tal-Karte, WP-Entscheidung" && git push origin phase0-fundament week-02
```

---

## Phase 1, Woche 3–6

Die folgenden Aufgaben stehen fest in Umfang, Schnittstellen und Abnahme. Ihre Schrittfolge hängt von Ergebnissen aus Phase 0 ab (WP-Entscheidung, MGE-Ordnernamen, ESRPG-Knoten-IDs). Deshalb gilt: **Zu Beginn jeder Woche schreibt Claude die Schritte der Woche in dieses Dokument nach** (Abschnitt unter der jeweiligen Aufgabe, gleiches Format wie Phase 0), mit den dann bekannten Pfaden und Knoten-IDs aus `find_node_types`. Die Abnahme-Kriterien hier sind bindend.

### Task 7: MetaHuman-Spielercharakter mit ESRPG-Animationen (Woche 3)

**Files:** `/Game/Ash/Characters/MetaHumans/{MH_Ash_M, MH_Ash_F}` (Presets aus der Bibliothek), `/Game/Ash/Characters/BP_AshPlayerCharacter` (Kind von ESRPGs Spieler-Charakter), `/Game/Ash/Characters/Anim/{IKR_UE4ToMetaHuman, ABP_AshPlayer}`, `Tools/archiv-altes-ash/retarget_anims.py`

**Interfaces:**
- Consumes: ESRPGs Spieler-Charakter-Blueprint (Pfad per `find_assets` `name: "Character_Player"`), dessen Anim-BP und Skelett `UE4_Mannequin`.
- Produces: `BP_AshPlayerCharacter` als neue Standard-Pawn-Klasse in `BP_GameMode_Game` (per `ObjectTools`/Python auf dem CDO gesetzt); alle ESRPG-Animationen retargetet unter `/Game/Ash/Characters/Anim/Retargeted/` mit gleichen Namen plus Suffix `_MH`.

**Abnahme:** In `L_AshValley` läuft der MetaHuman mit Gehen, Laufen, Springen, Schlagen, Bauen ohne T-Pose; Koop-Test mit 2 Spielern; Bildrate ≥ 60 FPS mit zwei MetaHumans im Bild. Rückfall (Spec 7): Manny/Quinn mit GASP, Entscheidung in `docs/decisions/0002-charakter.md`.

**Befunde aus der Vorbereitung (2026-09-28, nur lesend im Editor ermittelt):**
- ESRPG-Spieler = `/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player` (Kinder `…/Players/BP_Character_Player_{Survivor,Guard,Corsair,Captain,Archer}`). Modularer Aufbau: Leader-Mesh `Mesh` (`SK_Jess_Accessory_001`, AnimClass `/Game/EasySurvivalRPG/Blueprints/Characters/AnimBlueprints/ABP_Jess`) plus Folge-Meshes `BodyMesh`, `HeadMesh` (Haare), `PantsMesh`, `HandsMesh`, `FeetMesh`; alle auf `SK_Jess_Skeleton`. Kamera: `CameraBoom` (SpringArm, Länge 300, SocketOffset z=45, Pawn Control Rotation) + `FollowCamera` (FOV 90).
- `SK_Jess_Skeleton` hat die **UE4-Mannequin-Knochennamen** (`root, pelvis, spine_01–03, clavicle, upperarm, lowerarm, hand, Finger, *_twist_01, neck_01, head, thigh, calf, foot, ball, ik_*`, VB-Knochen). Automatische IK-Rigs erkennen dieses Schema.
- Sockets am Leader-Mesh: `socket_weapon_r, socket_backpack, hand_r_magic, hand_l_magic, hand_r_torch, …` → müssen am MetaHuman-Körper gleichnamig angelegt werden (`SkeletalMeshTools.add_socket`), sonst hängen Waffen/Fackel in der Luft.
- Spielerklasse kommt aus `BP_GameInstance`-Variablen `PlayerCharacterClass` bzw. `PlayerCharacterClasses` (Funktionen `GetPlayerCharacterClass_BPI`, `GetAvailableCharacterClasses_BPI`) → dort wird `BP_AshPlayerCharacter` eingetragen, nicht im GameMode.
- Animationen: `DT_Animations_Player` (132 Zeilen, Sequenzen/Montagen unter `/Game/EasySurvivalRPG/Characters/Jess/Animations/`).
- UE 5.8.3 enthält **MetaHuman Creator im Editor** (Plugin `MetaHumanCharacter`, nicht experimentell), `MetaHumanSDK`, ein Retarget-Asset `/MetaHumanCharacter/Animation/Retargeting/RTG_MH_IKRig` und das experimentelle Toolset **MetaHuman Generator** (`MetaHumanToolset.create/begin_edit/set_body_shape/set_skin_tone/set_eye_color/end_edit`), mit dem Claude MetaHumans über MCP anlegen und anpassen kann.
- Python-API für Retargeting ist vollständig vorhanden: `IKRigController.apply_auto_generated_retarget_definition()`, `apply_auto_fbik()`, `IKRetargeterController.auto_map_chains()`, `auto_align_all_bones()`, `IKRetargetBatchOperation.duplicate_and_retarget()`.

**Schritte:** (Ordnerpfade folgen der Content-Struktur-Entscheidung; bis dahin als `<Characters>` bzw. `<Anim>` notiert)

- [ ] **Schritt 1: Plugins aktivieren** (Claude, Editor geschlossen) — in `Ash.uproject` `MetaHumanCharacter`, `MetaHumanSDK` und `MetaHumanGenerator` auf `Enabled`. S7even öffnet danach den Editor. Prüfen: `list_toolsets` enthält `metahuman_toolset…MetaHumanToolset`.
- [ ] **Schritt 2: Zwei MetaHumans anlegen** (Claude über MCP, S7even schaut) — `MetaHumanToolset.create("<Characters>/MH_Ash_M")` und `…/MH_Ash_F`, je `begin_edit` → `set_body_shape` (normal/athletisch) → `set_skin_tone` → `set_eye_color` → `end_edit`. Gesicht, Haare und Kleidung wählt S7even im MetaHuman Creator (Doppelklick auf das Asset); Claude beschreibt dabei jeden Klick. Danach im Creator **Assemble** (Qualität „Optimized“, Ziel: Blueprint). *Zu Wochenbeginn verifizieren:* genauer Name des Assemble-Knopfes und der entstehende Blueprint mit Körper-/Gesichts-Komponenten.
- [ ] **Schritt 3: IK Rig für Jess** (Claude, Python) — `IKRigDefinition` `<Anim>/IK_Jess` mit Vorschau-Mesh `SK_Jess_Body_001`, dann `apply_auto_generated_retarget_definition()` und `apply_auto_fbik()`. Prüfen: `get_retarget_chains()` liefert Spine, Neck, Head, LeftArm, RightArm, LeftLeg, RightLeg und Finger-Ketten.
- [ ] **Schritt 4: IK Retargeter Jess → MetaHuman** (Claude, Python) — `IKRetargeter` `<Anim>/RTG_Jess_To_MH`: Quelle `IK_Jess`, Ziel das MetaHuman-IK-Rig aus dem Plugin (bzw. auto-generiert auf dem MetaHuman-Körper), `add_default_ops()`, `auto_map_chains()`, `auto_align_all_bones()` (Jess steht im UE4-A-Pose). Sichtprüfung: S7even öffnet das Asset, Claude nennt, worauf zu achten ist (Arme, Finger, Füße).
- [ ] **Schritt 5: Batch-Retarget** (Claude, Python) — alle Anim-Assets, die `ABP_Jess` und `DT_Animations_Player` referenzieren (`AssetTools.get_dependencies`), per `IKRetargetBatchOperation.duplicate_and_retarget` mit Suffix `_MH` nach `<Anim>/Retargeted/`; `ABP_Jess` wird dabei als `ABP_Jess_MH` mitkopiert. Danach `DT_Animations_Player`-Kopie `DT_AshAnimations_Player` mit auf `_MH` umgeschriebenen Pfaden (Python, CSV aus `Tools/ash_tables`). Prüfen: Anzahl retargeteter Assets = Anzahl Quellen; `ABP_Jess_MH` kompiliert ohne Fehler.
- [ ] **Schritt 6: `BP_AshPlayerCharacter`** (Claude, MCP) — Kind von `BP_Character_Player_Survivor`. Leader-`Mesh` = MetaHuman-Körper mit `ABP_Jess_MH`; Jess-Folge-Meshes leeren; MetaHuman-Gesicht/Haare als Folge-Meshes (Leader Pose). Sockets aus der Befundliste am MetaHuman-Körper anlegen. Die Klassenvariable `PlayerCharacterClass(es)` in `BP_GameInstance` auf `BP_AshPlayerCharacter` setzen (Default-Wert, per ObjectTools). Kompilieren mit `warnings_as_errors`.
- [ ] **Schritt 7: Test** (S7even spielt, Claude prüft Log/FPS) — Checkliste `docs/tests/week-03-checkliste.md`: Gehen, Sprinten, Springen, Schlagen, Baum fällen, Bauen, Fackel in der Hand, 2 Spieler sehen einander korrekt, `stat fps` ≥ 60 mit beiden MetaHumans im Bild.
- [ ] **Schritt 8: Commit** — neue Assets unter `Ash/Content/Ash/…`, Tag erst nach Task 8.

### Task 8: First-Person-Kamera mit Umschaltung (Woche 3)

**Befunde aus der Vorbereitung (2026-09-28):**
- ESRPGs Interaktions-Trace (`BP_InteractionComponent.TryHitObject`) und Bau-Trace (`BP_BuildingComponent.GetTraceHitResult`) nutzen bereits `PlayerCameraManager.GetCameraLocation/Rotation` → sie folgen **automatisch jeder aktiven Kamera**. Die geplante Funktion `BFL_AshCamera.GetActiveCameraTransform` und die DSL-Änderungen an den Trace-Stellen **entfallen**.
- Die Kamera ist tabellengesteuert: `DT_StanceCameraSettings` (16 Zeilen, Struktur `CameraSettings{CameraOffset, CameraLength, CameraLag, MinPitch, MaxPitch}` + `AimingCameraSettings`), geladen in `UpdateCameraSettings`, übernommen in `SetAimingCamera` (setzt `TargetCameraSettings`) und jeden Frame in `UpdateCamera` auf den SpringArm interpoliert (Offset, Länge, Lag, Pitch-Grenzen, Interp-Speed 5). **Ein einziger Einhängepunkt reicht:** `SetAimingCamera`.
- ESRPG nutzt klassische Input-Action-Mappings (`Config/DefaultInput.ini`), keine Enhanced-Input-Assets.

**Files:** `Config/DefaultInput.ini` (Action `AshToggleCamera` = V), neue Zeile `Player_FirstPerson` in `DT_StanceCameraSettings`, `AC_AshCameraMode` (Actor Component), Änderung in `BP_AshPlayerCharacter` (nicht im ESRPG-Original), `docs/tests/week-03-checkliste.md` (Abschnitt Kamera)

**Interfaces:**
- Produces: `AC_AshCameraMode` mit `bFirstPerson (bool, nur lokal, nicht repliziert)`, `ToggleCameraMode()`, Dispatcher `OnCameraModeChanged(bFirstPerson)`. Andere Spieler sehen immer den ganzen Körper, deshalb keine Replikation.

**Schritte:**
- [ ] **Schritt 1: Taste** (Claude) — in `DefaultInput.ini`: `+ActionMappings=(ActionName="AshToggleCamera",bShift=False,bCtrl=False,bAlt=False,bCmd=False,Key=V)`.
- [ ] **Schritt 2: Kamera-Werte** (Claude) — Zeile `Player_FirstPerson` in `DT_StanceCameraSettings` per `set_rows`: `CameraLength 0`, `CameraOffset (X=15, Y=0, Z=70)` (Startwert, wird im Test auf Augenhöhe justiert), `CameraLag 0`, `MinPitch -80`, `MaxPitch 80`; `AimingCameraSettings` identisch. Export nach `Tools/ash_tables`.
- [ ] **Schritt 3: `AC_AshCameraMode`** (Claude, DSL) — Variable `bFirstPerson`, Funktion `ToggleCameraMode`: kehrt `bFirstPerson` um; bei First Person: `OwnerNoSee` für Gesicht und Haare an, `bUseControllerRotationYaw = true`, `CharacterMovement.bOrientRotationToMovement = false`; bei Third Person zurück; ruft danach `SetAimingCamera(IsAimingCamera)` am Besitzer auf und feuert `OnCameraModeChanged`.
- [ ] **Schritt 4: Einhängen in `SetAimingCamera`** (Claude, DSL, nur in `BP_AshPlayerCharacter` als Override) — wenn `AC_AshCameraMode.bFirstPerson`: `TargetCameraSettings` aus Zeile `Player_FirstPerson`, sonst Elternaufruf. Der SpringArm interpoliert dann von allein (Übergang ≈ 0,2–0,4 s durch Interp-Speed 5).
- [ ] **Schritt 5: Eingabe** (Claude, DSL) — Event `InputAction AshToggleCamera` in `BP_AshPlayerCharacter` → `AC_AshCameraMode.ToggleCameraMode`.
- [ ] **Schritt 6: Speichern des Modus** (Claude) — Ort in ESRPGs Einstellungs-Speicherstand (`BP_GameSave_Settings`) per `list_variables` ermitteln, Bool `AshFirstPerson` ergänzen, beim Spawn anwenden.
- [ ] **Schritt 7: Test** (S7even) — V wechselt; in First Person kein Kopf/Haar im Bild, Arme sichtbar; Baum-Interaktion und Bau-Vorschau zielen auf die Bildschirmmitte; nach Speichern/Laden bleibt der Modus; im Koop sieht der andere den ganzen Körper.
- [ ] **Schritt 8: Commit und Tag `week-03`**.

**Abnahme:** Taste V schaltet sichtbar weich um; in First Person sind Kopf und Haare unsichtbar, Arme sichtbar; Interaktions-Reticle und Bau-Vorschau folgen der aktiven Kamera; Modus bleibt nach Speichern/Laden erhalten; im Koop sieht der andere Spieler stets den ganzen Körper.

### Task 9: Überleben, Sammeln, Crafting im Tal (Woche 4)

**Files:** Änderungen an `DT_Items`, `DT_CraftingLists`, `DT_StartingEquipment` über `DataTableTools.set_rows`, Quelle und Export in `Tools/ash_tables/`, `/Game/Ash/Items/{BP_AshItem_StoneAxe, BP_AshItem_StonePickaxe, BP_AshItem_WoodenSpear, BP_AshItem_Torch, BP_AshItem_Campfire}` (Kinder der ESRPG-Item-Klassen), Ressourcen-Spawner im Tal

**Interfaces:**
- Produces: Rezepte `StoneAxe, StonePickaxe, WoodenSpear, Torch, Campfire` in `DT_CraftingLists` (Werkbank bzw. Hand); `BP_AshItem_Campfire` implementiert `BPI_AshHeatSource` (Task 10) mit `GetHeatRadius() → 600` und `GetHeatStrength() → 25`.

**Abnahme:** Neuer Spieler startet mit leerem Inventar außer Fackel; Holz, Stein, Fasern und Beeren sind im Tal sammelbar; Werkbank baubar; 5 Rezepte funktionieren; Hunger und Durst sinken sichtbar und Essen/Trinken füllt auf; alles im Koop.

### Task 10: Temperatur-System `AC_AshTemperature` (Woche 4)

**Files:** `/Game/Ash/Survival/AC_AshTemperature`, `/Game/Ash/Survival/BPI_AshHeatSource`, `/Game/Ash/Survival/BFL_AshTemperature`, `/Game/Ash/Data/DT_AshTemperature` (Struct `S_AshTemperatureSettings`), HUD-Widget `WBP_AshThermometer`, Test `/Game/Ash/Tests/L_AshTests` mit `FT_AshTemperature`

**Interfaces:**
- Produces: `BFL_AshTemperature.CalcBodyTemperature(BaseTemp, WeatherMod, HeatFromSources, Insulation, bSheltered) → float` (rein, 0–100); `AC_AshTemperature` (repliziert, Tick 1 s auf dem Server) mit `BodyTemperature (float, RepNotify)`, Dispatcher `OnTemperatureStateChanged(State: Normal|Cold|Freezing)`; Schaden bei `Freezing` über ESRPGs Attribut-Komponente (`ApplyDamage`-Funktion per `list_functions` ermitteln).
- Consumes: `BPI_AshHeatSource` an Lagerfeuer/Fackel; Tageszeit aus ESRPG (Woche 4: fester Wert 15 °C Basis, ab Woche 7 aus dem Wettersystem).

**Formel (Spec 4.2):** `Body = clamp(50 + (BaseTemp + WeatherMod − 15) × 1.5 + HeatFromSources + Insulation × 0.5 + (bSheltered ? 10 : 0), 0, 100)`; `Cold` unter 30, `Freezing` unter 15; Schaden 1 HP/s bei Freezing.

**Test (Functional Test in `L_AshTests`):** `FT_AshTemperature` ruft `CalcBodyTemperature(15, 0, 0, 0, false)` und erwartet 50; `CalcBodyTemperature(-10, 0, 0, 0, false)` erwartet 12,5 (Freezing); `CalcBodyTemperature(-10, 0, 25, 20, true)` erwartet 57,5. Läuft über `AutomationTestToolset.RunTests` mit Filter `Ash.`.

**Abnahme:** Nachts fällt die Körpertemperatur, am Lagerfeuer steigt sie; unter 15 verliert der Spieler Leben; HUD zeigt den Wert; Werte in `DT_AshTemperature` änderbar; Koop: jeder Spieler hat seine eigene Temperatur.

### Task 11: Ausweichen (Woche 5)

**Files:** Erweiterung des ESRPG-Kampfs (Funktionen per `list_functions` auf dem Spieler-Charakter/`BP_DamageSystemComponent` ermitteln), `IA_AshDodge`, Montage `AM_AshDodge_{F,B,L,R}` (aus Close Combat Animset retargetet), `AC_AshDodge`

**Interfaces:**
- Produces: `AC_AshDodge` mit `TryDodge(Direction: Vector2D) → bool` (Server-RPC, prüft Ausdauer ≥ 20 und Abklingzeit 0,8 s), `bInvulnerable (bool, repliziert)` für 0,3 s; `BP_DamageSystemComponent` ignoriert Schaden, wenn `bInvulnerable` (Änderung per DSL an der Schadens-Eingangsfunktion).

**Test:** Functional Test `FT_AshDodge`: Ausdauer 10 → `TryDodge` liefert `false`; Ausdauer 100 → `true`, danach `bInvulnerable` für 0,3 s, Ausdauer 80.

**Abnahme:** Doppeltipp Richtung + Taste rollt; Treffer während der Rolle richten keinen Schaden an; Ausdauer sinkt um 20; im Koop sieht der andere Spieler die Rolle.

### Task 12: Gegner Wolf und Skelett, Tod mit Grab (Woche 5)

**Files:** `/Game/Ash/Enemies/{BP_AshEnemy_Wolf, BP_AshEnemy_Skeleton}` (Kinder der ESRPG-KI-Basis), Meshes aus Animal Variety Pack und Skeleton Knight Modular (beide ✅ besessen), Behavior-Tree-Zuweisung, Spawner im Wald, `DT_LootLists`-Zeilen `Wolf`, `Skeleton`, Grab-Mesh für den ESRPG-Loot-Bag

**Interfaces:**
- Consumes: ESRPG-KI-Basis und Behavior Trees (`find_assets` `name: "BT_"`), `DT_Relationships` für Fraktionen.
- Produces: zwei Gegnertypen mit Werten in `DT_Attributes`-Presets (`Wolf`: 60 HP, 8 Schaden, schnell; `Skeleton`: 120 HP, 15 Schaden, langsam, blockt).

**Abnahme:** Wölfe greifen nachts in Rudeln von 2 an, Skelette stehen an der Ruine; beide sterben, droppen Loot; Spielertod hinterlässt ein Grab mit dem kompletten Inventar, Respawn am Bett oder PlayerStart; Koop: Gegner replizieren sauber (keine Doppelgänger, keine Teleports).

### Task 13: Bauen mit Holz-Bauteilen und Statik (Woche 6)

**Files:** `/Game/Ash/Building/{BP_AshBuild_Foundation, Wall, Door, Roof, Stairs}` (Kinder der ESRPG-Bauteile, Meshes 🟡 aus AAlpha-BuildParts oder ✅ Modular Building Set), `DT_BuildingObjects`/`DT_BuildingLists`-Zeilen, `/Game/Ash/Building/AC_AshStructuralIntegrity`, `/Game/Ash/Data/DT_AshBuildingMaterials`, Test `FT_AshStatics`

**Interfaces:**
- Produces: `AC_AshStructuralIntegrity` (am ESRPG-Bau-Manager bzw. GameState) mit `ComputeSupport(Piece) → float` (0–100), `CanPlace(Piece, Location) → bool`, `OnPieceRemoved(Piece)` (Server), Materialabzug aus `DT_AshBuildingMaterials` (`Wood: 20`, `Stone: 10`); ESRPGs Platzierungsfunktion ruft `CanPlace` vor dem Spawn (DSL-Änderung an der Ghost-Bestätigung); Ghost-Material rot bei `false`.

**Test:** `FT_AshStatics`: Fundament → Stütze 100; Wand auf Fundament → 80; Wand auf Wand → 60; fünfte Wand in Folge → 0 → `CanPlace` false; Fundament entfernen → abhängige Teile werden zerstört (Zähler im Test).

**Abnahme:** Holzhütte mit Fundament, 4 Wänden, Tür, Dach baubar; sechste Wand in die Luft wird rot verweigert; Kiste lagert Items; Bett setzt den Spawnpunkt; Entfernen des Fundaments lässt die Hütte einstürzen; alles im Koop, beide Spieler bauen gleichzeitig an derselben Hütte.

### Task 14: Woche-6-Abnahme: erster vollständiger Stand

**Files:** `docs/tests/week-06-checkliste.md`, Tag `week-06`

**Abnahme (alles im Koop mit 2 Fenstern):** 20 Minuten Spielschleife: sammeln → Werkbank → Werkzeuge → Lagerfeuer → Nacht überstehen → Wolf besiegen → sterben → Grab holen → Hütte bauen → speichern → laden. Alle Blueprints kompilieren mit `warnings_as_errors=true`; `AutomationTestToolset.RunTests` Filter `Ash.` grün; Log ohne rote Fehler; ≥ 60 FPS.

---

## Phase 2 und 3 (Woche 7–12): Überblick

| Woche | Aufgabe | Kern-Schnittstelle | Abnahme |
|---|---|---|---|
| 7 | Tag/Nacht + Wetter (UMSP-Wettermanager migrieren oder ✅ Weather System), Kopplung an `AC_AshTemperature` | `BP_AshWeatherManager` (GameState, repliziert): `GetTimeOfDay() → float`, `GetWeatherState() → Enum`, `GetTemperatureModifier() → float` | Nacht kalt, Regen senkt Temperatur, Fackel wärmt; Koop synchron |
| 8 | Level, Mini-Skilltree (3 Zweige × 3), 2 Zauber (Feuerball, Heilung; Mega Magic VFX ✅), Mana | ESRPG `DT_Skills`, `DT_Abilities`, Zauberbuch-UI | XP durch Kampf und Crafting, Level-Up, Feuerball trifft Wolf, Heilung im Koop auf Mitspieler |
| 9 | Siedlung (3 NPCs, Händler), Prolog-Quest (3 Schritte), Koop-Abstimmung `WBP_AshVote`, deutsche Texte | ESRPG `DT_Dialogues`, Quest-Task-Komponenten; `AC_AshVote` (GameState): `StartVote(QuestId, Options)`, `OnVoteResolved` | Quest annehmen, Entscheidung per Abstimmung, Belohnung; Texte deutsch |
| 10 | Dritter Gegnertyp, Boss (Werwolf ✅ oder Skelett-Ritter ✅) mit 2 Phasen, Arena, Unikat-Belohnung | Behavior Tree mit Phasenwechsel bei 50 % HP | Boss besiegbar zu zweit in 3–5 Minuten |
| 11 | Steam-Beitritt über Freundesliste, Speichern im Koop, Performance-Pass (Nanite, Lumen, LODs, HLOD), alle Tests grün | ESRPG-Sessions; `stat unit`, `stat gpu` | Zwei PCs über Steam verbunden; ≥ 60 FPS Host |
| 12 | Hauptmenü, Einstellungen, Bugfixes, Freundes-Test 1 Stunde | ESRPG-Menüs | Spec-Erfolgskriterium erfüllt |

## Self-Review (Ergebnis)

- **Spec-Abdeckung:** 3.1–3.3 → Task 1–3; 4.2 Temperatur → Task 10; Statik → Task 13; Ausweichen → Task 11; First Person → Task 8; Abstimmung → Woche 9; Wetter → Woche 7; 4.3 Charakter → Task 7; 4.4 Welt → Task 6 + 12; 4.5 Datenfluss → Task 3 (Export) und alle Tabellenänderungen per CSV/`set_rows`; 4.6 Logging → jede Aufgabe prüft das Log; 5 Roadmap → Phase 0/1 detailliert, 2/3 als Tabelle; 6 Qualität → Checklisten, Functional Tests, Koop-Regel; 7 Risiken → Task 5 Schritt 7, Task 7 Rückfall; 8/9 → nicht Teil dieses Plans.
- **Platzhalter:** Phase 1 nennt bewusst „Kurzform, Details zu Wochenbeginn“ mit festen Schnittstellen und Abnahmen; keine offenen „TBD“.
- **Typ-Konsistenz:** `BPI_AshHeatSource` (Task 9 → Task 10), `BFL_AshCamera.GetActiveCameraTransform` (Task 8), `AC_AshStructuralIntegrity.CanPlace` (Task 13), `AC_AshTemperature.BodyTemperature` (Task 10 → Woche 7) sind jeweils identisch benannt.
- **Review Focus:** alle fünf Zeilen haben ihren Testschritt (Task 1/2/3/4/5/6).
