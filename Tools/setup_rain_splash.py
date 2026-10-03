# Regen-Spritzer am Boden (03.10.2026, gemeinsam mit S7even). Material M_AshRainSplash für die Spritzer-Darstellung in
# NS_AshRain (Tools/add_rain_splash.mjs): beleuchtet durchscheinend wie M_AshRain, Form = Spritzer-Krone T_Rain_Splash
# des DVS-Pakets (Alphakanal, quadriert gegen den leichten Grauschleier im Hintergrund), Farbe RainColor, nachts
# Eigenschimmer RainColor × MPC_AshWeather.RainNightGlow (wie der Regen, Tools/setup_rain_night.py), Deckkraft ×
# Partikel-Alpha (Ausblenden über die Spritzer-Zeit) × SplashOpacity, nahe der Kamera ausgeblendet.
# Mehrfach ausführbar (vorhandenes Material bleibt). Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_rain_splash.py (kein Play)
import unreal

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-SPLASH: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
FX = "/Game/Ash/Systems/Weather/FX/"
MAT = FX + "M_AshRainSplash"
if eal.does_asset_exist(MAT):
    print("ASH-SPLASH M_AshRainSplash: vorhanden")
else:
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_AshRainSplash", FX.rstrip("/"), unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
    m.set_editor_property("used_with_niagara_sprites", True)
    tex = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -900, 0)
    tex.set_editor_property("texture", unreal.load_asset("/Game/Vendor/DynamicVolumetricSky/Textures/Weather/T_Rain_Splash"))
    sq = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -650, 0)
    mel.connect_material_expressions(tex, "A", sq, "A")
    mel.connect_material_expressions(tex, "A", sq, "B")
    pc = mel.create_material_expression(m, unreal.MaterialExpressionParticleColor, -650, 200)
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
    op.set_editor_property("parameter_name", "SplashOpacity")
    op.set_editor_property("default_value", 0.9)
    m1 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 100)
    mel.connect_material_expressions(sq, "", m1, "A")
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
    glow = mel.create_material_expression(m, unreal.MaterialExpressionCollectionParameter, -350, -400)
    glow.set_editor_property("collection", unreal.load_asset(FX + "MPC_AshWeather"))
    glow.set_editor_property("parameter_name", "RainNightGlow")
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -150, -350)
    mel.connect_material_expressions(col, "", mul, "A")
    mel.connect_material_expressions(glow, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    print("ASH-SPLASH M_AshRainSplash: angelegt")
print("ASH-SPLASH gespeichert", eal.save_asset(MAT, only_if_is_dirty=False))
