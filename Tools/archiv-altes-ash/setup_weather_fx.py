# Wetter-Effekte (01.10.2026): eigene Niederschlags-Systeme unter /Game/Ash/Systems/Weather/FX als Kopien der
# Dynamic-Volumetric-Sky-Systeme (Hersteller-Originale bleiben unverändert). Die Kopien werden danach per MCP angepasst
# (Tools/add_weather_fx.mjs: größere Regenstriche). Mehrfach ausführbar: vorhandene Kopien bleiben.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_weather_fx.py --timeout 30   (Editor offen, kein Play)
import unreal

DVS = "/Game/Vendor/DynamicVolumetricSky/Particles/"
FX = "/Game/Ash/Systems/Weather/FX/"
eal = unreal.EditorAssetLibrary
for src, dst in (("RainNiagaraSystem", "NS_AshRain"), ("SnowNiagaraSystem", "NS_AshSnow")):
    if eal.does_asset_exist(FX + dst):
        print(f"ASH-FX {dst}: vorhanden")
        continue
    if not eal.duplicate_asset(DVS + src, FX + dst):
        raise RuntimeError(f"ASH-FX: Kopie {src} -> {dst} fehlgeschlagen")
    eal.save_asset(FX + dst, only_if_is_dirty=False)
    print(f"ASH-FX {dst}: angelegt aus {src}")
print("ASH-FX fertig")

# Eigenes Regen-Material (das DVS-Material ist reine Brechung: Deckkraft über den Blickwinkel, auf Kamera-zugewandten
# Partikeln fast 0 → auf Bildern unsichtbar). M_AshRain: beleuchtet durchscheinend (nachts von selbst dunkel), weicher
# Strich aus einem Verlauf über die Partikel-Fläche, nahe der Kamera ausgeblendet. Stellwerte: RainOpacity, RainColor.
mel = unreal.MaterialEditingLibrary
MAT = FX + "M_AshRain"
existing = unreal.load_asset(MAT) if eal.does_asset_exist(MAT) else None
if existing and not mel.get_material_property_input_node(existing, unreal.MaterialProperty.MP_OPACITY):
    eal.delete_asset(MAT)  # halb angelegt (Abbruch beim Anlegen) → neu
    existing = None
if not existing:
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    m = tools.create_asset("M_AshRain", FX.rstrip("/"), unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
    m.set_editor_property("used_with_niagara_sprites", True)
    uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    grad = mel.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, -650, 0)
    grad.set_editor_property("material_function", unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Gradient/RadialGradientExponential"))
    mel.connect_material_expressions(uv, "", grad, "UVs")
    pc = mel.create_material_expression(m, unreal.MaterialExpressionParticleColor, -650, 200)
    # nahe der Kamera ausblenden: saturate((Pixeltiefe - 40) / 150)
    depth = mel.create_material_expression(m, unreal.MaterialExpressionPixelDepth, -900, 350)
    near = mel.create_material_expression(m, unreal.MaterialExpressionSubtract, -800, 350)
    near.set_editor_property("const_b", 40.0)
    mel.connect_material_expressions(depth, "", near, "A")
    span = mel.create_material_expression(m, unreal.MaterialExpressionDivide, -720, 350)
    span.set_editor_property("const_b", 150.0)
    mel.connect_material_expressions(near, "", span, "A")
    fade = mel.create_material_expression(m, unreal.MaterialExpressionSaturate, -650, 350)
    mel.connect_material_expressions(span, "", fade, "")
    op = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -650, 500)
    op.set_editor_property("parameter_name", "RainOpacity")
    op.set_editor_property("default_value", 0.35)
    m1 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 100)
    mel.connect_material_expressions(grad, "", m1, "A")
    mel.connect_material_expressions(pc, "A", m1, "B")
    m2 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 250)
    mel.connect_material_expressions(m1, "", m2, "A")
    mel.connect_material_expressions(fade, "", m2, "B")
    m3 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -50, 350)
    mel.connect_material_expressions(m2, "", m3, "A")
    mel.connect_material_expressions(op, "", m3, "B")
    mel.connect_material_property(m3, "", unreal.MaterialProperty.MP_OPACITY)
    col = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -350, -250)
    col.set_editor_property("parameter_name", "RainColor")
    col.set_editor_property("default_value", unreal.LinearColor(0.72, 0.76, 0.82, 1.0))
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.recompile_material(m)
    eal.save_asset(MAT, only_if_is_dirty=False)
    print("ASH-FX M_AshRain: angelegt")
