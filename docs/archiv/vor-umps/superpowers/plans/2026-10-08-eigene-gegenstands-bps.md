# Eigene Gegenstands-BPs – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 12 Hand-Gegenstände und 7 Stationen bekommen je einen eigenen Ash-BP mit allem Sichtbaren drin; die Tabellen zeigen nur noch auf den BP.

**Architecture:** Ash-Kinder der ESRPG-Klassen (Weg 3). Ein Plan-Datei-Modul nennt die 19 Gegenstände; ein Einricht-Skript legt die BPs einmalig an und übernimmt die heutigen Werte (Modell, Griff, Versatz) aus `ash_meshes.csv` / `building_meshes_plan.py` in den BP; danach ist der BP die Quelle. Ein Prüfskript prüft Tabelle (ohne Play) und Ergebnis im Play mit zwei Spielern.

**Tech Stack:** Unreal 5.8 Editor-Python (über `Tools/ue_remote.py` mit dem Engine-Python), Unreal MCP (`unreal-mcp`, Blueprint-DSL) für Graph-Lesen/Überschreiben, Git Bash.

**Spec:** `docs/superpowers/specs/2026-10-08-eigene-gegenstands-bps-design.md`

**Ausführung:** selbst bauen (superpowers:executing-plans, ein Bauer, am Ende ein frischer Prüfer für den ganzen Zweig) – S7even 08.10.; Start erst auf Zuruf. Schätzung 5–7 h in zwei Sitzungen (+1–2 h, falls der Vorab-Test „überschreiben“ ergibt); vorher Unreal-MCP verbinden und mit Chat „Asset-Wechsel“ absprechen.

## Global Constraints

- Editor offen, **kein Play** bei Einricht-Skripten und beim Kompilieren (`LevelEditorSubsystem.is_in_play_in_editor()` vorher prüfen).
- Skripte laufen mit `"G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py <skript> --timeout 300`; Play-Prüfungen mit `Tools/run_check.sh <skript> <TAG>`.
- Tabellen `DT_Items`, `DT_UsableItems`, `DT_BuildingObjects` **nur über CSV** ändern (`export_data_table_to_csv_string` → ändern → `fill_data_table_from_csv_string`), vorher Sicherung nach `Tools/ash_tables/backup/<Tabelle>_ItemBPs_<JJJJMMTT_HHMMSS>.csv`, nachher alle anderen Zeilen unverändert prüfen. Nie MCP-`DataTableTools` (überschreibt Anzeigenamen).
- Geerbte Bauteile nur über `SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(data, child_bp)` ändern; Outer muss die Kindklasse sein (sonst Abbruch, nie die Eltern-Vorlage ändern).
- Nie `set_editor_property` auf Play-Actors; im Play nur lesen.
- `unreal.Rotator` immer mit Schlüsselwörtern (`roll=`, `pitch=`, `yaw=`).
- Keine gebundene unreal-Funktion in einer Python-Variable halten (Absturz beim nächsten Play).
- Höchstens 3 Play-Läufe mit 2 Spielern je Sitzung, Lumen aus.
- Pfade in Python mit Vorwärts-Schrägstrichen.
- Jede Tabellenänderung als Zeile in `docs/reference/esrpg-lehren.md`.
- Ein Chat baut (Absprache mit Chat „Asset-Wechsel“); Git-Tag `vor-item-bps` + Zweig `item-bps` vor Task 1.

## Review Focus

1. **Qualitätszeilen:** `_Gut`/`_Meister`-Zeilen zeigen noch auf die alte Klasse oder tragen noch ein Modell → `check_item_bps.py` Teil 1 prüft alle drei Zeilen je Gegenstand (Task 2, ausgebaut in Task 4).
2. **Mitspieler:** Beim Client fehlt Modell oder Flamme (leere Tabellenspalte wird erst beim Abgleich angewendet) → Teil 2 misst auch in der Client-Welt (Task 2).
3. **Wieder-Ausrüsten:** nach Ablegen/Aufheben oder Wechsel in der Schnellleiste zeigt der Gegenstand das ESRPG-Modell → Teil 2 rüstet jeden Gegenstand zweimal aus (Task 4).
4. **Schon aufgestellte Stationen** im Tal und auf `L_AshTests` behalten ein altes Modell aus einer Karten-Überschreibung → Teil 3 prüft alle platzierten Stationen (Task 6).
5. **Vorschau beim Aufstellen** ist leer oder zeigt das ESRPG-Modell → Teil 2 prüft die Vorschau (Task 3).

---

### Task 1: Vorab-Test (Wegwerf-Probe)

**Files:**
- Create: `Tools/spike_item_bps.py` (Wegwerf, wird am Ende des Tasks gelöscht)
- Create: `docs/analysis/2026-10-09-gegenstands-bps-vorabtest.md`

**Interfaces:**
- Produces: Antworten auf die vier Fragen (Spec §6), dazu: (a) Name der ESRPG-Funktion, die bei Hand-Gegenständen das Modell setzt, (b) dasselbe für Stationen, (c) wie die Aufstell-Vorschau ihr Modell bekommt, (d) Python-Aufruf, mit dem ein Prüfskript im Play einen Gegenstand ausrüstet. Tasks 2–4 lesen diese Datei.

- [ ] **Step 1: Graphen lesen (MCP, nur lesen)**

Skill `unreal-engine-skills-for-claude-code:unreal-mcp` laden. Mit `BlueprintTools.read_graph_dsl` lesen und die Kernstellen in die Analyse-Datei abschreiben (in eigenen Worten):
- `/Game/EasySurvivalRPG/Blueprints/InteractionObjects/UsableItems/Base/BP_UsableItem_Base`: Funktionen `UpdateStaticMesh`, `OnRep_StaticMesh`, `SetStaticMesh`, `UpdateSkeletalMesh`; wer ruft sie, woher kommt der Wert (`DefaultStaticMesh`? Tabellenzeile?), was passiert bei `None`.
- `.../UsableItems/Presets/Torch/BP_UsableItem_Torch`: an welchem Bauteil/Socket hängt `PS_TorchFire`, wo der Ton `SC_Torch_Loop`.
- `.../BuildingObjects/Base/BP_Building_BaseObject`: `OnRep_BuildingObjectHandle`, `SetStaticMesh`, Verwendung von `CorrectMeshTransform`.
- `/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent`: wie die Vorschau entsteht (`SpawnActorFromClass` + `StaticMesh`).
- Aufruf zum Ausrüsten aus der Schnellleiste (z. B. am `BP_PlayerManagerComponent` oder Spieler-Controller) – Name und Parameter notieren.

