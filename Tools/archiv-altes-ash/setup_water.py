"""Wasser-Assets anlegen (Plan docs/superpowers/plans/2026-10-04-wasser.md): legt fehlende Blueprints unter /Game/Ash/Systems/Water an
und hängt Bauteile an. Mehrfach ausführbar. Danach: MSYS_NO_PATHCONV=1 node Tools/add_water.mjs (Variablen, Funktionen),
dann dieses Skript noch einmal (Standardwerte greifen erst, wenn die Variablen existieren).
Vorher einmal Tools/setup_water_material.py (Unterwasser-Material).
Aufruf: ue_remote.py G:/Game/Tools/setup_water.py --project Ash   (Editor offen, kein Play)"""
import unreal

TAG = "ASH-WATER"
FOLDER = "/Game/Ash/Systems/Water"
# Elternklasse: leichtes ESRPG-Objekt (Actor) mit BPI_InteractionObject – ein Interface lässt sich per Skript nicht nachrüsten,
# und die ESRPG-Interaktion (E) ruft TryInteract_BPI am getroffenen Actor auf dem Server (BP_InteractionComponent).
SWITCHER = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Switchers/BP_InteractionSwitcher_Base"
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
# (Ordner, Name, Elternklasse)
ASSETS = [
    (FOLDER, "BP_AshWaterVolume", SWITCHER),             # Wasserfläche (Objekttyp Water) + Daten + Trinken; Schwimmen macht das Physics Volume
    (FOLDER, "AC_AshWater", "/Script/Engine.ActorComponent"),   # Spieler: Trinken/Füllen, Nässe, Schwimm-Ausdauer
    (FOLDER, "AC_AshFloat", "/Script/Engine.ActorComponent"),   # 30.10.: herausgefallene Gegenstände treiben auf dem Wasser
]
# Bauteile in Blueprints: (Blueprint, Klasse, Name)
COMPONENTS = [
    # Fläche auf Spiegelhöhe, 15 x 15 m bei Maßstab 1, 60 cm dick wie die Kollision der ESRPG-Wasserfläche (Treffer von oben bei +30 cm).
    # Kollision (Objekttyp Water, WaterTrace + Visibility = Block) setzt das Blueprint beim Spielstart (add_water.mjs).
    (f"{FOLDER}/BP_AshWaterVolume", unreal.BoxComponent, "WaterSurface"),
    (PLAYER, f"{FOLDER}/AC_AshWater", "AshWater"),
    # 30.10.: ESRPG BP_Item (Eintrag docs/esrpg-changes.md) – Gegenstände mit Physik treiben auf
    ("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item", f"{FOLDER}/AC_AshFloat", "AshFloat"),
    # Unterwasser (05.10.): Bild-Effekt und Ton hängen an der Figur; AC_AshWater schaltet sie beim steuernden Spieler,
    # sobald dessen Kamera unter einer Wasserfläche ist
    (PLAYER, unreal.PostProcessComponent, "AshUnderwaterPP"),
    (PLAYER, unreal.AudioComponent, "AshUnderwaterSound"),
]
# Bauteile, die es nicht mehr geben soll: (Blueprint, Name). WaterBox (04.10.): unnötig – „im Wasser“ erkennt AC_AshWater
# über einen Strahl auf die Wasserfläche (Kanal WaterTrace), die Fläche allein trägt Luft/Platscher (ESRPG CheckSwimming).
REMOVE_COMPONENTS = [(f"{FOLDER}/BP_AshWaterVolume", "WaterBox")]
DIVE_AIR_SECONDS = 45.0        # Luft beim Tauchen (Entscheidung 04.10.); ESRPG-Standard wären 40 s (2,5 je Sekunde von 100)
# Standardwerte je Blueprint (greifen erst nach add_water.mjs)
DEFAULTS = {
    "AC_AshWater": {"DrinkThirst": 25.0, "SaltThirst": -10.0, "DrinkSeconds": 2.0, "FillSeconds": 2.0, "DrinkReach": 250.0, "HoldToFill": 0.5,
                    "replicates": True,
                    # Nässe: Waten +10 je Sekunde bis 50, Schwimmen 100; trocken nach 6 min, am Feuer nach 1 min; Anzeige ab 10
                    "WadeWetnessPerSecond": 10.0, "WadeWetnessMax": 50.0, "WadeMinDepth": 10.0, "FeetOffset": 90.0,
                    "SurfaceTopOffset": 32.0,       # halbe Dicke der Box WaterSurface (Treffer von oben liegt so weit über dem Spiegel)
                    "DrySeconds": 360.0, "DrySecondsAtFire": 60.0, "DryFullHeat": 12.5, "WetHudFrom": 10.0,   # volle Feuerwärme = halbe Lagerfeuer-Stärke (ca. 3 m)
                    # Kälte: nass wärmt Kleidung bis zur Hälfte; Wasser Frühling/Sommer/Herbst/Winter °C; Angleichen 3-fach
                    "WetInsulationLoss": 0.5, "WaterTemps": [9.0, 16.0, 9.0, 3.0], "WaterExchangeFactor": 3.0,
                    # Schwimmen: 1,25 Ausdauer je Sekunde (05.10., vorher 2 = zu kurz), schnell 6 (davon 5 der ESRPG-Sprintverbrauch); leer (<= 0,5) -> Luft sinkt wie beim Tauchen
                    "SwimStaminaPerSecond": 1.25, "FastSwimStaminaPerSecond": 6.0, "ExhaustedBelow": 0.5, "ExhaustedOxygenLoss": 100.0 / DIVE_AIR_SECONDS,
                    # Sprung ins Wasser: beim Eintauchen höchstens so schnell sinken (cm/s)
                    "EntryMaxSinkSpeed": 150.0,
                    # Schwimm-Ton (29.10.): Platschen alle 0,9 s ab 0,8 m/s (Treiben in der Strömung 0,5 m/s bleibt still, schneller öfter), nur bis 1,2 m unter dem Spiegel (Körpermitte)
                    "StrokeSeconds": 0.9, "StrokeMinSpeed": 80.0, "FxSurfaceDepth": 120.0,
                    # 30.10. Auf den Wellen treiben: höchstens ±40 cm, bis 120 cm unter dem Spiegel (Körpermitte), weich nachgeführt
                    "WaveBobMax": 40.0, "WaveBobMaxDepth": 120.0, "WaveBobSpeed": 6.0,
                    # 30.10. Wasser-Effekte: großer Spritzer ab 3 m/s Fallen (wie ESRPG-Ton), kleiner bei Schwimmzügen, Blasen ab 10 cm Kopftiefe
                    "EntrySplashSpeed": 300.0, "EntryFxScale": 1.0, "StrokeFxScale": 1.0, "BubbleDepth": 10.0,
                    # 30.10. nasse Haut: bei 100 % nass Rauheit × 0,15, Glanz × 2,5
                    "WetSkinRoughness": 0.15, "WetSkinSpecular": 2.5,
                    # Unterwasser-Bild (Werte gehen in MPC_AshUnderwater): Wellen-Verzerrung, Weichzeichner, stärkstes Abdunkeln
                    "UnderwaterDistort": 0.004, "UnderwaterBlur": 1.0,
                    "UnderwaterMaxDark": 0.8,
                    "UnderwaterSurfaceMargin": 25.0,    # cm über dem glatten Spiegel, ab denen der Effekt schon gilt (Wellen der sichtbaren Fläche)
                    # Behälter (Crafting Task 10, 06.10.): Schlucke stehen in DT_Items (MaxCharges: Trinkschlauch 3, Tonkrug 5, Glasflasche 8);
                    # hier nur, welche Gegenstände Wasserbehälter sind, an welchen Stationen der Knopf „Behälter füllen“ wirkt und welche
                    # lecken: gemeinsamer Takt, alle LeakSeconds ein Schluck (40 min -> voll nach 80–120 min leer)
                    "ContainerIDs": ["Ash_Waterskin", "Ash_ClayJug", "Usable_WaterJar", "Usable_WateringCan"], "FillStations": ["Well", "WaterStorage"],
                    "LeakIDs": ["Ash_Waterskin"], "LeakSeconds": 2400.0, "LastLeakPeriod": -1},
    # Unterwasser-Aussehen: Farbe, Sichtweite (m), Abdunkeln je Meter Tauchtiefe – Vorgaben je Wassertyp in Tools/water_presets.py
    # 30.10. Treiben: schwebt bei halbem Eintauchen (Auftrieb 2), Mitte 5 cm unter dem Spiegel, Strömung wie Schwimmer (150 cm/s × FlowInput);
    # Bremsen 16 = etwa kritisch gedämpft bei 30 cm Eintauchbereich (sonst federt der Gegenstand aus dem Wasser)
    "AC_AshFloat": {"SurfaceTopOffset": 32.0, "FloatSurfaceOffset": 5.0, "FloatDepth": 30.0, "FloatBuoyancy": 2.0, "FloatDrag": 16.0,
                    "FloatAngularDrag": 2.0, "FloatFlowGain": 1.5, "FlowSpeed": 150.0},
    "BP_AshWaterVolume": {"WaterType": "Teich", "WaterQuality": "Sauber", "bDrinkable": True, "WaterTemperatureOverride": -999.0, "bPluginUnderwater": False, "FlowInput": 0.0,
                          "UnderwaterTint": unreal.LinearColor(0.30, 0.55, 0.45, 1.0), "UnderwaterVisibility": 12.0, "UnderwaterDarkPerMeter": 0.06},
}

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary

