# Wetter Schritt 1 (Steuerung) – Umsetzungsplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Das Wetter kommt nicht mehr frei gewürfelt, sondern in Abfolgen je Jahreszeit und Tageszeit, mit neuem Zustand „bewölkt“, Regen in Stärken (Niesel- bis Starkregen), neuem Wurf nach dem Durchschlafen und einem 60-Minuten-Spieltag.

**Architecture:** Alles im vorhandenen `BP_AshWeatherManager` (Server-autoritativ, repliziert). Die Tabellen sind flache Float-Listen am Manager (Blueprints kennen keine 2D-Listen): Übergänge `[Jahreszeit][von][nach]`, Tageszeit-Faktoren `[Zeitabschnitt][nach]`. Neue/umgeschriebene Funktionen kommen aus einem eigenen Bau-Skript `Tools/archiv-altes-ash/add_weather_control.mjs` (überschreibt einige Funktionen älterer Skripte – dort mit ACHTUNG-Hinweis, wie schon bei `add_sleep_fade.mjs`); Stellwerte in den vorhandenen `setup_*.py`-Skripten.

**Tech Stack:** Unreal Engine 5.8.3, Blueprint-DSL über Epic Unreal MCP (`write_graph_dsl`), Engine-Python über `Tools/ue_remote.py`, Prüfungen mit `Tools/run_check.sh`.

**Spec:** `docs/superpowers/specs/2026-09-28-ash-slice-v2-design.md` (Abschnitt „Wetter, Tag/Nacht, Jahreszeit“, Absatz „Fragerunde Wetter 03.10.“); Antworten im Detail: `docs/archiv/vor-umps/analysis/2026-10-02-fragenkatalog-wetter.md`.

## Global Constraints

- Engine 5.8.3; Editor-Sprache Englisch (sonst leere DSL). Kein C++.
- Nie während Play kompilieren oder Klassen-Standardwerte setzen; jedes Skript prüft `is_in_play_in_editor()`.
- Wetter-Index ist Teil der Spielstände und der Konsole: **bestehende Plätze bleiben** – 0 klar, 1 Nebel, 2 Regen; neu **3 bewölkt** (Sturm kommt in Schritt 2 als 4).
- Alle Wetter-Listen am Manager (`WeatherStates`, `WeatherWeights`, `WeatherTempMods`, `WeatherMinMinutes`, `WeatherMaxMinutes`, `WeatherFogAdd`, `WeatherOvercast`, `WeatherNames`, `WeatherGroundFog`, `WeatherPrecip`) haben **gleich viele Einträge**.
- Slice spielt im Herbst (kein automatischer Jahreszeiten-Wechsel). `DayLengthMinutes` = **60**.
- Kommentare/Texte deutsch, Bezeichner englisch mit `Ash`. Nach dem Lesen von ESRPG-Blueprints beim Schließen „Don't Save“.
- Jede Aufgabe endet mit grünen Prüfungen (2 Spieler, Listen Server) und einem Commit.
- In Prüfungen **nie `set_editor_property` an Play-Actors** (nur lesen); Zustände über die Funktionen des Managers setzen (`SetWeather`, `SetTimeOfDay`, `SetRainStrength`).
- Aus Python ausgelöste Multicast-RPCs erreichen den Mitspieler nicht (02.10.) – Werte, die beim Mitspieler ankommen sollen, über replizierte Variablen prüfen.

## Review Focus

1. **Alter Spielstand** (Wetter-Index 0–2, ohne Regenstärke) lädt weiter: Wetter wie gespeichert, Regenstärke 1,0 → Test in Aufgabe 3 (Laden ohne `PrecipStrength`).
2. **Tabelle leer oder zu kurz** (Jahreszeit ohne Zeilen, Liste kürzer als erwartet): kein Absturz, kein Index −1; ist die Summe 0, bleibt das aktuelle Wetter → Test in Aufgabe 2 (`TransitionWeight` außerhalb der Tabelle = 0; Summe-0-Zweig im Code).
3. **Mitspieler** sieht dieselbe Regenstärke (Anzeige „Nieselregen/Starkregen“, Regendichte) → Test in Aufgabe 3 (beide Welten).
4. **Konsole** `ke * SetWeatherIndex 2` liefert weiter sichtbaren, vollen Regen (Handtests hängen daran) → Test in Aufgabe 3.
5. **Schlafen bei Regen** → am Morgen neues Wetter nach Tabelle (kann klar werden), Dauer neu → Test in Aufgabe 4.

---

### Task 1: Daten – bewölkt, Tabellen, Regenstärke-Werte, 60-Minuten-Tag

**Files:**
- Modify: `Tools/ash_tables/DT_AshGameplayTags.csv` (Zeile `Ash.Weather.Overcast`)
- Modify: `Tools/archiv-altes-ash/setup_paket6.py:62-79` (Listen auf 4 Einträge, `DayLengthMinutes` 60)
- Modify: `Tools/archiv-altes-ash/setup_fog.py` (`WeatherGroundFog` 4 Einträge)
- Modify: `Tools/archiv-altes-ash/setup_weather_fx.py` (`WeatherPrecip` 4 Einträge)
- Create: `Tools/archiv-altes-ash/setup_weather_control.py` (neue Variablen-Werte: Übergänge, Tageszeit-Faktoren, Regenstärke; speichert den Manager)
- Create: `Tools/archiv-altes-ash/check_weather_control.py` (Prüfung, wächst in Aufgabe 2–4)