- [ ] **Step 2: Probe-Skript schreiben**

`Tools/spike_item_bps.py` ändert die Tabellen **nur im Speicher** (nicht speichern) und setzt sie am Ende zurück:

```python
# WEGWERF-PROBE Gegenstands-BPs (Plan 2026-10-08 Task 1). Ändert DT_UsableItems/DT_BuildingObjects nur im Speicher,
# lädt sie am Ende ungespeichert neu. Aufruf: ue_remote.py G:/Game/Tools/spike_item_bps.py --timeout 300
import csv, io, unreal
TAG = "ASH-SPIKE-ITEMBPS"
UT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems"
BT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
def edit(path, row, changes):
    dt = unreal.load_asset(path)
    s = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
    rows = list(csv.reader(io.StringIO(s)))
    head = rows[0]
    for r in rows[1:]:
        if r[0] == row:
            for k, v in changes.items():
                r[head.index(k)] = v
    out = io.StringIO(); csv.writer(out, lineterminator="\n").writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    print(f"{TAG} {path.split('/')[-1]}.{row}: {changes} (nur im Speicher)")
NEUTRAL = "(Rotation=(X=0,Y=0,Z=0,W=1),Translation=(X=0,Y=0,Z=0),Scale3D=(X=1,Y=1,Z=1))"
edit(UT, "Ash_U_Weapon_Torch", {"StaticMesh": "None", "RelativeTransform": NEUTRAL})
edit(BT, "Building_Workbench", {"StaticMesh": "None"})
print(f"{TAG} jetzt Play (2 Spieler) von Hand: Fackel in der Hand ansehen, Werkbank aufstellen (Vorschau + fertig). "
      f"Danach spike_item_bps_reset ausführen.")
```

Und zum Zurücksetzen (gleiche Datei, zweiter Modus über eine Datei-Marke ist unnötig – eigener Einzeiler):

```python
# Tools/spike_item_bps_reset.py (WEGWERF)
import unreal
pk = [unreal.load_package(p) for p in ("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems",
                                        "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")]
unreal.EditorLoadingAndSavingUtils.reload_packages(pk, unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE)
print("ASH-SPIKE-ITEMBPS Tabellen ungespeichert neu geladen")
```

- [ ] **Step 3: Probe laufen lassen und messen**

Vorher den Zustand ohne Änderung notieren (Fackel in der Hand bei Play-Start, Werkbank aufstellen). Dann `spike_item_bps.py`, Play mit 2 Spielern, beobachten und per Python im Play lesen:
- Fackel: `StaticMeshComponent.static_mesh` des ausgerüsteten `BP_UsableItem_Torch`-Actors auf Server **und** Client (`EditorLevelLibrary.get_pie_worlds(False)`; Actors über `GameplayStatics.get_all_actors_of_class`).
- Werkbank: Vorschau beim Aufstellen (Bild `HighResShot 1`) und fertiges Objekt (`StaticMeshComponent.static_mesh`, `SkeletalMeshComponent.skeletal_mesh`).
Danach `spike_item_bps_reset.py`; prüfen, dass `git status` beide Tabellen **nicht** als geändert zeigt.

- [ ] **Step 4: Ergebnis aufschreiben**

`docs/analysis/2026-10-09-gegenstands-bps-vorabtest.md` mit: die vier Fragen, je Antwort Ja/Nein mit Messwert; Funktionsnamen (a)–(c); Ausrüst-Aufruf (d); daraus die **Entscheidung je Gruppe**:
- Hand: „Modell-Spalte leer reicht“ **oder** „Funktion `<Name>` im Kind überschreiben (leer lassen, wenn `AshKeepOwnMesh` = true)“.
- Stationen: dasselbe; Vorschau: „liest Modell aus der Tabelle → Modell-Spalte bleibt als Vorschau-Quelle befüllt (gleiches Modell wie im BP, Prüfskript vergleicht beide)“ **oder** „Vorschau nutzt die Klasse → Spalte leer“.
- `AC_AshShowStaticMesh`: „kann weg“ **oder** „bleibt“.

- [ ] **Step 5: Aufräumen und Commit**

```bash
rm Tools/spike_item_bps.py Tools/spike_item_bps_reset.py
git add docs/analysis/2026-10-09-gegenstands-bps-vorabtest.md
git commit -m "Gegenstands-BPs Task 1: Vorab-Test (Fackel, Werkbank) – Ergebnis und Entscheidungen"
```

---

### Task 2: Plan-Datei, Einricht-Skript, Prüfskript – an der Fackel

**Files:**
- Create: `Tools/item_bps_plan.py`
- Create: `Tools/setup_item_bps.py`
- Create: `Tools/archiv-altes-ash/check_item_bps.py`

**Interfaces:**
- Consumes: Entscheidungen aus `docs/analysis/2026-10-09-gegenstands-bps-vorabtest.md`.
- Produces:
  - `item_bps_plan.py` definiert `HAND` (dict Gegenstand → `dict(bp, parent, src, rows, mesh, loc, rot, scale)`; `scale` immer Liste mit 3 Werten, `parent` None = aus `src` auflösen) und `STATIONS` (dict Zeile → `dict(bp, mesh, loc, rot, scale)`), dazu `NEUTRAL_UT` (CSV-Text neutraler Transform) und `PREVIEW_FROM_TABLE` (bool, aus dem Vorab-Test).
  - `setup_item_bps.py [Name …]` legt fehlende BPs an, übernimmt Startwerte **nur beim Anlegen**, setzt die Tabellenzeilen. Mit `--force` überschreibt es BP-Werte (nur für Wiederholung im Bau).
  - `check_item_bps.py`, Tag `ASH-ITEMBPCHECK`: Teil 1 Tabelle, Teil 2 Play.