for folder, name, parent in ASSETS:
    if eal.does_asset_exist(f"{folder}/{name}"):
        bp = unreal.load_asset(f"{folder}/{name}")
        if not parent.startswith("/Script/"):                   # Elternklasse geändert (04.10.: BP_WaterPlane -> Switcher-Basis)
            want = unreal.load_asset(parent).generated_class()
            if unreal.BlueprintEditorLibrary.get_blueprint_parent_class(bp) != want:
                unreal.BlueprintEditorLibrary.reparent_blueprint(bp, want)
                unreal.BlueprintEditorLibrary.compile_blueprint(bp)
                print(f"{TAG} {name}: Elternklasse -> {want.get_name()}")
        continue
    factory = unreal.BlueprintFactory()
    cls = unreal.load_class(None, parent) if parent.startswith("/Script/") else unreal.load_asset(parent).generated_class()
    factory.set_editor_property("parent_class", cls)
    bp = tools.create_asset(name, folder, unreal.Blueprint, factory)
    print(f"{TAG} angelegt: {bp.get_path_name()} (Eltern {cls.get_name()})")

for bp_path, comp_cls, comp_name in COMPONENTS:
    bp = unreal.load_asset(bp_path)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    names = []
    for h in handles:
        obj = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if obj:
            names.append(obj.get_name().replace("_GEN_VARIABLE", ""))
    if comp_name in names:
        continue
    new_class = comp_cls if isinstance(comp_cls, type) else unreal.load_asset(comp_cls).generated_class()
    params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=new_class, blueprint_context=bp)
    handle, fail = sds.add_new_subobject(params)
    if not sdl.is_handle_valid(handle):
        raise RuntimeError(f"{TAG}: {comp_name} nicht angelegt: {fail}")
    sds.rename_subobject(handle, unreal.Text(comp_name))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {bp.get_name()}: Bauteil {comp_name} angehängt, gespeichert:", eal.save_loaded_asset(bp, only_if_is_dirty=True))