**Interfaces:**
- Produces (Manager-Variablen, Kategorie `Ash|Tuning`): `WeatherTransitions: float[]` (Länge 4 Jahreszeiten × N × N, Index `(s*N + von)*N + nach`), `WeatherTimeFactors: float[]` (4 Abschnitte × N, Index `abschnitt*N + nach`; Abschnitte 0 Nacht, 1 Morgen, 2 Tag, 3 Abend), `MorningStartHour=5`, `DayStartHour=10`, `EveningStartHour=17` (Nacht ab `NightStartHour`=22), `RainStrengthMin=0.2`, `RainStrengthMax=1.0`, `DrizzleBelow=0.4`, `HeavyAbove=0.75`, `DrizzleName="Nieselregen"`, `HeavyName="Starkregen"`; Zustand `PrecipStrength: float` (repliziert, Standard 1,0).
- Die Variablen legt Task 2 (`add_weather_control.mjs`, `ensureVars`) an; Task 1 schreibt nur die Werte. Reihenfolge beim Ausführen: `add_weather_control.mjs` (legt an) → `setup_weather_control.py` (Werte). In Task 1 legt `setup_weather_control.py` deshalb nichts an, sondern bricht mit klarer Meldung ab, wenn eine Variable fehlt.

- [ ] **Step 1: Prüfung schreiben (Teil „Daten“)**

`Tools/archiv-altes-ash/check_weather_control.py` – läuft ohne Play, liest den Manager-Standard:

```python
# Prüfung Wetter Schritt 1 (03.10.2026, Plan docs/superpowers/plans/2026-10-03-wetter-schritt-1.md).
# Aufruf: Tools/run_check.sh Tools/archiv-altes-ash/check_weather_control.py ASH-WCTRLCHECK   (Editor offen, kein Play)
import unreal

TAG = "ASH-WCTRLCHECK"
errs = []
mgr_bp = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager")
cdo = unreal.get_default_object(mgr_bp.generated_class())


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


def prop(name):
    try:
        return cdo.get_editor_property(name)
    except Exception:
        err(f"Variable {name} fehlt am Wettermanager")
        return None


states = [str(t.tag_name) for t in prop("WeatherStates") or []]
N = len(states)
print(f"{TAG} Zustände {states}")
if states[:4] != ["Ash.Weather.Clear", "Ash.Weather.Fog", "Ash.Weather.Rain", "Ash.Weather.Overcast"]:
    err(f"Zustände {states}, erwartet klar, Nebel, Regen, bewölkt (Plätze 0–3)")
for name in ("WeatherWeights", "WeatherTempMods", "WeatherMinMinutes", "WeatherMaxMinutes", "WeatherFogAdd",
             "WeatherOvercast", "WeatherNames", "WeatherGroundFog", "WeatherPrecip"):
    v = prop(name)
    if v is not None and len(v) != N:
        err(f"{name} hat {len(v)} Einträge, erwartet {N}")
tr = list(prop("WeatherTransitions") or [])
tf = list(prop("WeatherTimeFactors") or [])
if len(tr) != 4 * N * N:
    err(f"WeatherTransitions hat {len(tr)} Einträge, erwartet {4 * N * N}")
if len(tf) != 4 * N:
    err(f"WeatherTimeFactors hat {len(tf)} Einträge, erwartet {4 * N}")
if len(tr) == 4 * N * N:
    for s in range(4):
        for a in range(N):
            row = tr[(s * N + a) * N:(s * N + a) * N + N]
            if sum(row) <= 0:
                err(f"Jahreszeit {s}, von {states[a]}: Zeile ohne Gewicht")
        if tr[(s * N + 0) * N + 2] != 0.0:
            err(f"Jahreszeit {s}: klar → Regen direkt ({tr[(s * N) * N + 2]}), erwartet 0 (Regen nur über bewölkt/Nebel)")
if prop("DayLengthMinutes") != 60.0:
    err(f"DayLengthMinutes {prop('DayLengthMinutes')}, erwartet 60")
for name, want in (("RainStrengthMin", 0.2), ("RainStrengthMax", 1.0), ("DrizzleBelow", 0.4), ("HeavyAbove", 0.75)):
    if prop(name) != want:
        err(f"{name} {prop(name)}, erwartet {want}")
print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
```

- [ ] **Step 2: Prüfung laufen lassen – muss scheitern**

Run: `Tools/run_check.sh Tools/archiv-altes-ash/check_weather_control.py ASH-WCTRLCHECK`
Expected: `FAILED` mit „Zustände [... 3 Einträge]“, „Variable WeatherTransitions fehlt“, „DayLengthMinutes 40.0“.

- [ ] **Step 3: Tag und Listen ergänzen**

`Tools/ash_tables/DT_AshGameplayTags.csv` – Zeile nach `Ash.Weather.Rain`:

```
Ash.Weather.Overcast,Ash.Weather.Overcast,"Wetter: bewölkt (Temperatur −2, Wetter Schritt 1)"
```

`Tools/archiv-altes-ash/setup_paket6.py` – im Block `BP_AshWeatherManager`:

```python
        "DayLengthMinutes": 60.0,      # ein Spieltag in Minuten Echtzeit (03.10.: 40 → 60, Fragerunde Wetter B2)
        ...
        "WeatherStates": tags("Ash.Weather.", ["Clear", "Fog", "Rain", "Overcast"]),   # Plätze = Spielstand/Konsole, nur anhängen
        "WeatherWeights": [0.6, 0.2, 0.2, 0.0],   # nur noch Rückfall, wenn WeatherTransitions fehlt (Wetter Schritt 1)
        "WeatherTempMods": [0.0, -3.0, -6.0, -2.0],
        "WeatherMinMinutes": [20.0, 10.0, 10.0, 15.0],
        "WeatherMaxMinutes": [60.0, 25.0, 30.0, 40.0],
        "WeatherFogAdd": [0.0, 0.10, 0.03, 0.02],
        "WeatherOvercast": [0.0, 0.8, 0.8, 0.6],
        "WeatherNames": ["klar", "Nebel", "Regen", "bewölkt"],
```

`Tools/archiv-altes-ash/setup_fog.py`: `"WeatherGroundFog": [0.0, 1.0, 0.1, 0.0],` · `Tools/archiv-altes-ash/setup_weather_fx.py`: `"WeatherPrecip": [0.0, 0.0, 1.0, 0.0],`