- [ ] **Step 1: Plan-Datei schreiben (zunächst nur die Fackel)**

```python
# Gegenstands-BPs (Spec docs/superpowers/specs/2026-10-08-eigene-gegenstands-bps-design.md). Liste der Gegenstände mit eigenem BP.
# Startwerte (Modell, Griff, Versatz) kommen nur beim ANLEGEN aus ash_meshes.csv / building_meshes_plan.py – danach ist der BP
# die Quelle (Modell, Griff, Flamme, Licht im BP ändern, nicht hier).
import csv
_U = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/UsableItems"
_csv = {r["row"]: r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_meshes.csv", encoding="utf-8")) if r.get("row")}
NEUTRAL_UT = "(Rotation=(X=0.000000,Y=-0.000000,Z=0.000000,W=1.000000),Translation=(X=0.000000,Y=0.000000,Z=0.000000),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))"


def _hand(name, row, parent=None, quality=True):
    # parent None = Klasse der ESRPG-Vorlagezeile src_usable in DT_UsableItems (löst setup_item_bps.py auf)
    r = _csv[row]
    rows = [f"Ash_U_{row}"] + ([f"Ash_U_{row}_Gut", f"Ash_U_{row}_Meister"] if quality else [])
    s = float(r["scale"] or 1)
    return dict(bp=f"/Game/Ash/Items/{name}/BP_Ash{name}", parent=parent, src=r["src_usable"], rows=rows, mesh=r["usable"],
                loc=[float(v) for v in (r["offset"] or "0 0 0").split()],
                rot=[float(v) for v in (r["rot"] or "0 0 0").split()], scale=[s, s, s])


HAND = {
    "Torch": _hand("Torch", "Weapon_Torch", f"{_U}/Presets/Torch/BP_UsableItem_Torch", quality=False),
}
STATIONS = {}
PREVIEW_FROM_TABLE = False   # laut Vorab-Test (Task 1): True = Aufstell-Vorschau liest das Modell aus DT_BuildingObjects
```

- [ ] **Step 2: Prüfskript Teil 1 schreiben (Tabelle, ohne Play)**

```python
# Prüfung Gegenstands-BPs (Plan 2026-10-08). Teil 1 ohne Play: jede Zeile aus item_bps_plan zeigt auf den Ash-BP, Modell-Spalten
# leer (bzw. laut Vorab-Test als Vorschau-Quelle gleich dem BP-Modell), Versatz neutral; der BP hat ein Modell.
# Teil 2 (Play, 2 Spieler): siehe unten. Aufruf: Tools/run_check.sh Tools/archiv-altes-ash/check_item_bps.py ASH-ITEMBPCHECK
import csv, io, unreal
TAG = "ASH-ITEMBPCHECK"
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read())
errs = []


def err(t):
    errs.append(t); print(f"{TAG} FEHLER {t}")


def table(path):
    dt = unreal.load_asset(path)
    return {r["---"]: r for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}


def cls_ref(bp):
    n = bp.split("/")[-1]
    return f"/Script/Engine.BlueprintGeneratedClass'{bp}.{n}_C'"


def bp_mesh(bp):
    cdo = unreal.get_default_object(unreal.load_asset(bp).generated_class())
    for c in cdo.get_components_by_class(unreal.StaticMeshComponent):
        if c.get_name() in ("AshMesh", "StaticMeshComponent", "StaticMesh") and c.static_mesh:
            return c.static_mesh
    return None


ut = table("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems")
for name, p in HAND.items():
    if not unreal.EditorAssetLibrary.does_asset_exist(p["bp"]):
        err(f"{name}: BP fehlt {p['bp']}"); continue
    if bp_mesh(p["bp"]) is None:
        err(f"{name}: BP hat kein Modell")
    for row in p["rows"]:
        r = ut.get(row)
        if not r:
            err(f"{name}: Zeile {row} fehlt"); continue
        if r["UsableItemClass"] != cls_ref(p["bp"]):
            err(f"{row}: Klasse {r['UsableItemClass']} statt {p['bp']}")
        if r["StaticMesh"] not in ("", "None"):
            err(f"{row}: StaticMesh noch gesetzt ({r['StaticMesh']})")
        if r["RelativeTransform"] != NEUTRAL_UT:
            err(f"{row}: Versatz nicht neutral")
print(f"{TAG} Teil 1: {len(HAND)} Hand-Gegenstände, {len(STATIONS)} Stationen geprüft")
```

(`STATIONS`-Prüfung kommt in Task 3, Teil 2 in Step 6.)

- [ ] **Step 3: Teil 1 laufen lassen – muss scheitern**

Run: `"G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py G:/Game/Tools/archiv-altes-ash/check_item_bps.py --timeout 120`
Expected: `ASH-ITEMBPCHECK FEHLER Torch: BP fehlt /Game/Ash/Items/Torch/BP_AshTorch`

- [ ] **Step 4: Einricht-Skript schreiben**