# Maße der Wasserfläche (Vorlage im Blueprint)
bp = unreal.load_asset(f"{FOLDER}/BP_AshWaterVolume")
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    obj = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
    if obj and obj.get_name().replace("_GEN_VARIABLE", "") == "WaterSurface":
        obj.set_editor_property("box_extent", unreal.Vector(750.0, 750.0, 32.0))   # 2 cm dicker als ESRPG-Flächen: wird von oben zuerst getroffen
        print(f"{TAG} WaterSurface: Ausdehnung {obj.get_editor_property('box_extent')}")

# Vorlagen der Unterwasser-Bauteile an der Spielfigur: Effekt gilt überall (unbound), ist aber aus; Ton startet nicht von selbst
bp = unreal.load_asset(PLAYER)
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    obj = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
    nm = obj.get_name().replace("_GEN_VARIABLE", "") if obj else ""
    if nm == "AshUnderwaterPP":
        obj.set_editor_property("unbound", True)
        obj.set_editor_property("enabled", False)
        obj.set_editor_property("priority", 50.0)
        stg = obj.get_editor_property("settings")
        stg.set_editor_property("weighted_blendables", unreal.WeightedBlendables(array=[unreal.WeightedBlendable(weight=1.0, object=unreal.load_asset(f"{FOLDER}/M_AshUnderwater"))]))
        obj.set_editor_property("settings", stg)
    elif nm == "AshUnderwaterSound":
        obj.set_editor_property("sound", unreal.load_asset("/Game/EasySurvivalRPG/Audio/Sounds/Ambience/Underwater/SC_Underwater_Loop"))
        obj.set_editor_property("auto_activate", False)
        obj.set_editor_property("component_tags", ["AshUnderwater"])   # AC_AshWater findet es darüber (die Figur hat mehrere Ton-Bauteile)
        obj.set_editor_property("is_ui_sound", True)             # ohne Raumklang: immer gleich laut beim Spieler