- [ ] **Step 4: `Tools/archiv-altes-ash/setup_weather_control.py` schreiben**

```python
# Wetter Schritt 1 (03.10.2026): Stellwerte für Abfolgen je Jahreszeit, Tageszeit-Faktoren und Regenstärke am
# BP_AshWeatherManager. Variablen legt Tools/archiv-altes-ash/add_weather_control.mjs an – erst das, dann dieses Skript.
# Plätze der Zustände: 0 klar, 1 Nebel, 2 Regen, 3 bewölkt. Werte sind Gewichte (müssen nicht 1 ergeben).
# Aufruf: Tools/ue_remote.py G:/Game/Tools/archiv-altes-ash/setup_weather_control.py --timeout 120   (Editor offen, kein Play)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-WCTRL: Play läuft – erst beenden")
#            nach:  klar  Nebel Regen bewölkt
TRANSITIONS = {
    "Frühling": {"klar": [0.50, 0.10, 0.00, 0.40], "Nebel": [0.50, 0.10, 0.05, 0.35],
                 "Regen": [0.25, 0.10, 0.25, 0.40], "bewölkt": [0.30, 0.10, 0.45, 0.15]},
    "Sommer":   {"klar": [0.65, 0.05, 0.00, 0.30], "Nebel": [0.70, 0.05, 0.00, 0.25],
                 "Regen": [0.40, 0.05, 0.15, 0.40], "bewölkt": [0.45, 0.05, 0.35, 0.15]},
    "Herbst":   {"klar": [0.45, 0.15, 0.00, 0.40], "Nebel": [0.45, 0.15, 0.05, 0.35],
                 "Regen": [0.15, 0.15, 0.30, 0.40], "bewölkt": [0.30, 0.10, 0.45, 0.15]},
    "Winter":   {"klar": [0.40, 0.15, 0.00, 0.45], "Nebel": [0.40, 0.20, 0.05, 0.35],
                 "Regen": [0.15, 0.10, 0.35, 0.40], "bewölkt": [0.25, 0.10, 0.50, 0.15]},
}
SEASONS = ["Frühling", "Sommer", "Herbst", "Winter"]          # Reihenfolge wie SeasonStates
STATES = ["klar", "Nebel", "Regen", "bewölkt"]                 # Reihenfolge wie WeatherStates
#                   klar Nebel Regen bewölkt     (Faktor auf das Gewicht des Ziel-Wetters)
TIME_FACTORS = {"Nacht":  [1.0, 1.2, 1.0, 1.0],
                "Morgen": [1.0, 2.0, 0.8, 1.0],
                "Tag":    [1.2, 0.4, 1.0, 1.0],
                "Abend":  [1.0, 1.5, 1.0, 1.0]}
BUCKETS = ["Nacht", "Morgen", "Tag", "Abend"]
VALUES = {
    "WeatherTransitions": [w for s in SEASONS for a in STATES for w in TRANSITIONS[s][a]],
    "WeatherTimeFactors": [f for b in BUCKETS for f in TIME_FACTORS[b]],
    "MorningStartHour": 5.0, "DayStartHour": 10.0, "EveningStartHour": 17.0,
    "RainStrengthMin": 0.2, "RainStrengthMax": 1.0,
    "DrizzleBelow": 0.4, "HeavyAbove": 0.75, "DrizzleName": "Nieselregen", "HeavyName": "Starkregen",
    "PrecipStrength": 1.0,
}
bp = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager")
cdo = unreal.get_default_object(bp.generated_class())
missing = []
for k, v in VALUES.items():
    try:
        cdo.set_editor_property(k, v)
    except Exception:
        missing.append(k)
if missing:
    raise RuntimeError(f"ASH-WCTRL: Variablen fehlen {missing} – erst MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/add_weather_control.mjs")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bp.modify()
print("ASH-WCTRL gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
```

- [ ] **Step 5: Ausführen** (Variablen legt Task 2 an – deshalb hier erst Tag + Listen; `setup_weather_control.py` folgt in Task 2 Step 4)

Run: `Tools/ue_remote.py G:/Game/Tools/archiv-altes-ash/create_ash_tags.py` · `Tools/ue_remote.py G:/Game/Tools/archiv-altes-ash/setup_paket6.py --timeout 300` · `Tools/ue_remote.py G:/Game/Tools/archiv-altes-ash/setup_fog.py` · `Tools/ue_remote.py G:/Game/Tools/archiv-altes-ash/setup_weather_fx.py`
Expected: Tag `Ash.Weather.Overcast` vorhanden; Prüfung meldet jetzt nur noch fehlende neue Variablen.
Hinweis: `setup_paket6.py` berührt Karten-Actors (Himmels-Treiber) – danach `get_dirty_map_packages()` prüfen und gleiche Werte speichern (Lehre 02.10.).

- [ ] **Step 6: Commit** (Prüfung noch rot wegen fehlender Variablen – Task 2 macht sie grün)

```bash
git add Tools/ash_tables/DT_AshGameplayTags.csv Tools/archiv-altes-ash/setup_paket6.py Tools/archiv-altes-ash/setup_fog.py Tools/archiv-altes-ash/setup_weather_fx.py Tools/archiv-altes-ash/setup_weather_control.py Tools/archiv-altes-ash/check_weather_control.py Ash/Content/Ash/Core/DT_AshGameplayTags.uasset Ash/Content/Ash/Systems/Weather
git commit -m "Wetter Schritt 1: Zustand bewoelkt, Listen auf 4, Spieltag 60 Min, Tabellen-Werte"
```

### Task 2: Abfolgen – Übergänge je Jahreszeit und Tageszeit

