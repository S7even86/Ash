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
    # Tal: Grundwerte kommen aus der MGE-Tageszeit (Verweis auf Hersteller-Inhalt nur in dieser Klasse)
    ("/Game/Ash/Systems/Weather", "BP_AshSkyDriver_MGE", "/Game/Ash/Systems/Weather/BP_AshSkyDriver"),
    ("/Game/Ash/Systems/Weather", "BP_AshWeatherManager", SAVE_ACTOR),
    ("/Game/Ash/Core", "BP_AshGameState", ESRPG + "Game/GameStates/BP_GameState_Base"),
    ("/Game/Ash/Core", "BP_AshGameMode", ESRPG + "Game/GameModes/BP_GameMode_Game"),
    ("/Game/Ash/Systems/Survival", "AC_AshTemperature", "/Script/Engine.ActorComponent"),
    ("/Game/Ash/Systems/Survival", "BP_AshStatusEffect_Cold", ESRPG + "Abilities/StatusEffects/Base/BP_StatusEffect_OverrideSpeed"),
    ("/Game/Ash/Systems/Survival", "AC_AshFatigue", "/Script/Engine.ActorComponent"),
    ("/Game/Ash/Items", "BP_AshBed", ESRPG + "InteractionObjects/BuildingObjects/Placeable/BP_Building_Bed"),
    ("/Game/Ash/UI", "WBP_AshSurvivalInfo", "WIDGET"),   # Anzeige oben rechts: Uhr/Wetter, Temperatur, Müdigkeit
]
# Bauteile an der Spielfigur: (Blueprint der Figur, Blueprint des Bauteils, Name des Bauteils)
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
ATTACH = [
    (PLAYER, "/Game/Ash/Systems/Survival/AC_AshTemperature", "AshTemperature"),
    (PLAYER, "/Game/Ash/Systems/Survival/AC_AshFatigue", "AshFatigue"),
]
EFFECTS = ESRPG + "DataTables/DT_StatusEffects"


def tag(name):
    t = unreal.GameplayTag()
    t.import_text(f'(TagName="{name}")')
    return t


def tags(prefix, names):
    return [tag(prefix + n) for n in names]


def effect(row):
    """Griff auf eine Zeile in DT_StatusEffects (Zeilen: Tools/ash_tables/apply_paket6.py)."""
    return unreal.DataTableRowHandle(data_table=unreal.load_asset(EFFECTS), row_name=row)