# Variablen, die je Instanz im Level einstellbar sein müssen (Details-Fenster, Werkzeuge)
INSTANCE_EDITABLE = {"BP_AshWaterVolume": ["WaterType", "WaterQuality", "bDrinkable", "WaterTemperatureOverride",
                                           "UnderwaterTint", "UnderwaterVisibility", "UnderwaterDarkPerMeter", "bPluginUnderwater", "FlowInput", "WaveSource"]}
for folder, name, parent in ASSETS:
    bp = unreal.load_asset(f"{folder}/{name}")
    for var in INSTANCE_EDITABLE.get(name, []):
        try:
            unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp, var, True)
        except Exception as e:
            print(f"{TAG} {name}.{var}: noch nicht einstellbar (erst add_water.mjs):", e)

for bp_path, comp_name in REMOVE_COMPONENTS:
    bp = unreal.load_asset(bp_path)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    for h in handles[1:]:
        obj = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if obj and obj.get_name().replace("_GEN_VARIABLE", "") == comp_name:
            sds.delete_subobject(handles[0], h, bp)
            unreal.BlueprintEditorLibrary.compile_blueprint(bp)
            print(f"{TAG} {bp.get_name()}: Bauteil {comp_name} entfernt")

saved = []
for folder, name, parent in ASSETS:
    bp = unreal.load_asset(f"{folder}/{name}")
    values = DEFAULTS.get(name, {})
    if values:
        cdo = unreal.get_default_object(bp.generated_class())
        try:
            for key, value in values.items():
                cdo.set_editor_property(key, value)
            unreal.BlueprintEditorLibrary.compile_blueprint(bp)
            cdo = unreal.get_default_object(bp.generated_class())
            print(f"{TAG} {name}:", {k: cdo.get_editor_property(k) for k in values})
        except Exception as e:
            print(f"{TAG} {name}: Standardwerte noch nicht gesetzt (erst add_water.mjs):", e)
    bp.modify()                                                         # eigene Assets immer speichern
    saved.append((name, eal.save_loaded_asset(bp, only_if_is_dirty=False)))