```python
# Gegenstands-BPs anlegen (Plan 2026-10-08). Legt fehlende BPs aus item_bps_plan.py an (Kind der ESRPG-Klasse), übernimmt die
# Startwerte NUR beim Anlegen (oder mit --force), setzt die Tabellenzeilen (Klasse = Ash-BP, Modell leer, Versatz neutral).
# Aufruf: ue_remote.py "G:/Game/Tools/setup_item_bps.py [Name …] [--force]" --timeout 300   (Editor offen, kein Play)
import csv, io, sys, time, unreal
TAG = "ASH-ITEMBPS"
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read())
args = [a for a in sys.argv[1:] if not a.startswith("--")]
FORCE = "--force" in sys.argv
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
STAMP = time.strftime("%Y%m%d_%H%M%S")


def comps_of(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, d))
    return out


def own(bp, comps, name):
    o = sdl.get_object_for_blueprint(comps[name][1], bp)
    if o.get_outer().get_name() != bp.generated_class().get_name():
        raise RuntimeError(f"{TAG} {bp.get_name()}: Vorlage {name} gehört {o.get_outer().get_name()} – abgebrochen")
    return o


def src_class(src):
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems")
    rows = {r["---"]: r for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}
    ref = rows[src]["UsableItemClass"]            # /Script/Engine.BlueprintGeneratedClass'/Game/…/BP_X.BP_X_C'
    return ref.split("'")[1].rsplit(".", 1)[0]    # -> /Game/…/BP_X


def make_bp(path, parent):
    folder, name = path.rsplit("/", 1)
    if eal.does_asset_exist(path):
        return unreal.load_asset(path), False
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(parent).generated_class())
    unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, None, f)
    print(f"{TAG} {name} angelegt (Kind von {parent.split('/')[-1]})")
    return unreal.load_asset(path), True


def place(m, p):
    rr, pp, yy = p["rot"]
    m.set_editor_property("static_mesh", unreal.load_asset(p["mesh"]))
    m.set_editor_property("relative_location", unreal.Vector(*p["loc"]))
    m.set_editor_property("relative_rotation", unreal.Rotator(roll=rr, pitch=pp, yaw=yy))
    m.set_editor_property("relative_scale3d", unreal.Vector(*p["scale"]))


def set_rows(path, changes_by_row):
    dt = unreal.load_asset(path)
    s = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
    open(f"G:/Game/Tools/ash_tables/backup/{path.split('/')[-1]}_ItemBPs_{STAMP}.csv", "w", encoding="utf-8").write(s)
    rows = list(csv.reader(io.StringIO(s)))
    head, before = rows[0], {r[0]: list(r) for r in rows[1:]}
    for r in rows[1:]:
        for k, v in changes_by_row.get(r[0], {}).items():
            r[head.index(k)] = v
    out = io.StringIO(); csv.writer(out, lineterminator="\n").writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    after = {r[0]: r for r in csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}
    for k, r in before.items():
        if k not in changes_by_row and after.get(k) != r:
            raise RuntimeError(f"{TAG} {path}: fremde Zeile {k} verändert – Sicherung {STAMP} einspielen")
    eal.save_asset(path, only_if_is_dirty=False)
    print(f"{TAG} {path.split('/')[-1]}: {len(changes_by_row)} Zeilen gesetzt, Sicherung {STAMP}")


ut_changes = {}
for name, p in HAND.items():
    if args and name not in args:
        continue
    bp, new = make_bp(p["bp"], p["parent"] or src_class(p["src"]))
    comps = comps_of(bp)
    if new or FORCE:
        mesh_comp = "AshMesh" if "AshMesh" in comps else "StaticMeshComponent"
        m = own(bp, comps, mesh_comp)
        place(m, p)
        m.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        if "SkeletalMeshComponent" in comps:
            own(bp, comps, "SkeletalMeshComponent").set_editor_property("skeletal_mesh_asset", None)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {name}: gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)} ({'neu' if new else 'vorhanden'})")
    cls = f"/Script/Engine.BlueprintGeneratedClass'{p['bp']}.{p['bp'].split('/')[-1]}_C'"
    for row in p["rows"]:
        ut_changes[row] = {"UsableItemClass": cls, "StaticMesh": "None", "RelativeTransform": NEUTRAL_UT}
if ut_changes:
    set_rows("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems", ut_changes)
```

Hinweis Bogen (Task 4): `BP_AshBow` hat schon `AshMesh`, dort bleibt das Skelett (Sehne/Pfeil) – das Skript leert `SkeletalMeshComponent` nur, wenn der BP **neu** ist; `BP_AshBow` ist vorhanden, wird also nicht angefasst.

- [ ] **Step 5: Fackel einrichten und Teil 1 grün**

Run: `… Tools/ue_remote.py "G:/Game/Tools/setup_item_bps.py Torch" --timeout 300`, dann Teil 1 wie Step 3.
Expected: `ASH-ITEMBPCHECK Teil 1: 1 Hand-Gegenstände, 0 Stationen geprüft`, keine FEHLER-Zeile.
Ergab der Vorab-Test „Funktion überschreiben“: jetzt im `BP_AshTorch` mit MCP die dort genannte Funktion als Override anlegen (Muster aus `unreal-mcp-howto`: `add_function_graph` mit dem geerbten Namen; Inhalt leer = Modell aus dem BP bleibt), kompilieren mit `warnings_as_errors`.

- [ ] **Step 6: Flamme, Licht, Ton im BP_AshTorch**

Im Editor (MCP/Python, kein Play): geerbtes `PS_TorchFire` an das Ende der Flamme setzen. Lage aus dem Modell berechnen und als feste Bauteil-Lage speichern:

```python
# einmalig im Editor (ue_remote): Flamme an die Spitze des Fackel-Modells
import unreal
bp = unreal.load_asset("/Game/Ash/Items/Torch/BP_AshTorch")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); sdl = unreal.SubobjectDataBlueprintFunctionLibrary
comps = {}
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h); o = sdl.get_associated_object(d)
    if o is not None:
        comps.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), d)
mesh = unreal.load_asset("/Game/Ash/Items/Torch/SM_AshTorch_Burning_001")
b = mesh.get_bounding_box()
tip = unreal.Vector((b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2, b.max.z)   # Spitze = oberes Ende in Modell-Koordinaten
fire = sdl.get_object_for_blueprint(comps["PS_TorchFire"], bp)
assert fire.get_outer().get_name() == bp.generated_class().get_name()
fire.set_editor_property("relative_location", tip)
print("ASH-ITEMBPS Flamme", tip)
```

Liegt `PS_TorchFire` laut Vorab-Test an einem anderen Elternteil als dem Modell-Bauteil, `tip` in dessen Raum umrechnen oder das Feuer per `sds.attach_subobject` an das Modell-Bauteil hängen. Licht: neues `PointLightComponent` „AshLight“ als Kind des Feuers (Lage 0/0/10, Farbe 255/170/90, Intensität 1500 cd, Radius 900, Schatten aus); falls ESRPG schon ein Licht hat, dieses nehmen. Ton `SC_Torch_Loop` bleibt (geerbt). Kompilieren, speichern.