**Files:**
- Create: `Tools/archiv-altes-ash/add_weather_control.mjs` (Variablen + Funktionen `TimeBucket`, `TransitionWeight`, `PickNextWeather`)
- Modify: `Tools/archiv-altes-ash/add_paket6.mjs` (ACHTUNG-Hinweis bei `PickNextWeather`)
- Modify: `Tools/archiv-altes-ash/check_weather_control.py` (Teil „Abfolgen“ in Play)

**Interfaces:**
- Consumes: Variablen aus Task 1.
- Produces: `TimeBucket() -> int` (0 Nacht, 1 Morgen, 2 Tag, 3 Abend), `TransitionWeight(From:int, To:int) -> float`, `PickNextWeather()` (Server; setzt `WeatherState`, ruft `RollPrecipStrength` aus Task 3 – bis dahin ohne), `RollWeatherDuration()` (unverändert).

- [ ] **Step 1: Prüfung erweitern (Play, Host-Welt)**

An `check_weather_control.py` anhängen: nach den Daten-Prüfungen Play starten, im Host-Manager 300-mal `WeatherState` auf klar setzen und `PickNextWeather` aufrufen, Ergebnisse zählen; dasselbe um 7 Uhr und 13 Uhr für Nebel.

```python
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
mgr_cls = mgr_bp.generated_class()
st = {"t": 0.0, "i": 0}


def tagv(name):
    t = unreal.GameplayTag()
    t.import_text(f'(TagName="{name}")')
    return t


def manager():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    return unreal.GameplayStatics.get_actor_of_class(ws[0], mgr_cls)


def counts(start, hour, n=300):
    m = manager()
    m.call_method("SetTimeOfDay", (hour,))
    c = {}
    for _ in range(n):
        m.call_method("SetWeather", (tagv(start),))   # nie set_editor_property an Play-Actors (Global Constraints)
        m.call_method("PickNextWeather")
        k = str(m.get_editor_property("WeatherState").tag_name).split(".")[-1]
        c[k] = c.get(k, 0) + 1
    return c


def sequences():
    c = counts("Ash.Weather.Clear", 13.0)
    print(f"{TAG} Herbst 13 Uhr, von klar: {c}")
    if c.get("Rain", 0) != 0:
        err(f"klar → Regen direkt {c.get('Rain')}×, erwartet 0")
    if c.get("Overcast", 0) < 60:
        err(f"klar → bewölkt nur {c.get('Overcast', 0)}× von 300, erwartet um 120")
    c = counts("Ash.Weather.Overcast", 13.0)
    print(f"{TAG} Herbst 13 Uhr, von bewölkt: {c}")
    if c.get("Rain", 0) < 80:
        err(f"bewölkt → Regen nur {c.get('Rain', 0)}× von 300, erwartet um 135")
    morning = counts("Ash.Weather.Clear", 7.0).get("Fog", 0)
    noon = counts("Ash.Weather.Clear", 13.0).get("Fog", 0)
    print(f"{TAG} Nebel aus klar: 7 Uhr {morning}×, 13 Uhr {noon}×")
    if not morning > noon * 2:
        err(f"Nebel morgens ({morning}) nicht deutlich häufiger als mittags ({noon})")
    # außerhalb der Tabelle: Gewicht 0 statt Absturz/Index −1
    m = manager()
    w1, w2 = m.call_method("TransitionWeight", (99, 0)), m.call_method("TransitionWeight", (0, 99))
    print(f"{TAG} außerhalb der Tabelle: {w1}, {w2}")
    if w1 != 0.0 or w2 != 0.0:
        err(f"TransitionWeight außerhalb der Tabelle {w1}/{w2}, erwartet 0")


STEPS = [(12.0, sequences), (13.0, None)]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


if errs:
    print(f"{TAG} FAILED ({len(errs)} Fehler)")
else:
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet")
```

(Die alte Schlusszeile `print(... PASSED/FAILED ...)` aus Task 1 entfällt; das Ergebnis kommt am Ende von Play.)

- [ ] **Step 2: Prüfung laufen lassen – muss scheitern**

Run: `Tools/run_check.sh Tools/archiv-altes-ash/check_weather_control.py ASH-WCTRLCHECK`
Expected: `FAILED` – Variablen fehlen (Daten-Teil), Play startet nicht.

- [ ] **Step 3: `Tools/archiv-altes-ash/add_weather_control.mjs` schreiben**

Kopf und Hilfsfunktionen (`rpc`, `call`, `graphNames`, `ensureFn`, `writeFn`, `ensureVars`, `compile`) wörtlich aus `Tools/archiv-altes-ash/add_paket6.mjs` Zeilen 1–100 übernehmen (gleiche Session-Logik). Dann:

