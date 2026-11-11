# Brushify-Tal Schritt 1 (spielbar) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Die Brushify-Fantasy-Demokarte wird unverändert (außer Licht-Tausch) als World-Partition-Karte `/Game/Ash/World/Maps/L_AshValley` spielbar. Das alte Tal liegt als `/Game/Ash/Dev/Maps/L_AshValley_Alt` im Archiv.

**Architecture:** Lager-Karte per Datei-Kopie nach Ash, altes Tal per WorldPartitionRenameDuplicateBuilder archivieren, Demo per WorldPartitionConvertCommandlet umwandeln und an den Zielpfad umbenennen. Danach ein Editor-Skript (`Tools/archiv-altes-ash/setup_brushify_valley.py`), das die Systeme aus dem alten Tal per Zwischenablage überträgt (DVS-Himmel, Himmelstreiber, Nebel, Wind) und Spielmodus, Startpunkte, Navigation, Karte und Quest-Steuerung setzt. Alte Tal-Skripte werden vorher auf `L_AshValley_Alt` umgebogen.

**Tech Stack:** UE 5.8 Editor-Python (`Tools/ue_remote.py`), Commandlets (`UnrealEditor-Cmd.exe`, Git Bash mit `MSYS_NO_PATHCONV=1`), robocopy, PIE-Prüfungen über `Tools/run_check.sh`.

**Spec:** `docs/superpowers/specs/2026-10-04-brushify-tal-design.md`