- [ ] **Step 7: Prüfskript Teil 2 (Play, 2 Spieler) für Hand-Gegenstände**

An `check_item_bps.py` anhängen. Ausrüsten mit dem Aufruf aus dem Vorab-Test (d); `EQUIP` unten auf diesen Aufruf setzen:

```python
# --- Teil 2 (Play, 2 Spieler): jeden Gegenstand zweimal ausrüsten, Modell + Flamme in Server- und Client-Welt ---
import time
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
results = {}


def worlds():
    return list(unreal.EditorLevelLibrary.get_pie_worlds(False))


def held_actor(world, bp_path):
    cls = unreal.load_asset(bp_path).generated_class()
    a = list(unreal.GameplayStatics.get_all_actors_of_class(world, cls))
    return a[0] if a else None


def check_hand(name, p):
    for w in worlds():
        a = held_actor(w, p["bp"])
        if a is None:
            err(f"{name}: kein ausgerüsteter Actor in {w.get_name()}"); continue
        ms = [c.static_mesh for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh and c.is_visible()]
        if not ms or any("/EasySurvivalRPG/" in m.get_path_name() for m in ms):
            err(f"{name}: Modell in {w.get_name()} = {[m.get_path_name() for m in ms]}")
        if name == "Torch":
            fire = [c for c in a.get_components() if c.get_name() == "PS_TorchFire"]
            mesh = [c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh][0]
            top = mesh.bounds.origin.z + mesh.bounds.box_extent.z
            if not fire or abs(fire[0].get_world_location().z - top) > 8:
                err(f"Torch: Flamme {fire[0].get_world_location().z if fire else None:.1f} statt Spitze {top:.1f} ({w.get_name()})")
```

Steuerung des Ablaufs (Play starten, je Gegenstand `EQUIP(name)` zweimal mit 2 s Abstand, `check_hand` nach 1,5 s, Urteil `PASSED`/`FAILED`) nach dem Muster von `Tools/archiv-altes-ash/check_building_meshes.py` Teil 2 (Slate-Tick-Callback, `editor_request_begin_play`, Urteil ins Log mit Tag).

- [ ] **Step 8: Play-Prüfung laufen lassen**

Run: `Tools/run_check.sh Tools/archiv-altes-ash/check_item_bps.py ASH-ITEMBPCHECK`
Expected: `ASH-ITEMBPCHECK PASSED` (Fackel in Server- und Client-Welt mit `SM_AshTorch_Burning_001`, Flamme ≤ 8 cm von der Spitze).

- [ ] **Step 9: Doku + Commit**

`docs/reference/esrpg-lehren.md`: Zeile „2026-10-09 | DT_UsableItems | `Ash_U_Weapon_Torch`: UsableItemClass → `BP_AshTorch`, StaticMesh leer, RelativeTransform neutral; Modell/Flamme/Licht im BP | Gegenstands-BPs Task 2 (Flamme an der Spitze)“.

```bash
git add Tools/item_bps_plan.py Tools/setup_item_bps.py Tools/archiv-altes-ash/check_item_bps.py docs/reference/esrpg-lehren.md Ash/Content/Ash/Items/Torch/BP_AshTorch.uasset Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems.uasset Tools/ash_tables/backup/DT_UsableItems_ItemBPs_*.csv
git commit -m "Gegenstands-BPs Task 2: BP_AshTorch (Flamme an der Spitze, Licht), Einricht- und Prüfskript"
```

---

### Task 3: Stationen und Möbel (7)

**Files:**
- Modify: `Tools/item_bps_plan.py` (STATIONS füllen)
- Modify: `Tools/setup_item_bps.py` (Stationen-Zweig)
- Modify: `Tools/archiv-altes-ash/check_item_bps.py` (Teil 1 + 2 für Stationen)
- Modify (Asset): `BP_AshWorkbench`, `BP_AshChest`, `BP_AshFlag`, `BP_AshWallTorch`, `BP_AshBed`, `BP_AshCampfire`, `BP_AshBedroll` in `Ash/Content/Ash/Items/`; `DT_BuildingObjects`

**Interfaces:**
- Consumes: `HAND`, `set_rows`, `own`, `comps_of`, `place` aus Task 2; Vorab-Test (Vorschau-Quelle, `AC_AshShowStaticMesh`).
- Produces: `STATIONS` vollständig; Prüfskript Teil 2 „Stationen“.

- [ ] **Step 1: STATIONS in der Plan-Datei**

```python
exec(open("G:/Game/Tools/archiv-altes-ash/building_meshes_plan.py", encoding="utf-8").read())   # liefert PLAN (Startwerte Block B)


def _station(row, bp):
    # PLAN-Schlüssel: mesh, offset, rot (Roll Pitch Yaw), scale (3 Werte) = bisheriger CorrectMeshTransform der Tabelle
    p = PLAN[row]
    return dict(bp=f"/Game/Ash/Items/{bp}", mesh=p["mesh"], loc=list(p["offset"]), rot=list(p["rot"]), scale=list(p["scale"]))


STATIONS = {
    "Building_Workbench": _station("Building_Workbench", "BP_AshWorkbench"),
    "Building_Chest": _station("Building_Chest", "BP_AshChest"),
    "Building_Totem": _station("Building_Totem", "BP_AshFlag"),
    "Building_Decoration_Wall_Torch": _station("Building_Decoration_Wall_Torch", "BP_AshWallTorch"),
    "Building_Bed": _station("Building_Bed", "BP_AshBed"),
    "Building_Campfire": _station("Building_Campfire", "BP_AshCampfire"),
    "Ash_Bedroll": _station("Ash_Bedroll", "BP_AshBedroll"),
}
```

Alle 7 Zeilen stehen in `PLAN` (Bett `bed_low` mit Maßstab 0,025; Schlafrolle 11 cm hoch, 90° gedreht). Vor dem Einrichten mit der aktuellen Tabelle vergleichen (`StaticMesh`, `CorrectMeshTransform` je Zeile ausgeben): weicht sie von `PLAN` ab (Handtest-Nachjustierung), gilt die Tabelle – Wert in `PLAN` nachziehen.