else:
    print("ASH-FX M_AshRain: vorhanden")

# ---- Nach Tools/add_weather_fx.mjs: Standardwerte, Bildschirmtropfen-Bauteil, Speichern ----
DRIVER = "/Game/Ash/Systems/Weather/BP_AshSkyDriver"
DRIVER_MGE = "/Game/Ash/Systems/Weather/BP_AshSkyDriver_MGE"
MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager"
DEFAULTS = {
    DRIVER: {
        "RainSpawnMax": 60000.0,     # Tropfen je Sekunde bei vollem Regen (Fläche 110 × 110 m um die Kamera; 06.10. ws3/nr1: vorher 18000 auf 85 × 85 m; Rate = Stärke^1,5 × Max)
        "SnowSpawnMax": 12000.0,     # Flocken je Sekunde bei vollem Schneefall
        "RainFallSpeed": 1500.0,     # cm/s
        "WetUpSeconds": 45.0,        # so lange, bis der Boden bei Regen ganz nass ist
        "DrySeconds": 240.0,         # so lange trocknet er danach
        "SnowUpSeconds": 150.0,      # so lange, bis bei Schneefall alles weiß ist
        "SnowMeltSeconds": 300.0,    # so lange schmilzt liegender Schnee über MeltAboveCelsius
        "MeltAboveCelsius": 4.0,     # darüber schmilzt liegender Schnee (Winter-Tag 2 °C: Schnee bleibt liegen)
        "RoofTraceHeight": 2000.0,   # Dach bis 20 m über der Kamera schaltet Partikel und Tropfen ab
        "ScreenRainWeight": 1.0,     # Stärke der Bildschirmtropfen bei vollem Regen
        "OvercastRayleighLoss": 0.75,  # volle Bewölkung nimmt dem Himmel so viel Blau (0–1)
        "OvercastMieGain": 6.0,        # … und gibt so viel Dunst dazu (Mie × (1 + Bewölkung × Wert))
    },
    MANAGER: {
        "WeatherPrecip": [0.0, 0.0, 1.0, 0.0],  # Niederschlag je Wetter (klar, Nebel, Regen, bewölkt)
        "SnowBelowCelsius": 3.0,           # Luft der Jahreszeit ≤ 3 °C: Schnee statt Regen (Winter: Tag 2 / Nacht −6)
        "SnowName": "Schnee",
    },
}
cloud_mpc = unreal.load_asset("/Game/Vendor/MedievalGameEnvironment/Materials/Masters/ParameterCollection/GPC_VolClouds")
# Bildschirmtropfen je Regenstufe (Handtest 04.10. ws2: bei Nieselregen gleich viele Tropfen – das Bauteil-Gewicht ändert die
# Menge nicht). Kopien von DVS MI_RainEffect mit eigenem RainPower (klein = viele Tropfen; Fotovergleich 04.10.: 0,5 viele,
# 1 etliche, 2 kaum, 8 keine). Je Stufe ein Nachbearbeitungs-Bauteil am Himmels-Treiber (unten); ApplyPrecipitation
# blendet nur das zur Stufe passende ein (Grenzen wie die Anzeige).
FXDIR = "/Game/Ash/Systems/Weather/FX"
screen_mis = {}
for name, power in (("MI_AshScreenRain_Light", 3.0), ("MI_AshScreenRain_Medium", 1.6), ("MI_AshScreenRain_Heavy", 0.8)):
    mi = unreal.load_asset(f"{FXDIR}/{name}")
    if not mi:
        mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, FXDIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi, unreal.load_asset("/Game/Vendor/DynamicVolumetricSky/Materials/PP/MI_RainEffect"))
    unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(mi, "RainPower", power)
    mi.modify()
    eal.save_loaded_asset(mi, only_if_is_dirty=False)
    screen_mis[name] = mi
