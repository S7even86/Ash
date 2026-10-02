# Himmels-Treiber für DVS (02.10.2026): /Game/Ash/Systems/Weather/BP_AshSkyDriver_DVS = Kind von BP_AshSkyDriver_MGE.
# Ablauf: 1) dieses Skript (legt die Klasse an, falls sie fehlt) → 2) MSYS_NO_PATHCONV=1 node Tools/add_dvs_driver.mjs
# (Logik) → 3) dieses Skript erneut (Standardwerte, Bauteil "LocalExposure", Speichern). Editor offen, kein Play.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_dvs_driver.py --timeout 120
# Warum Kind der MGE-Klasse: Sie stellt weiter die (angehaltene) MGE-Tageszeit im Tal auf unsere Uhr – davon hängen die
# Tag-/Nacht-Geräusche des Tals ab (BP_Audio_TimeOfDayController, BP_AmbientSoundSpawner_Base). Das Licht der MGE-Tageszeit
# ist im Tal ausgeblendet (Tools/setup_valley_dvs.py).
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-DVSDRV: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
PATH = "/Game/Ash/Systems/Weather/BP_AshSkyDriver_DVS"
PARENT = "/Game/Ash/Systems/Weather/BP_AshSkyDriver_MGE"
if not eal.does_asset_exist(PATH):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(PARENT).generated_class())
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshSkyDriver_DVS", "/Game/Ash/Systems/Weather", unreal.Blueprint, f)
    print("ASH-DVSDRV angelegt – jetzt Tools/add_dvs_driver.mjs, dann dieses Skript erneut")
bp = unreal.load_asset(PATH)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
cdo = unreal.get_default_object(bp.generated_class())

DEFAULTS = {
    "SunMultiplier": 1200.0,          # DVS-Sonne × (Tal-Lichter sind für ~12 000 lx gebaut), siehe Tools/setup_dvs.py
    "MoonMultiplier": 15.0,           # 60 sah nachts wie Tag aus (S7even 02.10., Bild nacht_varianten)
    "SkyLightMultiplier": 1.0,
    "OvercastDVSSunLoss": 0.85,       # volle Bewölkung: Sonne/Mond × 0,15 (Regen 0,8: × 0,32)
    "OvercastDVSSkyLoss": 0.5,        # … Himmelslicht × 0,5
    "RayleighBase": 0.0331,           # Rayleigh-Streuung der Atmosphäre ohne Wolken (Engine-Standard)
    "OvercastRayleighLoss": 0.5,      # Blau weg bei Bewölkung (0,75 wie beim MGE-Himmel färbt mit DVS alles orange, Bild dvs_regen3)
    "SkyLuminance": 0.4,              # Himmel (DVS-Atmosphäre) × 0,4: blauer Himmel, Wolken sichtbar (Bilder dvs_himmel)
    "DVSFogScale": 1.0,               # Grund-Dunst wie DVS (Luftfeuchte × 0,0006); kleiner = klarere Fernsicht
    "CloudMPC": unreal.load_asset("/Game/Vendor/DynamicVolumetricSky/Materials/Sky/MPC_Cloud"),
    "CloudParam": "Coverage",
    "CloudOvercastValue": 0.6,        # DVS-Wolkendecke bei voller Bewölkung (DVS: Coverage = Wurzel(x)·0,625, also höchstens 0,625; ~0,4 = teils bewölkt)
}
missing = []
for k, v in DEFAULTS.items():
    try:
        cdo.set_editor_property(k, v)
    except Exception as e:
        missing.append(k)
if missing:
    print("ASH-DVSDRV Variablen fehlen noch (erst add_dvs_driver.mjs):", missing)
else:
    # Eigene Nachbearbeitungs-Bauteile (nur in dieser Klasse, gefunden über ihren Tag):
    #   LocalExposure: drückt den hellen Himmel unter Bäumen zusammen (Bilder dvs_tal_skaliert4, dvs_himmel), immer an.
    #   OvercastExposure: Belichtung −2,5 bei voller Bewölkung, Gewicht = Bewölkung (ApplyCloudsDVS) – sonst gleicht die
    #     automatische Belichtung das dunklere Licht bei Regen wieder aus und es sieht sonnig aus (Bild dvs_tal_final2).
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary

    def own_pp(name, tag):
        handles = sds.k2_gather_subobject_data_for_blueprint(bp)
        for h in handles:
            d = sds.k2_find_subobject_data_from_handle(h)
            o = sdl.get_associated_object(d)
            if isinstance(o, unreal.PostProcessComponent) and not sdl.is_inherited_component(d) and o.get_name().startswith(name):
                return o
        params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=unreal.PostProcessComponent, blueprint_context=bp)
        handle, fail = sds.add_new_subobject(params)
        if not sdl.is_handle_valid(handle):
            raise RuntimeError(f"ASH-DVSDRV: {name} nicht angelegt: {fail}")
        sds.rename_subobject(handle, unreal.Text(name))
        print("ASH-DVSDRV Bauteil", name, "angelegt")
        return sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(handle))

    for name, tag, prio, weight in (("LocalExposure", "AshLocalExposure", 20.0, 1.0), ("OvercastExposure", "AshOvercastExposure", 30.0, 0.0)):
        pp = own_pp(name, tag)
        if not pp.get_path_name().startswith(PATH):
            raise RuntimeError(f"ASH-DVSDRV: falsches Bauteil {pp.get_path_name()}")
        s = pp.get_editor_property("settings")
        if name == "LocalExposure":
            s.override_local_exposure_highlight_contrast_scale = True
            s.local_exposure_highlight_contrast_scale = 0.3
            s.override_local_exposure_shadow_contrast_scale = True
            s.local_exposure_shadow_contrast_scale = 0.9
        else:
            s.override_auto_exposure_bias = True
            s.auto_exposure_bias = -2.5
        pp.set_editor_property("settings", s)
        pp.set_editor_property("unbound", True)
        pp.set_editor_property("priority", prio)
        pp.set_editor_property("blend_weight", weight)
        pp.set_editor_property("component_tags", [tag])
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    print("ASH-DVSDRV Werte", {k: cdo.get_editor_property(k) for k in DEFAULTS})
    bp.modify()
    print("ASH-DVSDRV gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False))
    # Wettermanager spät im Bild (TG_PostUpdateWork, nach den Timern): DVS schreibt Nebel, Nässe (MPC_SnowandRain) und
    # Wolken mit ~30 Hz über einen Timer; unsere Werte müssen danach kommen, sonst flackert es.
    mgr = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager")
    mcdo = unreal.get_default_object(mgr.generated_class())
    tick = mcdo.get_editor_property("primary_actor_tick")
    tick.set_editor_property("tick_group", unreal.TickingGroup.TG_POST_UPDATE_WORK)
    mcdo.set_editor_property("primary_actor_tick", tick)
    unreal.BlueprintEditorLibrary.compile_blueprint(mgr)
    print("ASH-DVSDRV Wettermanager Tick", unreal.get_default_object(mgr.generated_class()).get_editor_property("primary_actor_tick").get_editor_property("tick_group"))
    mgr.modify()
    print("ASH-DVSDRV Wettermanager gespeichert", eal.save_loaded_asset(mgr, only_if_is_dirty=False))