- [ ] **Step 2: Prüfung Teil 1 für Stationen ergänzen – muss scheitern**

```python
bt = table("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
NEUTRAL_BT = "(Rotation=(X=0.000000,Y=-0.000000,Z=0.000000,W=1.000000),Translation=(X=0.000000,Y=0.000000,Z=0.000000),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))"
PREVIEW_FROM_TABLE = False   # laut Vorab-Test setzen
for row, p in STATIONS.items():
    r = bt.get(row)
    if not r:
        err(f"{row}: Zeile fehlt"); continue
    if r["Class"] != cls_ref(p["bp"]):
        err(f"{row}: Klasse {r['Class']}")
    m = bp_mesh(p["bp"])
    if m is None or "/EasySurvivalRPG/" in m.get_path_name():
        err(f"{row}: BP-Modell {m.get_path_name() if m else None}")
    want = f"/Script/Engine.StaticMesh'{m.get_path_name()}'" if (PREVIEW_FROM_TABLE and m) else ""
    if r["StaticMesh"] not in (want, "None" if not want else want):
        err(f"{row}: StaticMesh-Spalte {r['StaticMesh']} (erwartet {'BP-Modell als Vorschau' if want else 'leer'})")
    if r["CorrectMeshTransform"] != NEUTRAL_BT:
        err(f"{row}: CorrectMeshTransform nicht neutral")
    cdo = unreal.get_default_object(unreal.load_asset(p["bp"]).generated_class())
    for sk in cdo.get_components_by_class(unreal.SkeletalMeshComponent):
        if sk.get_skeletal_mesh_asset():
            err(f"{row}: Skelett-Modell im BP {sk.get_skeletal_mesh_asset().get_name()}")
```

Run Teil 1. Expected: FEHLER für alle 7 (Modell-Spalte gesetzt, Versatz nicht neutral, ESRPG-Modell im BP).

- [ ] **Step 3: Stationen-Zweig im Einricht-Skript**

```python
bt_changes = {}
for row, p in STATIONS.items():
    if args and row not in args:
        continue
    bp = unreal.load_asset(p["bp"])
    comps = comps_of(bp)
    if FORCE or "--stations" in sys.argv:
        m = own(bp, comps, "StaticMesh" if "StaticMesh" in comps else "StaticMeshComponent")
        place(m, p)
        for n in ("SkeletalMesh", "SkeletalMeshComponent"):
            if n in comps:
                own(bp, comps, n).set_editor_property("skeletal_mesh_asset", None)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {row}: {bp.get_name()} gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}")
    mesh_cell = f"/Script/Engine.StaticMesh'{p['mesh']}.{p['mesh'].split('/')[-1]}'" if PREVIEW_FROM_TABLE else "None"
    bt_changes[row] = {"StaticMesh": mesh_cell, "CorrectMeshTransform": NEUTRAL_UT}
if bt_changes:
    set_rows("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects", bt_changes)
```

`PREVIEW_FROM_TABLE` steht in `item_bps_plan.py` (Task 2) und wird jetzt laut Vorab-Test gesetzt; im Prüfskript die lokale Zeile `PREVIEW_FROM_TABLE = False` aus Step 2 wieder entfernen, damit beide denselben Wert lesen. Bauteilnamen der Stations-BPs (`StaticMesh`/`SkeletalMesh` bei ESRPG-Bauobjekten) vorher mit `comps_of` ausgeben und die Namen im Code bestätigen.

- [ ] **Step 4: Ausführen, Teil 1 grün**

Run: `… setup_item_bps.py --stations`, dann Teil 1.
Expected: keine FEHLER-Zeile für die 7 Stationen.

- [ ] **Step 5: Überschreiben falls nötig + AC_AshShowStaticMesh**

Laut Vorab-Test: setzt ESRPG beim Aufstellen das Modell aus der (jetzt leeren) Spalte → in `BP_AshWorkbench` … `BP_AshBedroll` die genannte Funktion überschreiben (MCP, Inhalt: Eltern-Aufruf nicht übernehmen, nur das Nicht-Modell-Verhalten nachbauen, das der Vorab-Test beschreibt). Kann `AC_AshShowStaticMesh` weg: Bauteil aus `BP_AshWorkbench` und `BP_AshChest` entfernen (`sds.k2_remove_subobject`), das Asset `Ash/Content/Ash/Items/AC_AshShowStaticMesh.uasset` bleibt bis Task 6 (Referenzen prüfen, dann löschen).

- [ ] **Step 6: Teil 2 für Stationen (Play)**

An `check_item_bps.py` anhängen – Muster `check_building_meshes.py` Teil 2: je Station einen Actor mit `BuildingObjectHandle` + `Built` nahe der Figur erzeugen; nach 1,5 s in Server- und Client-Welt: sichtbares `StaticMesh` = BP-Modell (kein `/EasySurvivalRPG/`), Skelett leer. Vorschau: über den Aufstell-Weg aus dem Vorab-Test (c) die Vorschau der Werkbank erzeugen und prüfen, dass ihr Modell = BP-Modell ist.

Run: `Tools/run_check.sh Tools/archiv-altes-ash/check_item_bps.py ASH-ITEMBPCHECK` → `PASSED`.
Danach auch `Tools/run_check.sh Tools/archiv-altes-ash/check_building_meshes.py ASH-BUILDMESHCHECK` – Erwartungen dort für die 7 Zeilen an „Modell aus dem BP, Spalte leer/Vorschau“ anpassen, bis `PASSED`.

- [ ] **Step 7: Doku + Commit**

`docs/reference/esrpg-lehren.md`: eine Zeile „DT_BuildingObjects: 7 Zeilen StaticMesh leer (bzw. Vorschau-Quelle), CorrectMeshTransform neutral; Modell/Versatz im Ash-BP“.

```bash
git add Tools/item_bps_plan.py Tools/setup_item_bps.py Tools/archiv-altes-ash/check_item_bps.py Tools/archiv-altes-ash/check_building_meshes.py docs/reference/esrpg-lehren.md Ash/Content/Ash/Items/BP_Ash*.uasset Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects.uasset Tools/ash_tables/backup/DT_BuildingObjects_ItemBPs_*.csv
git commit -m "Gegenstands-BPs Task 3: 7 Stationen tragen Modell und Versatz im BP"
```