## Global Constraints
- Neuer Kartenpfad genau `/Game/Ash/World/Maps/L_AshValley`; Archiv genau `/Game/Ash/Dev/Maps/L_AshValley_Alt`.
- Demo-Inhalt unverändert lassen. Nur DirectionalLight, SkyLight und ExponentialHeightFog der Demo entfernen; Demo-PostProcessVolume und 7 Demo-Kameras bleiben.
- Keine Grenzen (Blocking Volumes) am Rand: setzt S7even.
- Commandlets nur bei geschlossenem Ash-Editor; andere Claude-Sessions vorher per SendMessage informieren (Sitzungen „Level-Ressourcen und Gestaltung“/„Flusstal“, „P6“).
- Python-Ausgabe in Commandlets nur über `unreal.log_warning`, Log greppen. Git Bash: `export MSYS_NO_PATHCONV=1`.
- Commit-Trailer: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Nur eigene Dateien stagen (nie MH_Ash_M.uasset, docs/konzept/*, docs/roadmap/, Dateien anderer Sessions). Push nur nach S7evens Ja.
- Engine: `E="G:/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"`, Projekt `G:/Game/Ash/Ash.uproject`.

## Review Focus
- Alte Skripte auf neuer Karte: Ein Lauf von z. B. `place_valley_resources.py` muss abbrechen, statt ins Brushify-Tal zu schreiben (Test in Task 2).
- Umwandlung verliert Inhalt: Actors je Klasse und Foliage-Instanzen vorher (Fantasy) = nachher (L_AshValley), Toleranz 0 außer Klassen, die das Commandlet bewusst ersetzt (Test in Task 3).
- Spieler fällt durch den Boden oder erscheint im Wasser/Haus: PlayerStart-Prüfung Boden-Treffer = Landschaft, 1 m darüber (Test in Task 4).
- Wetter oder Nacht ohne Wirkung, weil der Demo-Nebel oder das Demo-Licht doppelt vorhanden ist: genau 1 DirectionalLight-Quelle (DVS), 1 Nebel (Test in Task 4).
- Andere Session baut im alten Tal weiter auf dem neuen Pfad (Wasser-Werkzeug): `build_water_volumes.py` zeigt auf das Archiv (Test in Task 2).

---

### Task 0: Abstimmung und Ausgangslage

**Files:** keine

- [ ] **Step 1:** SendMessage an alle laufenden Sessions (ListAgents): „Brushify-Tal-Umbau: Ich schließe gleich Ash für Commandlets (ca. 30 Min). Ab danach ist `L_AshValley` die Brushify-Karte; das alte Tal heißt `/Game/Ash/Dev/Maps/L_AshValley_Alt`. Bitte keine Tal-Skripte laufen lassen, bis ich ‚fertig‘ melde.“
- [ ] **Step 2:** S7even bitten, den Ash-Editor mit **Don’t Save** zu schließen. Prüfen: `tasklist | grep -c UnrealEditor.exe` → 0 (auch kein Lager-Editor).
- [ ] **Step 3:** `git status --porcelain` notieren; `git restore Ash/Content/EasySurvivalRPG/Blueprints/InteractionObjects/Collectable/BP_Collectable_Base.uasset` (jetzt nicht mehr gesperrt). Erwartet: Datei nicht mehr in `git status`.

### Task 1: Karte vom Lager nach Ash kopieren

**Files:**
- Copy: `G:/AshLager/AshLager/Content/Vendor/Brushify/Maps/Fantasy/Fantasy.umap` → `Ash/Content/Vendor/Brushify/Maps/Fantasy/Fantasy.umap`
- Copy: `.../Fantasy/MaterialOverrides/MI_Landscape.uasset` → gleicher Pfad in Ash
- Test: Verweis-Prüfung (Inline-Python unten)

- [ ] **Step 1: Verweis-Prüfung schreiben und laufen lassen (vorher: muss 2 fehlende melden)**

```bash
cd G:/Game; python - <<'EOF'
import re,os
data=open("G:/AshLager/AshLager/Content/Vendor/Brushify/Maps/Fantasy/Fantasy.umap","rb").read()
paths=sorted(set(m.decode() for m in re.findall(rb"/Game/[A-Za-z0-9_/\-]+", data)))
miss=[p for p in paths if not any(os.path.exists("G:/Game/Ash/Content/"+p[6:]+e) for e in (".uasset",".umap")) and not os.path.isdir("G:/Game/Ash/Content/"+p[6:])]
print("FEHLEN", len(miss), miss)
EOF
```
Erwartet: `FEHLEN 2 [.../Fantasy, .../MaterialOverrides/MI_Landscape]`.

- [ ] **Step 2: Kopieren**

```bash
export MSYS_NO_PATHCONV=1
cp "G:/AshLager/AshLager/Content/Vendor/Brushify/Maps/Fantasy/Fantasy.umap" G:/Game/Ash/Content/Vendor/Brushify/Maps/Fantasy/
cp "G:/AshLager/AshLager/Content/Vendor/Brushify/Maps/Fantasy/MaterialOverrides/MI_Landscape.uasset" G:/Game/Ash/Content/Vendor/Brushify/Maps/Fantasy/MaterialOverrides/
```

- [ ] **Step 3: Verweis-Prüfung erneut** → Erwartet: `FEHLEN 0 []`.
- [ ] **Step 4: Kein Commit** (Vendor ist git-ignoriert). Eintrag in `docs/reference/vendor-migrationen.md` (Zeile: Datum, „Brushify Fantasy-Karte (Demo) als Tal-Quelle“, Pfad, 76 MB, ✅) – Commit in Task 6.

### Task 2: Altes Tal archivieren und alte Skripte umbiegen

**Files:**
- Modify (Pfad-Konstante `/Game/Ash/World/Maps/L_AshValley` → `/Game/Ash/Dev/Maps/L_AshValley_Alt`): `Tools/archiv-altes-ash/build_bandit_camp.py Tools/archiv-altes-ash/build_water_volumes.py Tools/archiv-altes-ash/check_bandit_camp.py Tools/archiv-altes-ash/check_camp_fire.py Tools/archiv-altes-ash/check_floor_collision.py Tools/archiv-altes-ash/check_river_pie.py Tools/archiv-altes-ash/check_valley_rain.py Tools/archiv-altes-ash/check_valley_resources.py Tools/archiv-altes-ash/check_valley_trees.py Tools/archiv-altes-ash/check_water.py Tools/archiv-altes-ash/check_water_volumes.py Tools/archiv-altes-ash/convert_valley_foliage.py Tools/archiv-altes-ash/dress_valley_brushify.py Tools/archiv-altes-ash/fix_landscape_overlap.py Tools/archiv-altes-ash/fix_placed_buildings.py Tools/archiv-altes-ash/place_bandit_camp.py Tools/archiv-altes-ash/place_camp_fire.py Tools/archiv-altes-ash/place_foliage_test.py Tools/archiv-altes-ash/place_grass_tufts.py Tools/archiv-altes-ash/place_paket5.py Tools/archiv-altes-ash/place_reeds.py Tools/archiv-altes-ash/place_resources.py Tools/archiv-altes-ash/place_test_chests.py Tools/archiv-altes-ash/place_valley_resources.py Tools/archiv-altes-ash/place_valley_roads.py Tools/archiv-altes-ash/plant_valley_forests.py Tools/archiv-altes-ash/populate_new_valley.py Tools/archiv-altes-ash/realistic_resources.py Tools/archiv-altes-ash/recreate_valley.py Tools/archiv-altes-ash/scatter_valley_ground.py Tools/archiv-altes-ash/set_herb_mesh.py Tools/setup_maps_dvs.py Tools/archiv-altes-ash/setup_new_valley_basics.py Tools/archiv-altes-ash/setup_valley.py Tools/archiv-altes-ash/setup_valley_paket6.py Tools/archiv-altes-ash/setup_valley_river.py Tools/swap_campfires.py Tools/archiv-altes-ash/spike_fp_look.py Tools/archiv-altes-ash/spike_weather_look.py`
- Unverändert (zeigen auf die neue Karte): `check_valley_basics.py check_valley_sky.py set_start_level.py move_maps.py copy_valley.py wp_count.py`
- Commandlet: WorldPartitionRenameDuplicateBuilder

- [ ] **Step 1: Test vorher** – `grep -c "Maps/L_AshValley_Alt" Tools/archiv-altes-ash/place_valley_resources.py` → 0.
- [ ] **Step 2: Archivieren (Ash geschlossen)**

```bash
export MSYS_NO_PATHCONV=1; E="G:/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
"$E" G:/Game/Ash/Ash.uproject /Game/Ash/World/Maps/L_AshValley -run=WorldPartitionBuilderCommandlet -Builder=WorldPartitionRenameDuplicateBuilder -NewPackage=/Game/Ash/Dev/Maps/L_AshValley_Alt -Rename -SCCProvider=None -unattended -nosplash > "$TEMP/rename_alt.log" 2>&1; echo exit $?
ls G:/Game/Ash/Content/Ash/Dev/Maps/L_AshValley_Alt.umap; ls G:/Game/Ash/Content/Ash/World/Maps/ | grep -c "^L_AshValley.umap"
```
Erwartet: exit 0, Alt-Datei existiert, `0` (alter Pfad frei; Redirector-Datei zählt nicht als `.umap`).

- [ ] **Step 3: Skripte umbiegen**

```bash
cd G:/Game; for f in <Liste oben>; do sed -i 's#/Game/Ash/World/Maps/L_AshValley\b#/Game/Ash/Dev/Maps/L_AshValley_Alt#g' "$f"; done
grep -l "World/Maps/L_AshValley\b" <Liste oben>   # Erwartet: keine Ausgabe
```
Danach in `set_herb_mesh.py`, `place_reeds.py`, `place_grass_tufts.py`, `dress_valley_brushify.py` die Prüfung `startswith(MAP + ".")` bzw. den festen Text prüfen: `grep -n "L_AshValley" <Datei>` – jede Zeile muss `L_AshValley_Alt` enthalten.

- [ ] **Step 4: Test nachher** – `python -c "import ast,sys;[ast.parse(open(f,encoding='utf-8').read()) for f in sys.argv[1:]]" <Liste oben>` ohne Fehler; `grep -c "Maps/L_AshValley_Alt" Tools/archiv-altes-ash/place_valley_resources.py` ≥ 1; `grep -c "L_AshValley_Alt" Tools/archiv-altes-ash/build_water_volumes.py` ≥ 1.
- [ ] **Step 5: Commit** – `git add -A Ash/Content/__ExternalActors__/Ash Ash/Content/Ash/Dev/Maps Ash/Content/Ash/World/Maps <Liste oben>`; Nachricht „Altes Tal archiviert (L_AshValley_Alt), Tal-Skripte zeigen aufs Archiv“.

### Task 3: Brushify-Karte umwandeln und als L_AshValley ablegen

**Files:**
- Create: `Tools/archiv-altes-ash/count_map_content.py` (headless Zählung je Klasse + Foliage-Instanzen)
- Commandlets: WorldPartitionConvertCommandlet, WorldPartitionRenameDuplicateBuilder

- [ ] **Step 1: Zähl-Skript schreiben**

```python
"""Zählt eine Karte headless: Actors je Klasse, Foliage-Instanzen, World Partition ja/nein (04.10., Brushify-Tal-Umwandlung).
Aufruf: UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="G:/Game/Tools/archiv-altes-ash/count_map_content.py <Karte> <json-Ausgabe>" -unattended -nullrhi"""
import collections, json, sys, unreal
path, out = sys.argv[1], sys.argv[2]
unreal.EditorLoadingAndSavingUtils.load_map(path)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
wpl = unreal.WorldPartitionBlueprintLibrary
descs = wpl.get_actor_descs()
if descs:
    wpl.load_actors([d.get_editor_property("guid") for d in descs])
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
c = collections.Counter(a.get_class().get_name() for a in acts)
fol = sum(comp.get_instance_count() for ifa in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor)
          for comp in ifa.get_components_by_class(unreal.InstancedStaticMeshComponent))
res = {"karte": path, "wp": bool(descs), "actors": dict(c), "foliage": fol}
json.dump(res, open(out, "w"), indent=1)
unreal.log_warning(f"ASH-COUNT {path}: WP {bool(descs)}, Actors {sum(c.values())}, Foliage {fol}")
```

- [ ] **Step 2: Vorher zählen (Quelle)**

```bash
"$E" G:/Game/Ash/Ash.uproject -run=pythonscript -script="G:/Game/Tools/archiv-altes-ash/count_map_content.py /Game/Vendor/Brushify/Maps/Fantasy/Fantasy G:/Game/Ash/Saved/Valley/count_fantasy.json" -unattended -nosplash -nullrhi > "$TEMP/c1.log" 2>&1; grep -a "ASH-COUNT" "$TEMP/c1.log" | grep -v LogInit
```
Erwartet: `WP False, Actors 3387, Foliage 87383`.

- [ ] **Step 3: Umwandeln**

```bash
"$E" G:/Game/Ash/Ash.uproject /Game/Vendor/Brushify/Maps/Fantasy/Fantasy -run=WorldPartitionConvertCommandlet -ConversionSuffix -AllowCommandletRendering -SCCProvider=None -unattended -nosplash > "$TEMP/convert.log" 2>&1; echo exit $?
ls G:/Game/Ash/Content/Vendor/Brushify/Maps/Fantasy/ | grep -i "_WP"
```
Erwartet: exit 0, `Fantasy_WP.umap`. Bei Fehlern `grep -a "Error" $TEMP/convert.log | head` lesen und zuerst Ursache klären (systematic-debugging), z. B. Foliage-Typen ohne Asset → Option `-FoliageTypePath=/Game/Vendor/Brushify/Maps/Fantasy/FoliageTypes` ergänzen.

- [ ] **Step 4: An den Zielpfad umbenennen**

```bash
"$E" G:/Game/Ash/Ash.uproject /Game/Vendor/Brushify/Maps/Fantasy/Fantasy_WP -run=WorldPartitionBuilderCommandlet -Builder=WorldPartitionRenameDuplicateBuilder -NewPackage=/Game/Ash/World/Maps/L_AshValley -Rename -SCCProvider=None -unattended -nosplash > "$TEMP/rename_new.log" 2>&1; echo exit $?
ls G:/Game/Ash/Content/Ash/World/Maps/L_AshValley.umap; ls G:/Game/Ash/Content/__ExternalActors__/Ash/World/Maps/L_AshValley | head -3
```

- [ ] **Step 5: Nachher zählen und vergleichen**

```bash
"$E" G:/Game/Ash/Ash.uproject -run=pythonscript -script="G:/Game/Tools/archiv-altes-ash/count_map_content.py /Game/Ash/World/Maps/L_AshValley G:/Game/Ash/Saved/Valley/count_neu.json" -unattended -nosplash -nullrhi > "$TEMP/c2.log" 2>&1
python - <<'EOF'
import json
a=json.load(open("G:/Game/Ash/Saved/Valley/count_fantasy.json")); b=json.load(open("G:/Game/Ash/Saved/Valley/count_neu.json"))
diff={k:(a["actors"].get(k,0),b["actors"].get(k,0)) for k in set(a["actors"])|set(b["actors"]) if a["actors"].get(k,0)!=b["actors"].get(k,0)}
print("WP", b["wp"], "Foliage", a["foliage"], b["foliage"], "Abweichungen", diff)
EOF
```
Erwartet: `WP True`, Foliage gleich, Abweichungen nur bei WP-Verwaltungsklassen (z. B. `WorldDataLayers`, `WorldPartitionMiniMap`, `InstancedFoliageActor`-Anzahl je Zelle, `LandscapeStreamingProxy` statt Teilen von `Landscape`). Jede andere Abweichung: stoppen und klären.

- [ ] **Step 6: Commit** – `git add Tools/archiv-altes-ash/count_map_content.py Ash/Content/Ash/World/Maps/L_AshValley.umap Ash/Content/__ExternalActors__/Ash/World/Maps/L_AshValley Ash/Content/__ExternalObjects__/Ash/World/Maps/L_AshValley`; Nachricht „Brushify-Fantasy-Karte als L_AshValley (World Partition)“.

### Task 4: Systeme einbauen (spielbar)

**Files:**
- Create: `Tools/archiv-altes-ash/setup_brushify_valley.py`
- Create: `Tools/archiv-altes-ash/check_brushify_valley.py` (PIE: Start auf Boden, ein Licht, ein Nebel, Wetter/Sonne, Bildrate)
- Test: `Tools/archiv-altes-ash/check_valley_basics.py`, `Tools/archiv-altes-ash/check_valley_sky.py` (Standardpfad = neue Karte)

**Interfaces:**
- Consumes: Karte `/Game/Ash/World/Maps/L_AshValley` (Task 3), Archiv `/Game/Ash/Dev/Maps/L_AshValley_Alt` (Task 2).
- Produces: Actors mit Labels `PlayerStart_Ash_1/2` (Ordner `Ash/Start`), `Ash_Navigation_Tal`, `Ash_Karte_Tal`, `Ash_LevelUpdater` (Ordner `Ash/System`), Himmel-Actors aus dem Archiv (Ordner `Ash/System/Himmel`).

- [ ] **Step 1: Prüfung zuerst schreiben** – `Tools/archiv-altes-ash/check_brushify_valley.py` (Muster wie `check_valley_resources.py`, Slate-Post-Tick, Schritte 8 s/10 s/12 s):

```python
"""Prüfung Brushify-Tal Schritt 1 (Spec 2026-10-04-brushify-tal-design.md). Play:
1. Spieler da, steht auf der Landschaft (Strahl nach unten trifft Landscape, Abstand < 2 m), nicht im Wasser.
2. Genau 1 DirectionalLight-Komponente aktiv (DVS-Sonne), genau 1 ExponentialHeightFog, Wettermanager und BP_AshSkyDriver_DVS vorhanden.
3. Uhr 12 -> Sonne über dem Horizont, Uhr 0 -> darunter (SetTimeOfDay am Wettermanager).
4. Bildrate am Start >= 35 fps (Mittel über 4 s).
Aufruf: Tools/run_check.sh Tools/archiv-altes-ash/check_brushify_valley.py ASH-BRUSHCHECK   (L_AshValley offen, kein Play)"""
import unreal
TAG = "ASH-BRUSHCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0, "errs": [], "frames": 0, "ft": 0.0}
MGR = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
DRV = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshSkyDriver_DVS").generated_class()
def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]
def err(t):
    st["errs"].append(t); print(f"{TAG} FEHLER {t}")
def pawn():
    return unreal.GameplayStatics.get_player_pawn(world(), 0)
def check_ground():
    p = pawn()
    if not p:
        return err("kein Spieler")
    l = p.get_actor_location()
    hit = unreal.SystemLibrary.line_trace_single(world(), l, l - unreal.Vector(0, 0, 5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [p], unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    cls = t[9].get_class().get_name() if t and t[9] else None
    print(f"{TAG} Spieler bei {l.x/100:.0f}/{l.y/100:.0f}/{l.z/100:.1f} m, Boden {cls}, Abstand {(l.z - t[4].z)/100 if t else -1:.2f} m")
    if not t or "Landscape" not in str(cls) or (l.z - t[4].z) > 200:
        err("Spieler steht nicht auf der Landschaft")
def check_systems():
    w = world()
    suns = [c for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) for c in a.get_components_by_class(unreal.DirectionalLightComponent) if c.is_visible()]
    fogs = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.ExponentialHeightFog)
    mgr = unreal.GameplayStatics.get_all_actors_of_class(w, MGR); drv = unreal.GameplayStatics.get_all_actors_of_class(w, DRV)
    print(f"{TAG} Sonnen {len(suns)}, Nebel {len(fogs)}, Wettermanager {len(mgr)}, Himmelstreiber {len(drv)}")
    if len(suns) != 1 or len(fogs) != 1 or not mgr or not drv:
        err("Himmel/Licht nicht eindeutig")
    st["mgr"] = mgr[0] if mgr else None
def sun_pitch():
    c = [c for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor) for c in a.get_components_by_class(unreal.DirectionalLightComponent) if c.is_visible()][0]
    return c.get_world_rotation().pitch
def noon():
    st["mgr"].call_method("SetTimeOfDay", (12.0,))
def check_noon():
    p = sun_pitch(); print(f"{TAG} Mittag Sonnen-Neigung {p:.0f}")
    if p > -5: err("Sonne mittags nicht über dem Horizont (Neigung muss negativ sein)")
    st["mgr"].call_method("SetTimeOfDay", (0.0,))
def check_night():
    p = sun_pitch(); print(f"{TAG} Mitternacht Sonnen-Neigung {p:.0f}")
    if p < 5: err("Sonne nachts nicht unter dem Horizont")
    st["mgr"].call_method("SetTimeOfDay", (12.0,)); st["frames"] = 0; st["ft"] = 0.0; st["measure"] = True
def check_fps():
    st["measure"] = False
    fps = st["frames"] / st["ft"] if st["ft"] else 0
    print(f"{TAG} Bildrate {fps:.0f} fps")
    if fps < 35: err(f"Bildrate {fps:.0f} < 35")
STEPS = [(8.0, check_ground), (8.5, check_systems), (9.0, noon), (10.0, check_noon), (11.0, check_night), (16.0, check_fps), (16.5, None)]
def tick(dt):
    st["t"] += dt
    if st.get("measure"):
        st["frames"] += 1; st["ft"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme {e} in {fn.__name__ if fn else 'Ende'}"); st["i"] = len(STEPS); les.editor_request_end_play()
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
```

- [ ] **Step 2: Prüfung laufen lassen, muss fehlschlagen** (Ash offen, L_AshValley geladen): `bash Tools/run_check.sh Tools/archiv-altes-ash/check_brushify_valley.py ASH-BRUSHCHECK` → Erwartet `FAILED` (kein Wettermanager/Himmelstreiber, 1 Demo-Sonne ohne DVS). Vorher 3 Vergleichsbilder der Demo mittags: `Tools/archiv-altes-ash/capture_view.py` an Start, Dorfmitte, Hang (Koordinaten aus dem Demo-PlayerStart ± 60 m), Namen `Brush_Vorher_*`.

- [ ] **Step 3: Setup-Skript schreiben** – `Tools/archiv-altes-ash/setup_brushify_valley.py`:

```python
"""Brushify-Tal spielbar machen (Spec 2026-10-04-brushify-tal-design.md §Ablauf 4). Editor offen, kein Play, mehrfach ausführbar.
1. Archiv L_AshValley_Alt laden, Himmel-Actors (BP_AshDVS, BP_AshSkyDriver_DVS, ExponentialHeightFog, WindDirectionalSource) markieren -> Zwischenablage.
2. L_AshValley (Brushify) laden, Demo-DirectionalLight/SkyLight/ExponentialHeightFog löschen, alte Ash-Kopien (Ordner Ash/System/Himmel) löschen, einfügen.
3. Spielmodus BP_AshGameMode, PlayerStart_Ash_1/2 am Demo-PlayerStart (3 m links/rechts, gleicher Blick, nicht räumlich geladen),
   NavMeshBoundsVolume über die Landschaft, BP_MapSelectionVolume, BP_LevelUpdater. Speichern.
Aufruf: ue_remote.py "G:/Game/Tools/archiv-altes-ash/setup_brushify_valley.py" --project Ash --timeout 900"""
import math
import unreal
TAG = "ASH-BRUSHSETUP"
NEW, ALT = "/Game/Ash/World/Maps/L_AshValley", "/Game/Ash/Dev/Maps/L_AshValley_Alt"
M = 100.0
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
SKY = ("BP_AshDVS_C", "BP_AshSkyDriver_DVS_C", "ExponentialHeightFog", "WindDirectionalSource")
def load_all():
    wpl = unreal.WorldPartitionBlueprintLibrary
    wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()])
# 1. Archiv: Himmel kopieren
unreal.EditorLoadingAndSavingUtils.load_map(ALT)
load_all()
sky = [a for a in eas.get_all_level_actors() if a.get_class().get_name() in SKY]
if sorted(a.get_class().get_name() for a in sky) != sorted(SKY):
    raise RuntimeError(f"{TAG}: im Archiv nicht genau je 1 Himmel-Actor: {[a.get_class().get_name() for a in sky]}")
eas.set_selected_level_actors(sky)
eas.copy_selected_actors_to_clipboard(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world())
# 2. Neue Karte
unreal.EditorLoadingAndSavingUtils.load_map(NEW)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
load_all()
removed = []
for a in eas.get_all_level_actors():
    cls = a.get_class().get_name()
    if cls in ("DirectionalLight", "SkyLight", "ExponentialHeightFog") or str(a.get_folder_path()).startswith("Ash/System/Himmel"):
        removed.append(cls); eas.destroy_actor(a)
before = set(eas.get_all_level_actors())
eas.paste_selected_actors_from_clipboard(world)
pasted = [a for a in eas.get_all_level_actors() if a not in before]
for a in pasted:
    a.set_folder_path("Ash/System/Himmel")
    a.set_editor_property("is_spatially_loaded", False)
print(f"{TAG} Demo-Licht entfernt {removed}, Himmel eingefügt {[a.get_class().get_name() for a in pasted]}")
# 3. Spielmodus, Start, Navigation, Karte, Quests
ws = world.get_world_settings(); ws.modify()
ws.set_editor_property("default_game_mode", unreal.load_asset("/Game/Ash/Core/BP_AshGameMode").generated_class())
def replace(label, cls, loc, rot=unreal.Rotator(), folder="Ash/System"):
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == label:
            eas.destroy_actor(a)
    a = eas.spawn_actor_from_class(cls, loc, rot); a.set_actor_label(label); a.set_folder_path(folder)
    try:
        a.set_editor_property("is_spatially_loaded", False)
    except Exception:
        pass
    return a
demo = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.PlayerStart) and not a.get_actor_label().startswith("PlayerStart_Ash")][0]
dl, dr = demo.get_actor_location(), demo.get_actor_rotation()
for i, side in enumerate((-300, 300), 1):
    x = dl.x + side * math.sin(math.radians(dr.yaw)); y = dl.y - side * math.cos(math.radians(dr.yaw))
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, dl.z + 5000), unreal.Vector(x, y, dl.z - 5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    z = hit.to_tuple()[4].z + 100 if hit else dl.z
    replace(f"PlayerStart_Ash_{i}", unreal.PlayerStart, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=dr.yaw), "Ash/Start")
ls = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Landscape)[0]
o, e = ls.get_actor_bounds(False)
nav = replace("Ash_Navigation_Tal", unreal.NavMeshBoundsVolume, o)
nav.set_actor_scale3d(unreal.Vector(e.x * 2 / 200, e.y * 2 / 200, (e.z * 2 + 2000) / 200))
mv = replace("Ash_Karte_Tal", unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/MapRenderSystem/BP_MapSelectionVolume").generated_class(), o)
box = next((c for c in mv.get_components_by_class(unreal.BoxComponent)), None)
if box:
    box.set_editor_property("box_extent", unreal.Vector(e.x, e.y, e.z + 1000))
replace("Ash_LevelUpdater", unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/QuestSystem/BP_LevelUpdater").generated_class(), dl + unreal.Vector(0, 0, 300))
print(f"{TAG} Spielmodus {ws.get_editor_property('default_game_mode').get_name()}, Start bei {dl.x/M:.0f}/{dl.y/M:.0f} m, "
      f"Navigation {e.x*2/M:.0f} x {e.y*2/M:.0f} m; gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
```

- [ ] **Step 4: Setup laufen lassen** – `python Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/setup_brushify_valley.py" --project Ash --timeout 900 | grep ASH-BRUSHSETUP` → Erwartet: Demo-Licht entfernt `[DirectionalLight, SkyLight, ExponentialHeightFog]`, 4 Himmel-Actors eingefügt, Spielmodus `BP_AshGameMode_C`.
- [ ] **Step 5: Prüfungen grün** – `bash Tools/run_check.sh Tools/archiv-altes-ash/check_brushify_valley.py ASH-BRUSHCHECK` → PASSED; `python Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/check_valley_basics.py" --project Ash | grep ASH-VALLEYBASICS` → PASSED; `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_valley_sky.py" ASH-VALLEYCHECK` → PASSED (MGE-Teil entfällt laut Skript automatisch).
- [ ] **Step 6: Bildvergleich** – dieselben 3 Ansichten mittags bei klarem Wetter (`Brush_Nachher_*`), nebeneinander mit `Brush_Vorher_*`. Wenn der Look deutlich abweicht (viel heller/dunkler, Nebel zu dicht): DVS-Sonnenstärke/Nebeldichte am eingefügten `BP_AshDVS` angleichen (Werte im Skript ergänzen, erneut laufen lassen) – Ziel: gleicher Eindruck wie Demo.
- [ ] **Step 7: Commit** – `git add Tools/archiv-altes-ash/setup_brushify_valley.py Tools/archiv-altes-ash/check_brushify_valley.py Ash/Content/__ExternalActors__/Ash/World/Maps/L_AshValley Ash/Content/Ash/World/Maps/L_AshValley.umap`; Nachricht „Brushify-Tal spielbar: DVS-Himmel, Spielmodus, Startpunkte, Navigation“.

### Task 5: Archiv-Regression und Startkarte

**Files:** keine neuen

- [ ] **Step 1:** `grep -n "L_AshValley" Ash/Config/DefaultEngine.ini` → alle drei Einträge zeigen auf `/Game/Ash/World/Maps/L_AshValley.L_AshValley` (keine Änderung).
- [ ] **Step 2:** `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_valley_resources.py" ASH-RESCHECK` (lädt jetzt das Archiv) → PASSED.
- [ ] **Step 3:** Editor auf L_AshValley zurück laden (S7evens Startzustand).

### Task 6: Abschluss

**Files:** `docs/reference/vendor-migrationen.md`, `docs/archiv/vor-umps/analysis/2026-10-04-autonomer-block.md` (Nachtrag), Memory `new-valley-map.md`

- [ ] **Step 1:** Vendor-Zeile (Task 1 Step 4) und Bericht-Nachtrag: was umgezogen ist, Prüfungsergebnisse, Bildvergleich, offene nächste Schritte (fällbare Bäume, Ressourcen, Banditenlager, Wasser, Orte).
- [ ] **Step 2:** Memory aktualisieren (neue Karte = Brushify, Archiv-Pfad, Tal-Skripte zeigen aufs Archiv, nächste Schritte).
- [ ] **Step 3:** Commit; SendMessage an alle Sessions „fertig, L_AshValley = Brushify“; S7even fragen, ob gepusht werden soll.
