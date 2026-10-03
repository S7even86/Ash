# Prüfung Wetter Schritt 1 (03.10.2026, Plan docs/superpowers/plans/2026-10-03-wetter-schritt-1.md).
# Aufruf: Tools/run_check.sh Tools/check_weather_control.py ASH-WCTRLCHECK   (Editor offen, kein Play)
import unreal

TAG = "ASH-WCTRLCHECK"
errs = []
mgr_bp = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager")
cdo = unreal.get_default_object(mgr_bp.generated_class())


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


def tag_name(t):
    return t.export_text().split('"')[1] if '"' in t.export_text() else ""


def prop(name):
    try:
        return cdo.get_editor_property(name)
    except Exception:
        err(f"Variable {name} fehlt am Wettermanager")
        return None


states = [tag_name(t) for t in prop("WeatherStates") or []]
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
    if prop(name) is not None and abs(prop(name) - want) > 1e-6:
        err(f"{name} {prop(name)}, erwartet {want}")
print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