```js
// Wetter Schritt 1 (03.10.2026, Plan docs/superpowers/plans/2026-10-03-wetter-schritt-1.md): Abfolgen je Jahreszeit und
// Tageszeit, Regenstärke, Neuwurf nach dem Schlafen. Überschreibt Funktionen aus add_paket6.mjs (PickNextWeather,
// SetWeather, GetTemperatureModifier, GetFormattedVariables_BPI, LoadData_BPI), add_fog.mjs (UpdateVisuals),
// add_weather_fx.mjs (GetClockText) und add_sleep_fade.mjs (FinishSkipNight) – nach einem erneuten Lauf jener Skripte
// dieses wieder ausführen. Ablauf: dieses Skript → Tools/archiv-altes-ash/setup_weather_control.py → Tools/check_weather_control.py.
const MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager.BP_AshWeatherManager";
const T = n => `(Variables|Ash|Tuning|Get${n})`;
const V = n => `(Variables|Default|Get${n})`;
const tune = { category: "Ash|Tuning" };
await ensureVars(MANAGER, [
  ["WeatherTransitions", "float", { container: "ARRAY", ...tune }], ["WeatherTimeFactors", "float", { container: "ARRAY", ...tune }],
  ["MorningStartHour", "float", tune], ["DayStartHour", "float", tune], ["EveningStartHour", "float", tune],
  ["RainStrengthMin", "float", tune], ["RainStrengthMax", "float", tune], ["DrizzleBelow", "float", tune],
  ["HeavyAbove", "float", tune], ["DrizzleName", "string", tune], ["HeavyName", "string", tune],
  ["PrecipStrength", "float", { rep: "Replicated" }], ["PickWeight", "float"]]);
await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: false });

await writeFn(MANAGER, "TimeBucket", [["Bucket", "int", "out"]], `(fn TimeBucket ()
  ; Abschnitt des Tages fuer die Tageszeit-Faktoren: 0 Nacht, 1 Morgen, 2 Tag, 3 Abend
  (bind t ${V("TimeOfDay")})
  (return (select (and (>= t ${T("MorningStartHour")}) (< t ${T("DayStartHour")})) 1
            (select (and (>= t ${T("DayStartHour")}) (< t ${T("EveningStartHour")})) 2
              (select (and (>= t ${T("EveningStartHour")}) (< t ${T("NightStartHour")})) 3 0)))))`);

await writeFn(MANAGER, "TransitionWeight", [["From", "int"], ["To", "int"], ["Weight", "float", "out"]], `(fn TransitionWeight (From To)
  ; Gewicht Wetter From -> To in der aktuellen Jahreszeit mal Tageszeit-Faktor des Ziels; ausserhalb der Liste 0
  (bind n (Utilities|Array|Length ${T("WeatherStates")}))
  (bind s (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${T("SeasonStates")} ${V("Season")}) 0))
  (bind idx (+ (* (+ (* s n) From) n) To))
  (bind tidx (+ (* (CallFunction|TimeBucket) n) To))
  (bind ok (and (< idx (Utilities|Array|Length ${T("WeatherTransitions")})) (< tidx (Utilities|Array|Length ${T("WeatherTimeFactors")}))))
  (return (select ok
    (* (Utilities|Array|Get(acopy) ${T("WeatherTransitions")} (Math|Integer|Min(Integer) idx (- (Utilities|Array|Length ${T("WeatherTransitions")}) 1)))
       (Utilities|Array|Get(acopy) ${T("WeatherTimeFactors")} (Math|Integer|Min(Integer) tidx (- (Utilities|Array|Length ${T("WeatherTimeFactors")}) 1))))
    0.0)))`);

await writeFn(MANAGER, "PickNextWeather", [], `(fn PickNextWeather ()
  ; Server: naechstes Wetter aus der Abfolge-Tabelle (Jahreszeit, aktuelles Wetter, Tageszeit). Summe 0 (Tabelle
  ; leer/zu kurz): Wetter bleibt, nur neue Dauer.
  (bind n (Utilities|Array|Length ${T("WeatherStates")}))
  (bind from (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${T("WeatherStates")} ${V("WeatherState")}) 0))
  (Variables|Default|SetPickAcc 0.0)
  (for to (range n)
    (Variables|Default|SetPickAcc (+ ${V("PickAcc")} (CallFunction|TransitionWeight :From from :To to))))
  (if (> ${V("PickAcc")} 0.0)
    (Variables|Default|SetPickRoll (Math|Random|RandomFloatinRange 0.0 ${V("PickAcc")}))
    (Variables|Default|SetPickAcc 0.0)
    (Variables|Default|SetPickIndex 0)
    (for to2 (range n)
      (Variables|Default|SetPickAcc (+ ${V("PickAcc")} (CallFunction|TransitionWeight :From from :To to2)))
      (Variables|Default|SetPickIndex (+ ${V("PickIndex")} (select (and (<= ${V("PickAcc")} ${V("PickRoll")}) (< to2 (- n 1))) 1 0))))
    (Variables|Default|SetWeatherState (Utilities|Array|Get(acopy) ${T("WeatherStates")} ${V("PickIndex")})))
  (CallFunction|RollWeatherDuration))`);
await compile(MANAGER);
console.log("ASH-WCTRL Abfolgen geschrieben");
```

In `Tools/archiv-altes-ash/add_paket6.mjs` über `writeFn(MANAGER, "PickNextWeather", ...)` einfügen:
`// ACHTUNG: Tools/archiv-altes-ash/add_weather_control.mjs schreibt PickNextWeather (Abfolgen je Jahreszeit/Tageszeit) neu – nach einem erneuten Lauf dieses Skripts add_weather_control.mjs wieder ausführen.`

- [ ] **Step 4: Ausführen**

Run: `MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/add_weather_control.mjs` · `Tools/ue_remote.py G:/Game/Tools/archiv-altes-ash/setup_weather_control.py --timeout 120`
Expected: „ASH-WCTRL Abfolgen geschrieben“, „ASH-WCTRL gespeichert True“.

- [ ] **Step 5: Prüfung grün**

Run: `Tools/run_check.sh Tools/archiv-altes-ash/check_weather_control.py ASH-WCTRLCHECK`
Expected: `PASSED`; Ausgabe z. B. „von klar: {'Clear': ~150, 'Fog': ~15, 'Overcast': ~135}“, „Nebel aus klar: 7 Uhr ~40×, 13 Uhr ~8×“.

- [ ] **Step 6: Rückfall-Prüfungen**

Run: `Tools/run_check.sh Tools/archiv-altes-ash/check_weather.py ASH-WEATHERCHECK` · `Tools/run_check.sh Tools/archiv-altes-ash/check_fog.py ASH-FOGCHECK` · `Tools/run_check.sh Tools/archiv-altes-ash/check_weather_fx.py ASH-WFXCHECK`
Expected: alle `PASSED` (Uhr-Prüfung liest `DayLengthMinutes`, gilt also für 60).

- [ ] **Step 7: Commit**

```bash
git add Tools/archiv-altes-ash/add_weather_control.mjs Tools/archiv-altes-ash/add_paket6.mjs Tools/archiv-altes-ash/check_weather_control.py Ash/Content/Ash/Systems/Weather/BP_AshWeatherManager.uasset
git commit -m "Wetter Schritt 1: Abfolgen je Jahreszeit und Tageszeit (PickNextWeather)"
```