# Standardwerte je Blueprint (Klassen-Standardobjekt); greifen erst, wenn add_paket6.mjs die Variablen angelegt hat
DEFAULTS = {
    "BP_AshWeatherManager": {
        "TimeOfDay": 8.0, "DayCount": 1, "Season": tag("Ash.Season.Autumn"), "WeatherState": tag("Ash.Weather.Clear"),
        "DayLengthMinutes": 60.0,      # ein Spieltag in Minuten Echtzeit (03.10.: 40 → 60, Fragerunde Wetter B2)
        "MorningHour": 6.0,            # Schlafen überspringt bis hierher
        "NightStartHour": 22.0, "NightEndHour": 6.0, "NightTempMod": -8.0,
        "SleepFromHour": 20.0,         # ab dieser Uhrzeit (bis MorningHour) überspringt gemeinsames Schlafen die Nacht
        "RainState": tag("Ash.Weather.Rain"),   # dieses Wetter löscht Lagerfeuer ohne Dach
        # Wetter: gleich lange Listen. Gewicht = Häufigkeit (Herbst), TempMod in °C, Dauer in Minuten Echtzeit
        "WeatherStates": tags("Ash.Weather.", ["Clear", "Fog", "Rain", "Overcast"]),   # Plätze = Spielstand/Konsole, nur anhängen
        "WeatherWeights": [0.6, 0.2, 0.2, 0.0],   # nur noch Rückfall, wenn WeatherTransitions fehlt (Wetter Schritt 1)
        "WeatherTempMods": [0.0, -3.0, -6.0, -2.0],
        "WeatherMinMinutes": [20.0, 10.0, 10.0, 15.0],
        "WeatherMaxMinutes": [60.0, 25.0, 30.0, 40.0],
        # Sichtbares je Wetter (an BP_AshSkyDriver): zusätzliche Nebeldichte, Anteil Bewölkung (dämpft die Sonne)
        "FireShelterHeight": 500.0,    # so hoch über einem Lagerfeuer zählt etwas als Dach (cm)
        "WeatherFogAdd": [0.0, 0.10, 0.03, 0.02],
        "WeatherOvercast": [0.0, 0.8, 0.8, 0.6],   # 02.10.: Nebel 0,5 → 0,8 (weicheres, graueres Licht; Tools/setup_fog.py)
        "WeatherNames": ["klar", "Nebel", "Regen", "bewölkt"],   # für die Anzeige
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
    "AC_AshTemperature": {
        "BodyTemperature": 50.0, "TargetTemperature": 50.0,   # 50 = neutral
        "TemperatureState": tag("Ash.Temperature.Normal"),
        "StateTags": tags("Ash.Temperature.", ["Normal", "Cold", "Freezing"]),   # Platz = Stufe 0/1/2
        "ColdBelow": 30.0, "FreezingBelow": 15.0,
        "ChangePerSecond": 1.0,        # so schnell nähert sich die Körpertemperatur ihrem Zielwert (Punkte je Sekunde)
        "NoManagerBaseTemp": 15.0,     # Luft-Temperatur auf Karten ohne Wettermanager
        "HeatRadius": 600.0, "HeatStrength": 25.0,   # brennendes Lagerfeuer/Ofen: volle Wärme am Feuer, 0 ab Radius (cm)
        "TorchRadius": 250.0, "TorchHeat": 8.0,      # Stand-, Wand- und geworfene Fackel
        # Fackel in der Hand: wärmt den Träger mit ca. 2,4 (= +1,6 °C gefühlt) – allein rettet sie nicht vor dem Erfrieren
        "HandTorchRadius": 200.0, "HandTorchHeat": 4.0,
        "ShelterHeight": 400.0,        # so hoch über dem Kopf zählt etwas als Dach (cm)
        "ColdEffect": effect("Ash_Cold"), "FreezingEffect": effect("Ash_Freezing"),
        "StateNames": ["", " – kalt", " – frierend"],   # Zusatz in der Anzeige je Stufe
        "replicates": True,
    },
    "AC_AshFatigue": {
        "Fatigue": 0.0,                # 0 = ausgeruht, 100 = völlig übermüdet
        "PerHour": 4.0,                # Zuwachs je wacher Spielstunde (16 Stunden wach = 64)
        "SleepRecoveryPerHour": 30.0,  # Erholung je geschlafener Stunde × Güte des Schlafplatzes (Bett 1,0, Schlafrolle 0,3)
        "ExhaustedAbove": 80.0, "ExhaustedEffect": effect("Ash_Exhausted"),
        "LastHourSeen": -1,
        "replicates": True,
    },
    "BP_AshBed": {
        "BedQuality": 1.0,
    },
    "BP_AshGameState": {},
    "BP_AshStatusEffect_Cold": {
        # ESRPG ersetzt damit Gehen (250), Laufen (450) und Sprinten (600) – unterkühlt geht nur noch langsames Laufen
        "OverridedWalkSpeed": 300.0, "OverriddedWalkInterpSpeed": 5.0,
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
    if parent == "WIDGET":
        bp = tools.create_asset(name, folder, unreal.WidgetBlueprint, unreal.WidgetBlueprintFactory())
        print("ASH-P6 angelegt:", bp.get_path_name())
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
# schon vorhandene Blueprints, die add_paket6.mjs ändert (Schlafrolle: E = schlafen)
for path in ("/Game/Ash/Items/BP_AshBedroll",):
    bp = unreal.load_asset(path)
    bp.modify()
    saved.append((path.split("/")[-1], eal.save_loaded_asset(bp, only_if_is_dirty=False)))
print("ASH-P6 gespeichert:", saved)

# Bauteile an die Spielfigur hängen (einmal; danach Figur kompilieren und speichern)
for bp_path, comp_path, comp_name in ATTACH:
    bp = unreal.load_asset(bp_path)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    names = []
    for h in handles:
        obj = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if obj:
            names.append(obj.get_name().replace("_GEN_VARIABLE", ""))
    if comp_name in names:
        continue
    params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=unreal.load_asset(comp_path).generated_class(), blueprint_context=bp)
    handle, fail = sds.add_new_subobject(params)
    if not sdl.is_handle_valid(handle):
        raise RuntimeError(f"ASH-P6: {comp_name} nicht angelegt: {fail}")
    sds.rename_subobject(handle, unreal.Text(comp_name))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(f"ASH-P6 {bp.get_name()}: Bauteil {comp_name} angehängt, gespeichert:", eal.save_loaded_asset(bp, only_if_is_dirty=False))

# Testkarte: Spielmodus BP_AshGameMode (sonst gäbe es dort keinen Wettermanager). Nur wenn sie gerade offen ist;
# das Tal stellt Tools/setup_valley.py um.
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world.get_path_name().split(".")[0] == "/Game/Ash/Dev/Maps/L_AshTests":   # genau vergleichen: der Name passt sonst auch auf L_AshTests_V2, dort käme ein zweiter Himmels-Treiber dazu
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
    # Testdach (Tag AshTestRoof): Platte 4 × 4 m in 3,2 m Höhe zum Prüfen von "überdacht" (Temperatur, Regen aufs Feuer)
    if "Ash_Test_P6_Dach" not in labels:
        roof = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(300.0, 900.0, 320.0))
        roof.set_actor_label("Ash_Test_P6_Dach")
        roof.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
        roof.set_actor_scale3d(unreal.Vector(4.0, 4.0, 0.2))
        roof.tags = [unreal.Name("AshTestRoof")]
        added.append("Ash_Test_P6_Dach")
    # Schlafplätze zum Testen (sonst müsste man sie erst herstellen und bauen). Beim Platzieren im Editor fehlt die
    # Zeile aus DT_BuildingObjects (das Bausystem übergibt sie nur im Spiel) -> von Hand setzen, sonst ohne Modell.
    table = unreal.load_asset(ESRPG + "DataTables/DT_BuildingObjects")
    for label, asset, row, x, y in (
            ("Ash_Test_P6_Schlafrolle", "/Game/Ash/Items/BP_AshBedroll", "Ash_Bedroll", 250.0, -350.0),
            ("Ash_Test_P6_Bett", "/Game/Ash/Items/BP_AshBed", "Building_Bed", 250.0, -650.0),
            # Lagerfeuer unter dem Testdach: Regen löscht es nicht
            ("Ash_Test_P6_Feuer_Dach", ESRPG + "InteractionObjects/BuildingObjects/Placeable/BP_Building_Campfire", "Building_Campfire", 300.0, 900.0),
            # Standfackel: wärmt schwächer als ein Lagerfeuer (E schaltet sie an und aus)
            ("Ash_Test_P6_Standfackel", ESRPG + "InteractionObjects/BuildingObjects/Decorations/Torches/BP_Building_StandingTorch", "Building_StandingTorch", 250.0, -950.0)):
        if label not in labels:
            a = eas.spawn_actor_from_class(unreal.load_asset(asset).generated_class(), unreal.Vector(x, y, 0.0))
            a.set_actor_label(label)
            a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=table, row_name=row))
            added.append(label)
    if added:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print("ASH-P6 L_AshTests: neu", added)