# Spielfigur: add_water.mjs schreibt dort die Überschreibung ItemUsed_Server (leerer Krug zurück)
bp = unreal.load_asset(PLAYER)
cdo = unreal.get_default_object(bp.generated_class())
if abs(cdo.get_editor_property("OxygenConsumption") - 100.0 / DIVE_AIR_SECONDS) > 1e-4:      # Luft reicht DIVE_AIR_SECONDS
    cdo.set_editor_property("OxygenConsumption", 100.0 / DIVE_AIR_SECONDS)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(f"{TAG} Spielfigur: Luftverbrauch {unreal.get_default_object(bp.generated_class()).get_editor_property('OxygenConsumption'):.3f} je Sekunde")
saved.append(("BP_AshPlayerCharacter (nur wenn geändert)", eal.save_loaded_asset(bp, only_if_is_dirty=True)))
# Temperatur-Bauteil (gehört P6/Wetter): add_water.mjs Abschnitt 6 schreibt dort StepTemperature/GetFatigueText neu – nur speichern,
# wenn der Lauf es wirklich geändert hat (Task 10 lässt Abschnitt 6 aus)
bp = unreal.load_asset("/Game/Ash/Systems/Survival/AC_AshTemperature")
saved.append(("AC_AshTemperature (nur wenn geändert)", eal.save_loaded_asset(bp, only_if_is_dirty=True)))

# Brunnen und Wasserspeicher (Crafting Task 10, Entscheidung S7even 06.10.): eigenes Fach-Fenster mit Knopf „Behälter füllen“ =
# Kopie des ESRPG-Fachs (Knopf und Klick-Logik baut add_water.mjs Abschnitt 7); einziger ESRPG-Eingriff dafür: das Fenster bei
# BP_Well und BP_Building_WaterStorage eintragen (Sicherung Ash/Saved/VendorBackup/2026-10-06-crafting/, docs/esrpg-changes.md)
HUD = "/Game/EasySurvivalRPG/Blueprints/UserInterface/HUD/"
STATIONS = [("/Game/Ash/UI/WBP_AshWellContainer", HUD + "UI_LootContainer",
             "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_Well"),
            ("/Game/Ash/UI/WBP_AshWaterStorageContainer", HUD + "UI_Container_WaterStorage",
             "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_WaterStorage")]
for ui, src, station in STATIONS:
    if not eal.does_asset_exist(ui):
        eal.duplicate_asset(src, ui)
        print(f"{TAG} angelegt: {ui} (Kopie von {src.split('/')[-1]})")
    widget = unreal.load_asset(ui)
    sbp = unreal.load_asset(station)
    cont = None
    for h in sds.k2_gather_subobject_data_for_blueprint(sbp):
        obj = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if obj and obj.get_name().startswith("ContainerComponent"):
            cont = obj
    if cont is None:
        raise RuntimeError(f"{TAG}: {station} hat kein ContainerComponent")
    if cont.get_editor_property("ContainerWidgetClass") != widget.generated_class():
        cont.modify()
        cont.set_editor_property("ContainerWidgetClass", widget.generated_class())
        unreal.BlueprintEditorLibrary.compile_blueprint(sbp)
        print(f"{TAG} {sbp.get_name()}: Fach-Fenster = {widget.get_name()}")
    print(f"{TAG} {sbp.get_name()}: Fach {cont.get_editor_property('ContainerWidgetClass').get_name()}, Plätze {cont.get_editor_property('Slots')}")
    for a in (widget, sbp):
        saved.append((a.get_name(), eal.save_loaded_asset(a, only_if_is_dirty=True)))   # ESRPG-Station nur, wenn geändert (Durchsicht 06.10.)
print(f"{TAG} gespeichert: {saved}")