### Task 3: Regenstärke 0–1

**Files:**
- Modify: `Tools/archiv-altes-ash/add_weather_control.mjs` (Funktionen `RollPrecipStrength`, `GetPrecipFactor`, `SetRainStrength`; neu geschrieben: `PickNextWeather`-Schluss, `SetWeather`, `GetTemperatureModifier`, `UpdateVisuals`, `GetClockText`, `GetFormattedVariables_BPI`, `LoadData_BPI`)
- Modify: `Tools/archiv-altes-ash/add_fog.mjs`, `Tools/archiv-altes-ash/add_weather_fx.mjs`, `Tools/archiv-altes-ash/add_paket6.mjs` (ACHTUNG-Hinweise an den überschriebenen Funktionen)
- Modify: `Tools/archiv-altes-ash/check_weather_control.py` (Teil „Regenstärke“)

**Interfaces:**
- Consumes: `PickNextWeather` (Task 2), `PrecipStrength`, `RainStrengthMin/Max`, `DrizzleBelow`, `HeavyAbove`, `DrizzleName`, `HeavyName`.
- Produces: `RollPrecipStrength()` (Server: `PrecipStrength` = Zufall Min–Max bei Niederschlags-Wetter, sonst 1,0), `GetPrecipFactor() -> float` (`WeatherPrecip[Wetter] × PrecipStrength`), `SetRainStrength(Strength: float)` (Konsole `ke * SetRainStrength 0.3`, nur Host).

- [ ] **Step 1: Prüfung erweitern**

In `STEPS` vor `(13.0, None)` einfügen: `(13.5, strength)`, `(25.0, strength_visible)`, `(26.0, None)`:

```python
def both():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    return [unreal.GameplayStatics.get_actor_of_class(w, mgr_cls) for w in ws]


def strength():
    m = manager()
    m.call_method("SetTimeOfDay", (13.0,))
    vals = []
    for _ in range(100):
        m.call_method("SetWeather", (tagv("Ash.Weather.Overcast"),))
        m.call_method("PickNextWeather")
        if str(m.get_editor_property("WeatherState").tag_name) == "Ash.Weather.Rain":
            vals.append(m.get_editor_property("PrecipStrength"))
    print(f"{TAG} Regenstärken: {len(vals)} Würfe, min {min(vals):.2f} max {max(vals):.2f}")
    if not vals or min(vals) < 0.2 or max(vals) > 1.0 or max(vals) - min(vals) < 0.4:
        err("Regenstärke nicht zufällig zwischen 0,2 und 1,0")
    # Konsole: voller Regen bleibt voll (Handtests)
    unreal.SystemLibrary.execute_console_command(m.get_world(), "ke * SetWeatherIndex 2")
    if m.get_editor_property("PrecipStrength") != 1.0:
        err(f"SetWeatherIndex 2: Stärke {m.get_editor_property('PrecipStrength')}, erwartet 1,0")
    unreal.SystemLibrary.execute_console_command(m.get_world(), "ke * SetRainStrength 0.3")
    st["mod_light"] = m.call_method("GetTemperatureModifier")
    st["text_light"] = m.call_method("GetClockText")
    # Spielstand ohne Stärke (alter Stand) -> 1,0
    vars_ = list(m.call_method("GetFormattedVariables_BPI"))
    if not any("PrecipStrength" in v for v in vars_):
        err("PrecipStrength fehlt in GetFormattedVariables_BPI")


def strength_visible():
    ms = both()
    for m, who in zip(ms, ("Host", "Mitspieler")):
        ps = m.get_editor_property("PrecipStrength")
        rain = m.get_editor_property("RainBlend")
        txt = m.call_method("GetClockText")
        print(f"{TAG} {who}: Stärke {ps:.2f}, RainBlend {rain:.2f}, Anzeige „{txt}“")
        if abs(ps - 0.3) > 0.01:
            err(f"{who}: Stärke {ps}, erwartet 0,3 (repliziert)")
        if abs(rain - 0.3) > 0.05:
            err(f"{who}: RainBlend {rain:.2f}, erwartet ca. 0,3")
        if "Nieselregen" not in txt:
            err(f"{who}: Anzeige „{txt}“, erwartet „Nieselregen“")
    # 13 Uhr: kein Nacht-Abzug, also nur Wetter: −6 × (0,5 + 0,5 · 0,3) = −3,9
    if abs(st["mod_light"] - (-3.9)) > 0.05:
        err(f"Temperatur bei Nieselregen {st['mod_light']:.2f}, erwartet −3,9")
```

- [ ] **Step 2: Prüfung laufen lassen – muss scheitern**

Run: `Tools/run_check.sh Tools/archiv-altes-ash/check_weather_control.py ASH-WCTRLCHECK`
Expected: `FAILED` – „Regenstärke nicht zufällig …“, „SetRainStrength“ unbekannt, Anzeige ohne „Nieselregen“.

- [ ] **Step 3: Funktionen in `add_weather_control.mjs` ergänzen**

Nach `PickNextWeather` (dessen letzte Zeile wird `(CallFunction|RollPrecipStrength) (CallFunction|RollWeatherDuration))`):

