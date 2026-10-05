"""Unterwasser-Bild (05.10.): legt das Post-Process-Material /Game/Ash/Systems/Water/M_AshUnderwater an bzw. baut es neu.
Wirkung: Bild leicht wellig verzerrt und weich, Farben vom Wasser geschluckt (Tint), Entferntes verschwindet im trüben Wasser
(Visibility = Sichtweite in cm), dunkler mit der Tauchtiefe (Dark 0..1). Die Werte stehen in der Parameter-Sammlung
MPC_AshUnderwater; AC_AshWater am Spieler schreibt dort die Werte der Wasserfläche hinein, unter der die Kamera gerade ist
(BP_AshWaterVolume: UnderwaterTint, UnderwaterVisibility, UnderwaterDarkPerMeter). Mehrfach ausführbar.
Aufruf: ue_remote.py G:/Game/Tools/setup_water_material.py --project Ash   (Editor offen, kein Play)"""
import unreal

TAG = "ASH-WATERMAT"
FOLDER, NAME = "/Game/Ash/Systems/Water", "M_AshUnderwater"
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")

# Parameter-Sammlung: AC_AshWater setzt die Werte zur Laufzeit (je Spielfenster eine eigene Kopie)
SCALARS = {"Visibility": 1200.0, "Dark": 0.1, "Distort": 0.004, "Blur": 1.0}
cpath = f"{FOLDER}/MPC_AshUnderwater"
mpc = unreal.load_asset(cpath) if eal.does_asset_exist(cpath) else None
if mpc is None:
    mpc = unreal.AssetToolsHelpers.get_asset_tools().create_asset("MPC_AshUnderwater", FOLDER, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    print(f"{TAG} angelegt: {cpath}")
if {str(x.get_editor_property("parameter_name")) for x in mpc.get_editor_property("scalar_parameters")} != set(SCALARS):
    sc = []
    for k, v in SCALARS.items():
        x = unreal.CollectionScalarParameter()
        x.set_editor_property("parameter_name", k)
        x.set_editor_property("default_value", v)
        sc.append(x)
    mpc.set_editor_property("scalar_parameters", sc)
    vp = unreal.CollectionVectorParameter()
    vp.set_editor_property("parameter_name", "Tint")
    vp.set_editor_property("default_value", unreal.LinearColor(0.30, 0.55, 0.45, 1.0))
    mpc.set_editor_property("vector_parameters", [vp])
print(f"{TAG} Sammlung gespeichert:", eal.save_loaded_asset(mpc, only_if_is_dirty=False))

path = f"{FOLDER}/{NAME}"
mat = unreal.load_asset(path) if eal.does_asset_exist(path) else None
if mat is None:
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(NAME, FOLDER, unreal.Material, unreal.MaterialFactoryNew())
    print(f"{TAG} angelegt: {path}")
mel.delete_all_material_expressions(mat)
mat.set_editor_property("material_domain", unreal.MaterialDomain.MD_POST_PROCESS)
mat.set_editor_property("blendable_location", unreal.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)

CODE = """
// Wellen: Bild leicht verschieben; Weichzeichnen: 5 Proben; Trübung nach Entfernung; Abdunkeln nach Tauchtiefe
float2 uv = UV + float2(sin(T * 1.7 + UV.y * 38.0), cos(T * 1.3 + UV.x * 31.0)) * Distort;
uv = clamp(uv, 0.004, 0.996);            // nicht über den Bildrand hinaus lesen (helle Flecken)
float2 px = Blur * float2(0.0010, 0.0018);
float3 c = SceneTextureLookup(ViewportUVToSceneTextureUV(uv, 14), 14, true).rgb * 0.4;
c += SceneTextureLookup(ViewportUVToSceneTextureUV(uv + float2(px.x, 0), 14), 14, true).rgb * 0.15;
c += SceneTextureLookup(ViewportUVToSceneTextureUV(uv - float2(px.x, 0), 14), 14, true).rgb * 0.15;
c += SceneTextureLookup(ViewportUVToSceneTextureUV(uv + float2(0, px.y), 14), 14, true).rgb * 0.15;
c += SceneTextureLookup(ViewportUVToSceneTextureUV(uv - float2(0, px.y), 14), 14, true).rgb * 0.15;
float d = SceneTextureLookup(ViewportUVToSceneTextureUV(uv, 1), 1, false).r;
float f = saturate(1.0 - exp(-3.0 * d / max(Visibility, 1.0)));
float3 absorb = lerp(float3(1.0, 1.0, 1.0), Tint, 0.65);
float3 o = lerp(c * absorb, Tint * 0.55, f);
return o * (1.0 - saturate(Dark));
"""


def node(cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)


def coll(name, y):
    e = node(unreal.MaterialExpressionCollectionParameter, -900, y)
    e.set_editor_property("collection", mpc)
    e.set_editor_property("parameter_name", name)
    return e


screen = node(unreal.MaterialExpressionScreenPosition, -900, -300)
time = node(unreal.MaterialExpressionTime, -900, -200)
tint = coll("Tint", -100)
vis = coll("Visibility", 100)
dark = coll("Dark", 200)
dist = coll("Distort", 300)
blur = coll("Blur", 400)
# Szenen-Texturen müssen als Knoten vorhanden sein, damit der Code sie lesen darf (Farbe = 14, Tiefe = 1)
color = node(unreal.MaterialExpressionSceneTexture, -900, 500)
color.set_editor_property("scene_texture_id", unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)
depth = node(unreal.MaterialExpressionSceneTexture, -900, 700)
depth.set_editor_property("scene_texture_id", unreal.SceneTextureId.PPI_SCENE_DEPTH)

custom = node(unreal.MaterialExpressionCustom, -300, 0)
custom.set_editor_property("description", "AshUnderwater")
custom.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
custom.set_editor_property("code", CODE.strip())
INPUTS = [("UV", screen, "ViewportUV"), ("T", time, ""), ("Tint", tint, ""), ("Visibility", vis, ""), ("Dark", dark, ""),
          ("Distort", dist, ""), ("Blur", blur, ""), ("S0", color, "Color"), ("S1", depth, "Color")]
ins = []
for n, _, _ in INPUTS:
    ci = unreal.CustomInput()
    ci.set_editor_property("input_name", n)
    ins.append(ci)
custom.set_editor_property("inputs", ins)
for name, src, out in INPUTS:
    if not mel.connect_material_expressions(src, out, custom, name):
        raise RuntimeError(f"{TAG}: Eingang {name} nicht verbunden")
if not mel.connect_material_property(custom, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR):
    raise RuntimeError(f"{TAG}: Ausgang nicht verbunden")
mel.recompile_material(mat)
print(f"{TAG} {NAME}: {mel.get_num_material_expressions(mat)} Knoten")
print(f"{TAG} gespeichert:", eal.save_loaded_asset(mat, only_if_is_dirty=False))