---

### Task 4: Übrige 11 Hand-Gegenstände

**Files:**
- Modify: `Tools/item_bps_plan.py` (HAND ergänzen)
- Create (Assets): `/Game/Ash/Items/<Name>/BP_Ash<Name>` für Knife, SharpStone, StoneHatchet, StonePickaxe, StoneShovel, Mallet, MetalHatchet, MetalPickaxe, Shovel, WoodenSpear; vorhanden: `BP_AshBow`
- Modify: `DT_UsableItems`

**Interfaces:**
- Consumes: `_hand`, `setup_item_bps.py`, `check_item_bps.py` (Task 2).
- Produces: `HAND` vollständig (12).

- [ ] **Step 1: Zeilen prüfen**

Elternteil je Gegenstand = Klasse der ESRPG-Vorlagezeile (`src_usable` in `ash_meshes.csv`), das löst `setup_item_bps.py` über `src_class()` selbst auf. Vorher prüfen, welche `Ash_U_`-Zeilen existieren (Qualitätsstufen):

```python
import csv, io, unreal
dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems")
rows = {r["---"]: r for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}
print(sorted(k for k in rows if k.startswith("Ash_U_")))
```

- [ ] **Step 2: HAND ergänzen**

```python
HAND.update({
    "Knife": _hand("Knife", "Ash_Knife"),
    "SharpStone": _hand("SharpStone", "Tool_SharpStone", quality=False),
    "StoneHatchet": _hand("StoneHatchet", "Tool_StoneHatchet"),
    "StonePickaxe": _hand("StonePickaxe", "Tool_StonePickaxe"),
    "StoneShovel": _hand("StoneShovel", "Tool_StoneShovel"),
    "Mallet": _hand("Mallet", "Tool_Mallet"),
    "MetalHatchet": _hand("MetalHatchet", "Tool_MetalHatchet"),
    "MetalPickaxe": _hand("MetalPickaxe", "Tool_MetalPickaxe"),
    "Shovel": _hand("Shovel", "Tool_Shovel"),
    "Bow": dict(_hand("Bow", "Weapon_Bow"), bp="/Game/Ash/Items/BP_AshBow"),
    "WoodenSpear": _hand("WoodenSpear", "Weapon_WoodenSpear"),
})
```

Fehlt laut Step 1 bei einem Gegenstand eine `_Gut`/`_Meister`-Zeile, dort `quality=False` setzen.

- [ ] **Step 3: Teil 1 – muss scheitern**

Run Teil 1. Expected: FEHLER „BP fehlt“ für 10 Gegenstände, „Klasse …“ für die Bogen-Zeilen falls abweichend.

- [ ] **Step 4: Einrichten**

Run: `… setup_item_bps.py Knife SharpStone StoneHatchet StonePickaxe StoneShovel Mallet MetalHatchet MetalPickaxe Shovel Bow WoodenSpear`
Falls der Vorab-Test „überschreiben“ ergab: in jedem neuen BP dieselbe Funktion wie bei der Fackel überschreiben (gleicher Inhalt).

- [ ] **Step 5: Teil 1 grün, Teil 2 (Play) grün**

Teil 2 rüstet jeden Gegenstand **zweimal** aus (Review Focus 3) und misst in Server- und Client-Welt.
Run: `Tools/run_check.sh Tools/archiv-altes-ash/check_item_bps.py ASH-ITEMBPCHECK` → `PASSED`.
Griffhaltung (Messer 13 cm, Beil/Hacke 90°) ist aus `ash_meshes.csv` übernommen; Abweichungen sieht S7even im Handtest (Task 6) und stellt sie im BP nach.

- [ ] **Step 6: Doku + Commit**

`docs/reference/esrpg-lehren.md`: Zeile „DT_UsableItems: Ash_U_*-Zeilen der 11 Gegenstände → Ash-BPs, Modell leer, Versatz neutral“.

```bash
git add Tools/item_bps_plan.py docs/reference/esrpg-lehren.md Ash/Content/Ash/Items Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems.uasset Tools/ash_tables/backup/DT_UsableItems_ItemBPs_*.csv
git commit -m "Gegenstands-BPs Task 4: 11 Hand-Gegenstände mit eigenem BP"
```

---

### Task 5: Werkzeuge umstellen

**Files:**
- Modify: `Tools/ash_tables/apply_meshes.py`
- Modify: `Tools/ash_tables/apply_building_meshes.py`
- Delete: `Tools/setup_hand_classes.py` (ersetzt durch `setup_item_bps.py`)
- Modify: `Tools/archiv-altes-ash/render_icons.py`, `Tools/archiv-altes-ash/check_icons.py`
- Modify: `Tools/ash_tables/ash_meshes.csv` (Kopfkommentar), `Tools/archiv-altes-ash/building_meshes_plan.py` (Kopfkommentar)

**Interfaces:**
- Consumes: `HAND`, `STATIONS` aus `item_bps_plan.py`.

- [ ] **Step 1: apply_meshes.py überspringt Hand-Teil der BP-Gegenstände**

Am Anfang nach dem Einlesen der CSV:

```python
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read())
BP_ROWS = {row for p in HAND.values() for row in p["rows"]}   # Ash_U_*-Zeilen gehören dem BP
```

und dort, wo die `Ash_U_<row>`-Zeile geschrieben wird:

```python
if f"Ash_U_{r['row']}" in BP_ROWS:
    print(f"ASH-MESHES {r['row']}: Hand-Modell im BP – nur Drop gesetzt")
    # Drop-Modell weiter setzen, Ash_U_-Zeile NICHT anfassen
```

`--check` erwartet für diese Zeilen nur noch das Drop-Modell.

- [ ] **Step 2: apply_building_meshes.py überspringt die 7 Stationen**

```python
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read())
SKIP = set(STATIONS)   # Modell und Versatz stehen im BP
```

In der Zeilen-Schleife `if row in SKIP: continue` mit Ausgabe „Modell im BP“.

