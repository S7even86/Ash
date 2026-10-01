# Testkarte L_AshTests: eigenes Boden-Material mit Nässe/Schnee (01.10.2026), damit Regen und Schnee auch dort am
# Boden zu sehen sind. Der Boden nutzte das Engine-Material M_ProcGrid (Engine-Inhalt wird nicht verändert).
# M_AshTestGround (/Game/Ash/Dev/Materials): graues Gitter (Engine-Textur, an der Welt ausgerichtet, 4 m) → Attribute →
# MF_SnowandRain (DVS) → Material. Weist es dem Actor Ash_Test_Boden zu und speichert die Karte.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_test_ground.py --timeout 60   (Editor offen, kein Play; lädt L_AshTests)
import unreal

MAT_DIR, MAT_NAME = "/Game/Ash/Dev/Materials", "M_AshTestGround"
MF = "/Game/Vendor/DynamicVolumetricSky/Materials/MaterialFunctions/MF_SnowandRain"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-TESTGROUND: Play läuft")
path = f"{MAT_DIR}/{MAT_NAME}"
if not eal.does_asset_exist(path):
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(MAT_NAME, MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("use_material_attributes", True)
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1200, 0)
    xy = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -1050, 0)
    xy.set_editor_property("r", True)
    xy.set_editor_property("g", True)
    xy.set_editor_property("b", False)
    xy.set_editor_property("a", False)
    mel.connect_material_expressions(wp, "", xy, "")
    scale = mel.create_material_expression(m, unreal.MaterialExpressionDivide, -900, 0)
    scale.set_editor_property("const_b", 400.0)
    mel.connect_material_expressions(xy, "", scale, "A")
    tex = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -750, 0)
    tex.set_editor_property("texture", unreal.load_asset("/Engine/EngineMaterials/T_Default_Material_Grid_M"))
    mel.connect_material_expressions(scale, "", tex, "UVs")
    tint = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -500, 0)
    tint.set_editor_property("const_b", 0.55)
    mel.connect_material_expressions(tex, "RGB", tint, "A")
    rough = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 200)
    rough.set_editor_property("r", 0.85)
    make = mel.create_material_expression(m, unreal.MaterialExpressionMakeMaterialAttributes, -300, 0)
    mel.connect_material_expressions(tint, "", make, "BaseColor")
    mel.connect_material_expressions(rough, "", make, "Roughness")
    call = mel.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, -50, 0)
    call.set_editor_property("material_function", unreal.load_asset(MF))
    mel.connect_material_expressions(make, "", call, "MaterialAttribute")
    mel.connect_material_property(call, "Result", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    mel.recompile_material(m)
    eal.save_asset(path, only_if_is_dirty=False)
    print("ASH-TESTGROUND M_AshTestGround angelegt")
mat = unreal.load_asset(path)
if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith(MAP):
    les.load_level(MAP)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
floor = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor) if a.get_actor_label() == "Ash_Test_Boden"]
if not floor:
    raise RuntimeError("ASH-TESTGROUND: Ash_Test_Boden fehlt")
comp = floor[0].static_mesh_component
if comp.get_material(0) != mat:
    comp.set_material(0, mat)
    les.save_current_level()
    print("ASH-TESTGROUND Ash_Test_Boden -> M_AshTestGround, Karte gespeichert")
print("ASH-TESTGROUND fertig")
