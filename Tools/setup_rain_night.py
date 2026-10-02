# Regen nachts sichtbar (03.10.2026, Befund S7even „Regennacht: Regen kaum zu sehen“): Der Regen-Strich M_AshRain ist
# beleuchtet durchscheinend – nachts trifft ihn nur das schwache Mondlicht, er verschwindet. Neu:
#   MPC_AshWeather (Parameter-Sammlung, eigene, /Game/Ash/Systems/Weather/FX) mit RainNightGlow (Standard 0)
#   M_AshRain: Leuchten = RainColor × RainNightGlow (leichter Eigenschimmer)
# BP_AshSkyDriver.ApplyGroundFog stellt RainNightGlow nach der Uhrzeit (Tools/add_fog.mjs, Stellwert RainNightGlow in
# Tools/setup_fog.py). Mehrfach ausführbar. Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_rain_night.py (kein Play)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-RAINNIGHT: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
FX = "/Game/Ash/Systems/Weather/FX/"
MPC = FX + "MPC_AshWeather"
if not eal.does_asset_exist(MPC):
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("MPC_AshWeather", FX.rstrip("/"), unreal.MaterialParameterCollection,
                                                            unreal.MaterialParameterCollectionFactoryNew())
    print("ASH-RAINNIGHT angelegt", MPC)
mpc = unreal.load_asset(MPC)
params = list(mpc.get_editor_property("scalar_parameters"))
if not any(str(p.get_editor_property("parameter_name")) == "RainNightGlow" for p in params):
    p = unreal.CollectionScalarParameter()
    p.set_editor_property("parameter_name", "RainNightGlow")
    p.set_editor_property("default_value", 0.0)
    params.append(p)
    mpc.set_editor_property("scalar_parameters", params)
    print("ASH-RAINNIGHT Parameter RainNightGlow angelegt")
eal.save_loaded_asset(mpc, only_if_is_dirty=False)

mat = unreal.load_asset(FX + "M_AshRain")
if not mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_EMISSIVE_COLOR):
    col = mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_BASE_COLOR)   # Vektor-Parameter RainColor
    glow = mel.create_material_expression(mat, unreal.MaterialExpressionCollectionParameter, -350, -400)
    glow.set_editor_property("collection", mpc)
    glow.set_editor_property("parameter_name", "RainNightGlow")
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -150, -350)
    mel.connect_material_expressions(col, "", mul, "A")
    mel.connect_material_expressions(glow, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    print("ASH-RAINNIGHT M_AshRain: Leuchten = RainColor × RainNightGlow")
print("ASH-RAINNIGHT gespeichert", eal.save_loaded_asset(mat, only_if_is_dirty=False))
