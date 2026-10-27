# Werte für Tag und Nacht nach echter Sonne (27.10.2026, Kapitel 12 Aufgabe 2). Nach Tools/add_sun_times.mjs ausführen.
# Editor offen, kein Play. Speichert nur BP_AshWeatherManager. Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_sun_times.py
# Sonnenzeiten: Monatsmitte (April, Juli, Oktober, Januar), 51° N, 10° O, MEZ mit Sommerzeit – gleiche Rechnung wie UDS
# (NOAA-Näherung: Sonnenhöhe -0,833° für Auf-/Untergang, -6° für das Ende der bürgerlichen Dämmerung).
# Reihenfolge wie SeasonStates: Frühling, Sommer, Herbst, Winter.
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-SUN: Play läuft – erst beenden")
PATH = "/Game/Ash/Systems/Weather/BP_AshWeatherManager"
bp = unreal.load_asset(PATH)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
cdo = unreal.get_default_object(bp.generated_class())
VALUES = {
    "SeasonSunrise": [6.45, 5.36, 7.69, 8.29],
    "SeasonSunset": [20.22, 21.50, 18.50, 16.67],
    "NightAfterSunset": 0.6,     # bürgerliche Dämmerung (Sonne 6° unter dem Horizont), danach ist es dunkel
    "NightBeforeSunrise": 0.6,
    "MorningLength": 2.3,        # Morgen bis gut zwei Stunden nach Sonnenaufgang (vorher fest 5–10 Uhr)
    "EveningLead": 1.5,          # Abend ab anderthalb Stunden vor Sonnenuntergang (vorher fest 17–22 Uhr)
    "TwilightSunSide": 0.5,      # Dämmerung reicht eine halbe Stunde auf die Tagseite von Auf-/Untergang
    "TwilightSlowdown": 1.35,    # Uhr in der Dämmerung langsamer: je 1,1 Spielstunden ≈ 3,7 echte Minuten, zusammen ≈ 7,4 (H5: 6–8)
    "SleepAfterSunset": 1.0,     # Schlafen geht ab einer Stunde nach Sonnenuntergang (vorher fest ab 20 Uhr)
}
for k, v in VALUES.items():
    cdo.set_editor_property(k, v)
print("ASH-SUN Werte:", ", ".join(f"{k}={cdo.get_editor_property(k)}" for k in VALUES))
print("ASH-SUN gespeichert:", unreal.EditorAssetLibrary.save_asset(PATH, only_if_is_dirty=False))
