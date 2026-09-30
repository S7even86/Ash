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
# Basis für eigene Actors, die ESRPG mitspeichern soll: Python/MCP können einem Blueprint keine Schnittstelle geben,
# deshalb ist BP_AshSaveActor eine Kopie des kleinsten ESRPG-Actors mit BPI_SaveData (BP_PatrolPoint: leerer
# Ereignis-Graph, SaveID, SaveData_BPI schreibt Klasse + Transform + GetFormattedVariables_BPI). Die Wegpunkt-Variablen
# entfernt add_paket6.mjs, die Wegpunkt-Bauteile (Pfeile, Navigations-Auslöser) dieses Skript.
SAVE_ACTOR = "/Game/Ash/Core/BP_AshSaveActor"
SAVE_ACTOR_SOURCE = ESRPG + "Misc/NpcSystem/BP_PatrolPoint"
ASSETS = [
    ("/Game/Ash/Core", "BP_AshSaveActor", SAVE_ACTOR_SOURCE),
    ("/Game/Ash/Systems/Survival", "BFL_AshTemperature", None),
    ("/Game/Ash/Core", "BFL_AshWorld", None),
    ("/Game/Ash/Systems/Weather", "BP_AshSkyDriver", "/Script/Engine.Actor"),
    ("/Game/Ash/Systems/Weather", "BP_AshWeatherManager", SAVE_ACTOR),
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
        # Sichtbares je Wetter (an BP_AshSkyDriver): zusätzliche Nebeldichte, Anteil Bewölkung (dämpft die Sonne)
        "WeatherFogAdd": [0.0, 0.10, 0.03],
        "WeatherOvercast": [0.0, 0.5, 0.8],
        "VisualBlendSpeed": 0.5,       # Tempo, mit dem Nebel/Bewölkung beim Wetterwechsel überblenden
        # Jahreszeiten: Luft-Temperatur tags/nachts in °C, Wachstum. Der Slice spielt im Herbst.
        "SeasonStates": tags("Ash.Season.", ["Spring", "Summer", "Autumn", "Winter"]),
        "SeasonDayTemps": [14.0, 22.0, 12.0, 2.0],
        "SeasonNightTemps": [6.0, 14.0, 4.0, -6.0],
        "SeasonGrowth": [1.0, 1.0, 0.7, 0.0],
        # Netz: immer für alle relevant, 1 Meldung je Sekunde (die Uhr läuft auf den Rechnern mit)
        "replicates": True, "always_relevant": True, "net_update_frequency": 1.0,
        # Speichern: feste negative Nummer = "gehört zur Karte". ESRPG zerstört beim Laden jeden Actor mit SaveID >= 0
        # und erzeugt ihn neu; mit negativer Nummer bekommt der vorhandene Manager nur seine Daten.
        "SaveID": -900001,
    },
    "BP_AshSkyDriver": {
        "SunYaw": -30.0,               # Himmelsrichtung der Sonnenbahn
        "DayIntensity": 6.0,           # Sonne am Tag (Lux, wie in der Engine-Vorlage)
        "MoonIntensity": 0.3,          # Mond in der Nacht
        "OvercastSunLoss": 0.7,        # volle Bewölkung nimmt der Sonne so viel (0–1)
    },
    "BP_AshGameMode": {
        "game_state_class": "/Game/Ash/Core/BP_AshGameState",
    },
}

tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
for folder, name, parent in ASSETS:
    if eal.does_asset_exist(f"{folder}/{name}"):
        bp = unreal.load_asset(f"{folder}/{name}")
        # schon vorhanden, aber noch mit anderer Elternklasse (Manager war zuerst ein einfacher Actor)
        if parent and parent.startswith("/Game/Ash/"):
            want = unreal.load_asset(parent).generated_class()
            if unreal.BlueprintEditorLibrary.get_blueprint_parent_class(bp) != want:
                unreal.BlueprintEditorLibrary.reparent_blueprint(bp, want)
                unreal.BlueprintEditorLibrary.compile_blueprint(bp)
                print(f"ASH-P6 {name}: Elternklasse -> {want.get_name()}")
        continue
    if parent == SAVE_ACTOR_SOURCE:
        bp = eal.duplicate_asset(parent, f"{folder}/{name}")
        handles = sds.k2_gather_subobject_data_for_blueprint(bp)
        gone = []
        for h in handles[1:]:
            obj = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
            if obj and obj.get_name().split("_GEN_VARIABLE")[0] in ("Arrow", "GuardFacing", "NavigationInvoker"):
                gone.append(obj.get_name())
                sds.delete_subobject(handles[0], h, bp)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        print("ASH-P6 angelegt (Kopie von BP_PatrolPoint):", bp.get_path_name(), "| Bauteile entfernt:", sorted(set(gone)))
        continue
    if parent is None:
        factory = unreal.BlueprintFunctionLibraryFactory()
    else:
        factory = unreal.BlueprintFactory()
        cls = unreal.load_class(None, parent) if parent.startswith("/Script/") else unreal.load_asset(parent).generated_class()
        # (BP_AshSaveActor steht in ASSETS vor seinen Kindern)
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
    # Himmel der Testkarte: Nebel-Actor (falls die Karte keinen hat) und der Himmels-Treiber, der Sonne/Mond nach der
    # Spieluhr stellt. Im Tal übernimmt das die MGE-Tageszeit (BP_AshSkyDriver_MGE, Tools/setup_valley.py).
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    labels = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    added = []
    if not any(isinstance(a, unreal.ExponentialHeightFog) for a in labels.values()):
        fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0.0, 0.0, 200.0))
        fog.set_actor_label("Ash_Sky_Fog")
        fog.component.set_editor_property("fog_density", 0.02)
        added.append("Ash_Sky_Fog")
    if "Ash_SkyDriver" not in labels:
        drv = eas.spawn_actor_from_class(unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshSkyDriver").generated_class(), unreal.Vector(0.0, 0.0, 300.0))
        drv.set_actor_label("Ash_SkyDriver")
        added.append("Ash_SkyDriver")
    if added:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print("ASH-P6 L_AshTests Himmel: neu", added)