DEFAULTS[DRIVER].update({"ScreenDrizzleBelow": 0.4, "ScreenHeavyAbove": 0.75})   # Grenzen wie die Anzeige (Niesel-/Starkregen)
if cloud_mpc:
    DEFAULTS[DRIVER_MGE] = {"CloudMPC": cloud_mpc, "CloudParam": "Density", "CloudClearValue": 2.2, "CloudOvercastValue": 6.0}
for path, values in DEFAULTS.items():
    bp = unreal.load_asset(path)
    cdo = unreal.get_default_object(bp.generated_class())
    try:
        for key, value in values.items():
            cdo.set_editor_property(key, value)
    except Exception as e:
        print(f"ASH-FX {path.split('/')[-1]}: Standardwerte fehlen noch (erst add_weather_fx.mjs): {e}")
        continue
    print(f"ASH-FX {path.split('/')[-1]}:", {k: cdo.get_editor_property(k) for k in values})

# Bildschirmtropfen: PostProcess-Bauteil ScreenRain am Himmels-Treiber (überall, Gewicht 0; ApplyPrecipitation stellt es)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
bp = unreal.load_asset(DRIVER)
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
objs = [sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h)) for h in handles]
pp = next((o for o in objs if isinstance(o, unreal.PostProcessComponent)), None)
if pp is None:
    params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=unreal.PostProcessComponent, blueprint_context=bp)
    handle, fail = sds.add_new_subobject(params)
    if not sdl.is_handle_valid(handle):
        raise RuntimeError(f"ASH-FX: ScreenRain nicht angelegt: {fail}")
    sds.rename_subobject(handle, unreal.Text("ScreenRain"))
    pp = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(handle))
    print("ASH-FX BP_AshSkyDriver: Bauteil ScreenRain angelegt")
def setup_pp(comp, tag, mi):
    s = comp.get_editor_property("settings")
    s.weighted_blendables = unreal.WeightedBlendables(array=[unreal.WeightedBlendable(weight=1.0, object=mi)] if mi else [])
    comp.set_editor_property("settings", s)
    comp.set_editor_property("unbound", True)
    comp.set_editor_property("blend_weight", 0.0)
    comp.set_editor_property("component_tags", [tag])   # ApplyPrecipitation findet es über diesen Tag
    comp.set_editor_property("priority", 50.0)


# ScreenRain selbst bleibt leer (Gewicht wird weiter gesetzt); die Tropfen kommen je Regenstufe aus eigenen Bauteilen
# (Handtest 04.10. ws2 – ein Bauteil mit mehreren Materialien lässt sich per Blueprint-DSL nicht umschalten)
setup_pp(pp, "AshScreenRain", None)
for comp_name, tag, mi_name in (("ScreenRainLight", "AshScreenRainLight", "MI_AshScreenRain_Light"),
                                ("ScreenRainMedium", "AshScreenRainMedium", "MI_AshScreenRain_Medium"),
                                ("ScreenRainHeavy", "AshScreenRainHeavy", "MI_AshScreenRain_Heavy")):
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    objs = [sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h)) for h in handles]
    c = next((o for o in objs if isinstance(o, unreal.PostProcessComponent) and o.get_name().startswith(comp_name)), None)
    if c is None:
        handle, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=unreal.PostProcessComponent, blueprint_context=bp))
        if not sdl.is_handle_valid(handle):
            raise RuntimeError(f"ASH-FX: {comp_name} nicht angelegt: {fail}")
        sds.rename_subobject(handle, unreal.Text(comp_name))
        c = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(handle))
        print(f"ASH-FX BP_AshSkyDriver: Bauteil {comp_name} angelegt")
    setup_pp(c, tag, screen_mis[mi_name])

saved = []
for path in (DRIVER, DRIVER_MGE, MANAGER):
    b = unreal.load_asset(path)
    unreal.BlueprintEditorLibrary.compile_blueprint(b)
    b.modify()
    saved.append((path.split("/")[-1], eal.save_loaded_asset(b, only_if_is_dirty=False)))
print("ASH-FX gespeichert:", saved)
