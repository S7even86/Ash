# Wetter Schritt 1 (03.10.2026): Stellwerte für Abfolgen je Jahreszeit, Tageszeit-Faktoren und Regenstärke am
# BP_AshWeatherManager. Variablen legt Tools/add_weather_control.mjs an – erst das, dann dieses Skript.
# Plätze der Zustände: 0 klar, 1 Nebel, 2 Regen, 3 bewölkt. Werte sind Gewichte (müssen nicht 1 ergeben).
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_weather_control.py --timeout 120   (Editor offen, kein Play)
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
    raise RuntimeError(f"ASH-WCTRL: Variablen fehlen {missing} – erst MSYS_NO_PATHCONV=1 node Tools/add_weather_control.mjs")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bp.modify()
print("ASH-WCTRL gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