```js
const LOOK = (states, state, values) =>
  `(* (Utilities|Array|Get(acopy) ${T(values)} (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${T(states)} ${V(state)}) 0))
      (select (>= (Utilities|Array|FindItem ${T(states)} ${V(state)}) 0) 1.0 0.0))`;
const PRECIP = LOOK("WeatherStates", "WeatherState", "WeatherPrecip");

await writeFn(MANAGER, "RollPrecipStrength", [], `(fn RollPrecipStrength ()
  ; Server: Staerke des Niederschlags fuer das neue Wetter (Niesel- bis Starkregen); ohne Niederschlag 1,0
  (Variables|Default|SetPrecipStrength (select (> ${PRECIP} 0.0)
    (Math|Random|RandomFloatinRange ${T("RainStrengthMin")} ${T("RainStrengthMax")}) 1.0)))`);

await writeFn(MANAGER, "GetPrecipFactor", [["Factor", "float", "out"]], `(fn GetPrecipFactor ()
  (return (* ${PRECIP} ${V("PrecipStrength")})))`);

await writeFn(MANAGER, "SetRainStrength", [["Strength", "float"]], `(fn SetRainStrength (Strength)
  ; Konsole (Host): ke * SetRainStrength 0.3
  (if (Networking|HasAuthority)
    (Variables|Default|SetPrecipStrength (Math|Float|Clamp Strength 0.0 1.0))
    (else
      (Development|PrintString :InString "Nur im Fenster des Hosts (das Fenster im Editor) - hier aendert der Befehl nichts." :bPrintToScreen true :bPrintToLog true :Duration 6.0))))`);

await writeFn(MANAGER, "SetWeather", [["NewState", { refPath: "/Script/GameplayTags.GameplayTag" }]], `(fn SetWeather (NewState)
  ; Server: Wetter festlegen (Laden, Test, Konsole) - volle Staerke, damit Handtests sichtbaren Regen zeigen
  (if (Networking|HasAuthority)
    (Variables|Default|SetWeatherState NewState)
    (Variables|Default|SetPrecipStrength 1.0)
    (CallFunction|RollWeatherDuration)
    (else
      (Development|PrintString :InString "Nur im Fenster des Hosts (das Fenster im Editor) - hier aendert der Befehl nichts." :bPrintToScreen true :bPrintToLog true :Duration 6.0))))`);

await writeFn(MANAGER, "GetTemperatureModifier", [["Modifier", "float", "out"]], `(fn GetTemperatureModifier ()
  ; Wetter (Regen nach Staerke: halb bis voll) plus Nacht
  (bind night (CallFunction|IsNight))
  (bind scale (select (> ${PRECIP} 0.0) (+ 0.5 (* 0.5 ${V("PrecipStrength")})) 1.0))
  (return (+ (* ${LOOK("WeatherStates", "WeatherState", "WeatherTempMods")} scale)
             (select night ${T("NightTempMod")} 0.0))))`);
```

`UpdateVisuals`: den Code aus `Tools/archiv-altes-ash/add_fog.mjs:184-210` wörtlich übernehmen und nur die zwei Niederschlags-Ziele ändern:
`:Target (select snowing 0.0 (CallFunction|GetPrecipFactor))` (Regen) und `:Target (select snowing (CallFunction|GetPrecipFactor) 0.0)` (Schnee).

`GetClockText`: den Code aus `Tools/archiv-altes-ash/add_weather_fx.mjs:214-226` übernehmen; `WNAME` wird:

```js
const RAINNAME = `(select (< ${V("PrecipStrength")} ${T("DrizzleBelow")}) ${T("DrizzleName")}
  (select (> ${V("PrecipStrength")} ${T("HeavyAbove")}) ${T("HeavyName")} ${BASENAME}))`;
// BASENAME = bisheriger Name aus WeatherNames; RAINNAME nur, wenn (> PRECIP 0)
const WNAME = `(select snowing ${T("SnowName")} (select (> ${PRECIP} 0.0) ${RAINNAME} ${BASENAME}))`;
```

`GetFormattedVariables_BPI` / `LoadData_BPI`: Code aus `Tools/archiv-altes-ash/add_paket6.mjs:385-414` übernehmen, je eine Zeile ergänzen:
`(Utilities|Array|Add (Variables|Default|GetSaveVars) (SaveLibrary|Conversions|Float|FormatFloatVariabletoString "PrecipStrength" ${V("PrecipStrength")}))` und beim Laden
`(bind (okStrength strength) (SaveLibrary|Conversions|Float|GetFormattedVariableFloatValue vars "PrecipStrength"))` · `(Variables|Default|SetPrecipStrength (select okStrength strength 1.0))`.

ACHTUNG-Hinweise in `add_fog.mjs` (über `UpdateVisuals`), `add_weather_fx.mjs` (über `GetClockText`), `add_paket6.mjs` (über `SetWeather`, `GetTemperatureModifier`, `GetFormattedVariables_BPI`).

- [ ] **Step 4: Ausführen und Prüfung grün**

Run: `MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/add_weather_control.mjs` · `Tools/ue_remote.py G:/Game/Tools/archiv-altes-ash/setup_weather_control.py` · `Tools/run_check.sh Tools/archiv-altes-ash/check_weather_control.py ASH-WCTRLCHECK`
Expected: `PASSED`; „Regenstärken: ~45 Würfe, min ~0.2 max ~1.0“, beide Fenster „… – Nieselregen“.

- [ ] **Step 5: Rückfall-Prüfungen** – `check_weather.py`, `check_weather_fx.py`, `check_fog.py`, `check_survival.py` (Feuer im Regen), `check_camp_fire.py` → alle `PASSED`.

- [ ] **Step 6: Commit**

```bash
git add Tools/archiv-altes-ash/add_weather_control.mjs Tools/archiv-altes-ash/add_fog.mjs Tools/archiv-altes-ash/add_weather_fx.mjs Tools/archiv-altes-ash/add_paket6.mjs Tools/archiv-altes-ash/check_weather_control.py Ash/Content/Ash/Systems/Weather/BP_AshWeatherManager.uasset
git commit -m "Wetter Schritt 1: Regenstaerke (Niesel- bis Starkregen), Anzeige, Temperatur, Speichern"
```

### Task 4: Neues Wetter nach dem Durchschlafen

**Files:**
- Modify: `Tools/archiv-altes-ash/add_weather_control.mjs` (`FinishSkipNight` der GameState neu, mit Wetter-Wurf)
- Modify: `Tools/archiv-altes-ash/add_sleep_fade.mjs` (ACHTUNG-Hinweis bei `FinishSkipNight`)
- Modify: `Tools/archiv-altes-ash/check_weather_control.py` (Teil „Schlafen“)