- [ ] **Step 3: Symbole aus dem BP**

`render_icons.py` und `check_icons.py`: für Zeilen aus `STATIONS` das Modell über `bp_mesh(p["bp"])` (Funktion aus `check_item_bps.py` hierher kopieren) statt aus `PLAN[row]["mesh"]`. Hand-Gegenstände rendern weiter das Drop-Modell (unverändert).

- [ ] **Step 4: Prüfen**

Run: `… ue_remote.py "G:/Game/Tools/ash_tables/apply_meshes.py --check"`, `… apply_building_meshes.py --dry`, `… check_icons.py` – alle ohne Fehler; `apply_building_meshes.py --dry` meldet für die 7 Zeilen „Modell im BP“ und keine Änderung.

- [ ] **Step 5: Kopfkommentare + Commit**

In `ash_meshes.csv` (erste Kommentarzeile im Begleittext von `apply_meshes.py`) und `building_meshes_plan.py`: „Für die Gegenstände in `Tools/item_bps_plan.py` sind `usable`/`rot`/`offset`/`scale` bzw. `mesh`/Versatz nur Startwerte von damals; Quelle ist der BP.“

```bash
git rm Tools/setup_hand_classes.py
git add Tools/ash_tables/apply_meshes.py Tools/ash_tables/apply_building_meshes.py Tools/archiv-altes-ash/render_icons.py Tools/archiv-altes-ash/check_icons.py Tools/archiv-altes-ash/building_meshes_plan.py
git commit -m "Gegenstands-BPs Task 5: Werkzeuge lesen Modelle aus dem BP, setup_hand_classes ersetzt"
```

---

### Task 6: Platzierte Stationen, Gesamtprüfung, Handtest, Doku

**Files:**
- Modify: `Tools/archiv-altes-ash/check_item_bps.py` (Teil 3: platzierte Stationen)
- Modify (Karten, nur falls nötig): `Ash/Content/Ash/World/Maps/L_AshValley.umap`, `Ash/Content/Ash/Dev/Maps/L_AshTests.umap`
- Modify: `docs/anleitungen/editor-einstellungen.md`
- Delete (falls Vorab-Test „kann weg“ und keine Referenzen): `Ash/Content/Ash/Items/AC_AshShowStaticMesh.uasset`

- [ ] **Step 1: Teil 3 – platzierte Stationen (ohne Play)**

```python
# --- Teil 3: Stationen in den Karten tragen kein eigenes (altes) Modell ---
for mp in ("/Game/Ash/Dev/Maps/L_AshTests", "/Game/Ash/World/Maps/L_AshValley"):
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(mp)
    for row, p in STATIONS.items():
        cls = unreal.load_asset(p["bp"]).generated_class()
        for a in unreal.GameplayStatics.get_all_actors_of_class(unreal.EditorLevelLibrary.get_editor_world(), cls):
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                if c.static_mesh and "/EasySurvivalRPG/" in c.static_mesh.get_path_name():
                    err(f"{mp.split('/')[-1]} {a.get_actor_label()}: altes Modell {c.static_mesh.get_name()}")
```

Vor dem Kartenwechsel auf ungespeicherte Karten prüfen (Muster `check_building_meshes.py`). Bei Treffern: den Actor löschen und neu aus der Klasse an gleicher Stelle und Drehung setzen (Muster `Tools/archiv-altes-ash/swap_placed_buildings.py`), damit keine Karten-Überschreibung des Modells bleibt; Karte speichern. Welt-Partition im Tal: Actors über die geladenen Zellen; vorher mit S7even klären, ob das Tal gespeichert werden darf (ungespeicherte Arbeit von S7even!).

- [ ] **Step 2: Gesamtprüfung**

Run nacheinander (höchstens 3 Play-Läufe mit 2 Spielern): `check_item_bps.py`, `check_building_meshes.py`, `check_icons.py`, `apply_meshes.py --check`, `Tools/archiv-altes-ash/check_crafting.py` (Werkbank/Reparatur-Knopf), `Tools/archiv-altes-ash/check_combat.py`.
Expected: alle `PASSED`.

- [ ] **Step 3: Handtest-Seite**

Testseite als Artifact (Muster `artifact-page-lessons`: Bilder als data-URI, Urteils-Knöpfe je Punkt): je Gegenstand „in der Hand ok?“ (Ich- und Schulter-Sicht), Fackel „Flamme an der Spitze, Licht“, je Station „Vorschau ok? fertig ok?“, „Mitspieler sieht dasselbe?“. Link an S7even.

- [ ] **Step 4: Anleitung**

`docs/anleitungen/editor-einstellungen.md` neuer Abschnitt „Gegenstand ändern: wo stelle ich was ein?“:
- Modell, Griff (Lage/Drehung/Größe des Bauteils `AshMesh` bzw. `StaticMeshComponent`), Flamme (`PS_TorchFire`), Licht (`AshLight`), Ton: im BP `/Game/Ash/Items/<Name>/BP_Ash<Name>` bzw. `/Game/Ash/Items/BP_Ash<Station>`.
- Name, Werte, Stapel, Haltbarkeit, Rezept: `DT_Items` / `DT_Blueprints` (über `Tools/ash_tables`).
- Haltung und Hand-Sockel: `DT_UsableItems` (`EquipmentStance`, `SocketName`).
- Modell am Boden: `DT_Items` → `StaticMeshes` „Drop“.
- Neuer Gegenstand: Eintrag in `Tools/item_bps_plan.py`, dann `setup_item_bps.py <Name>`.

- [ ] **Step 5: Abschluss-Commit**

```bash
git add Tools/archiv-altes-ash/check_item_bps.py docs/anleitungen/editor-einstellungen.md
git commit -m "Gegenstands-BPs Task 6: platzierte Stationen geprüft, Gesamtprüfung, Anleitung"
```

Danach: Gedächtnis-Eintrag (Muster „ein BP je Hand-Gegenstand/Station, Tabelle nur Daten“), Brainstorming-Liste Teil 1 auf erledigt, Teil 3 (Löschrunde alte Gegenstands-Modelle) vormerken.
