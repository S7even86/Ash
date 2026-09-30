# Paket 6 (Wetter, Temperatur, Müdigkeit, Schlafen, Lagerfeuer): legt die Assets an, setzt Standardwerte, speichert.
# Mehrfach ausführbar. Die Logik (Variablen, Funktionen) schreibt Tools/add_paket6.mjs über die Blueprint-DSL.
# Reihenfolge: dieses Skript (leere Assets) -> add_paket6.mjs (Logik) -> dieses Skript (Standardwerte, Speichern)
#   -> Prüfungen Tools/check_temperature.py (ohne Play) und Tools/check_weather.py (Play).
# Stellwerte stehen hier (Quelle im Repo), nicht in Tabellen: Python kann keine eigenen Tabellen-Structs anlegen.
import unreal

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-P6: Play-Sitzung läuft – erst beenden")

ESRPG = "/Game/EasySurvivalRPG/Blueprints/"
# (Ordner, Name, Elternklasse als Pfad oder None = Funktionsbibliothek)
ASSETS = [
    ("/Game/Ash/Systems/Survival", "BFL_AshTemperature", None),
    ("/Game/Ash/Core", "BFL_AshWorld", None),
    ("/Game/Ash/Systems/Weather", "BP_AshWeatherManager", "/Script/Engine.Actor"),
    ("/Game/Ash/Core", "BP_AshGameState", ESRPG + "Game/GameStates/BP_GameState_Base"),
    ("/Game/Ash/Core", "BP_AshGameMode", ESRPG + "Game/GameModes/BP_GameMode_Game"),
]


def tag(name):
    t = unreal.GameplayTag()
    t.import_text(f'(TagName="{name}")')
    return t


def tags(prefix, names):
    return [tag(prefix + n) for n in names]


# Standardwerte je Blueprint (Klassen-Standardobjekt); greifen erst, wenn add_paket6.mjs die Variablen angelegt hat
DEFAULTS = {
    "BP_AshWeatherManager": {
        "TimeOfDay": 8.0, "DayCount": 1, "Season": tag("Ash.Season.Autumn"), "WeatherState": tag("Ash.Weather.Clear"),
        "DayLengthMinutes": 40.0,      # ein Spieltag in Minuten Echtzeit
        "MorningHour": 6.0,            # Schlafen überspringt bis hierher
        "NightStartHour": 22.0, "NightEndHour": 6.0, "NightTempMod": -8.0,
        # Wetter: gleich lange Listen. Gewicht = Häufigkeit (Herbst), TempMod in °C, Dauer in Minuten Echtzeit
        "WeatherStates": tags("Ash.Weather.", ["Clear", "Fog", "Rain"]),
        "WeatherWeights": [0.6, 0.2, 0.2],
        "WeatherTempMods": [0.0, -3.0, -6.0],
        "WeatherMinMinutes": [20.0, 10.0, 10.0],
        "WeatherMaxMinutes": [60.0, 25.0, 30.0],
        # Jahreszeiten: Luft-Temperatur tags/nachts in °C, Wachstum. Der Slice spielt im Herbst.
        "SeasonStates": tags("Ash.Season.", ["Spring", "Summer", "Autumn", "Winter"]),
        "SeasonDayTemps": [14.0, 22.0, 12.0, 2.0],
        "SeasonNightTemps": [6.0, 14.0, 4.0, -6.0],
        "SeasonGrowth": [1.0, 1.0, 0.7, 0.0],
        # Netz: immer für alle relevant, 1 Meldung je Sekunde (die Uhr läuft auf den Rechnern mit)
        "replicates": True, "always_relevant": True, "net_update_frequency": 1.0,
    },
    "BP_AshGameMode": {
        "game_state_class": "/Game/Ash/Core/BP_AshGameState",
    },
}

tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
for folder, name, parent in ASSETS:
    if eal.does_asset_exist(f"{folder}/{name}"):
        continue
    if parent is None:
        factory = unreal.BlueprintFunctionLibraryFactory()
    else:
        factory = unreal.BlueprintFactory()
        cls = unreal.load_class(None, parent) if parent.startswith("/Script/") else unreal.load_asset(parent).generated_class()
        factory.set_editor_property("parent_class", cls)
    bp = tools.create_asset(name, folder, unreal.Blueprint, factory)
    print("ASH-P6 angelegt:", bp.get_path_name())

saved = []
for folder, name, parent in ASSETS:
    bp = unreal.load_asset(f"{folder}/{name}")
    values = DEFAULTS.get(name, {})
    if values:
        cdo = unreal.get_default_object(bp.generated_class())
        try:
            for key, value in values.items():
                if key.endswith("_class"):   # Klassen-Verweis: Pfad des Blueprints
                    value = unreal.load_asset(value).generated_class()
                cdo.set_editor_property(key, value)
            unreal.BlueprintEditorLibrary.compile_blueprint(bp)
            cdo = unreal.get_default_object(bp.generated_class())
            print(f"ASH-P6 {name}:", {k: cdo.get_editor_property(k) for k in values})
        except Exception as e:  # Variablen fehlen noch -> erst add_paket6.mjs ausführen
            print(f"ASH-P6 {name}: Standardwerte noch nicht gesetzt (erst add_paket6.mjs):", e)
    bp.modify()
    saved.append((name, eal.save_loaded_asset(bp, only_if_is_dirty=False)))
print("ASH-P6 gespeichert:", saved)

# Testkarte: Spielmodus BP_AshGameMode (sonst gäbe es dort keinen Wettermanager). Nur wenn sie gerade offen ist;
# das Tal stellt Tools/setup_valley.py um.
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world.get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshTests"):
    gm = unreal.load_asset("/Game/Ash/Core/BP_AshGameMode").generated_class()
    ws = world.get_world_settings()
    if ws.get_editor_property("default_game_mode") != gm:
        ws.set_editor_property("default_game_mode", gm)
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print("ASH-P6 L_AshTests Spielmodus:", ws.get_editor_property("default_game_mode").get_name())