**Interfaces:**
- Consumes: `PickNextWeather` (Task 2/3), `SkipToMorning`, `WakePlayer` (bestehend).
- Produces: `BP_AshGameState.FinishSkipNight` würfelt nach dem Sprung auf den Morgen das Wetter neu (Morgen-Abschnitt der Tageszeit-Faktoren gilt).

- [ ] **Step 1: Prüfung erweitern**

In `STEPS` vor dem Ende: `(27.0, sleep_prep)`, `(29.0, sleep_check)`:

```python
def sleep_prep():
    m = manager()
    m.call_method("SetTimeOfDay", (23.0,))
    m.call_method("SetWeather", (tagv("Ash.Weather.Rain"),))
    st["left_before"] = m.get_editor_property("WeatherSecondsLeft")   # lesen ist erlaubt, setzen nicht
    gs = unreal.GameplayStatics.get_game_state(m.get_world())
    gs.call_method("FinishSkipNight")


def sleep_check():
    m = manager()
    left, t = m.get_editor_property("WeatherSecondsLeft"), m.get_editor_property("TimeOfDay")
    print(f"{TAG} nach dem Schlafen: {t:.2f} Uhr, Wetter {m.get_editor_property('WeatherState').tag_name}, Rest {left:.0f} s")
    if not (5.9 < t < 6.5):
        err(f"nach dem Schlafen {t:.2f} Uhr, erwartet ca. 6")
    if abs(left - (st["left_before"] - 2.0)) < 1.0:
        err(f"Wetter nach dem Schlafen nicht neu bestimmt (Restdauer läuft einfach weiter: vorher {st['left_before']:.0f} s)")
```

- [ ] **Step 2: Prüfung laufen lassen – muss scheitern**

Expected: `FAILED` – „Wetter nach dem Schlafen nicht neu bestimmt“.

- [ ] **Step 3: `FinishSkipNight` in `add_weather_control.mjs`**

```js
const GAMESTATE = "/Game/Ash/Core/BP_AshGameState.BP_AshGameState";
await writeFn(GAMESTATE, "FinishSkipNight", [], `(fn FinishSkipNight ()
  ; alle schlafen: Uhr auf den Morgen, alle wecken, Wetter fuer den Morgen neu bestimmen (Fragerunde Wetter E3)
  (Variables|Default|SetSkipPending false)
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (bind hours (Class|BPAshWeatherManager|SkipToMorning :self manager))
      (for ps (Variables|GameState|GetPlayerArray)
        (CallFunction|WakePlayer :PlayerState ps :Hours hours))
      (Class|BPAshWeatherManager|PickNextWeather :self manager))
    (:"Is Not Valid")))`);
await compile(GAMESTATE);
```

ACHTUNG-Hinweis in `Tools/archiv-altes-ash/add_sleep_fade.mjs` über `writeFn(GAMESTATE, "FinishSkipNight", ...)`.

- [ ] **Step 4: Ausführen, Prüfung grün**

Run: `MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/add_weather_control.mjs` · Speichern GameState (`Tools/archiv-altes-ash/setup_sleep_fade.py` speichert ihn mit) · `Tools/run_check.sh Tools/archiv-altes-ash/check_weather_control.py ASH-WCTRLCHECK`
Expected: `PASSED`. Rückfall: `Tools/run_check.sh Tools/archiv-altes-ash/check_survival.py ASH-SURVIVALCHECK` (Schlafen) `PASSED`.

- [ ] **Step 5: Commit**

```bash
git add Tools/archiv-altes-ash/add_weather_control.mjs Tools/archiv-altes-ash/add_sleep_fade.mjs Tools/archiv-altes-ash/check_weather_control.py Ash/Content/Ash/Core/BP_AshGameState.uasset
git commit -m "Wetter Schritt 1: nach dem Durchschlafen neues Wetter"
```

### Task 5: Abschluss – Tabellen-Export, Doku, Handtest

**Files:**
- Modify: `docs/analysis/2026-10-01-offene-punkte.md`, `docs/tests/week-06-checkliste.md` (Prüfungs-Tabelle + Handtest-Punkte), Testseite „Ash Testlauf Nachtrag“ (neue Gruppe „Wetter Schritt 1“)
- Run: `Tools/archiv-altes-ash/export_tables.py`

- [ ] **Step 1: Alle Prüfungen**

Run nacheinander: `check_weather_control.py`, `check_weather.py`, `check_weather_fx.py`, `check_fog.py`, `check_survival.py`, `check_valley_sky.py`, `check_camp_fire.py`, `check_lumen_option.py`, `check_foliage_resources.py`
Expected: alle `PASSED`.

- [ ] **Step 2: Handtest-Punkte ergänzen** (Testseite, Gruppe „Wetter Schritt 1“): „Bewölkt“ (`ke * SetWeatherIndex 3`: grauer Himmel, kein Regen, Anzeige „bewölkt“), „Nieselregen“ (`ke * SetRainStrength 0.3`: dünner Regen, Anzeige „Nieselregen“), „Starkregen“ (`ke * SetRainStrength 1`), „Wetter folgt aufeinander“ (eine Stunde spielen: kein Regen direkt aus klarem Himmel), „Spieltag 60 Minuten“ (eine Spielstunde = 150 s), „Nach dem Schlafen neues Wetter“.

- [ ] **Step 3: Tabellen exportieren, Doku, Commit**

```bash
"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py G:/Game/Tools/archiv-altes-ash/export_tables.py
git add Tools/ash_tables docs/analysis/2026-10-01-offene-punkte.md docs/tests/week-06-checkliste.md
git commit -m "Wetter Schritt 1 abgeschlossen: Pruefungen, Handtest-Punkte, Tabellen-Export"
```
