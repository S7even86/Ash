# Schlafrolle bekommt S7evens eigenes Modell (07.10.): FBX + 4 PNG wurden nach /Game/Ash/Items/Bedroll importiert
# (Ordner pro Gegenstand, Entscheidung S7even 07.10.). Dieses Skript ersetzt das vom FBX-Import angelegte Phong-Material
# (Rauheit als „Shininess“ falsch verdrahtet) durch MI_AshBedroll auf dem Interchange-PBR-Master (Metall/Rauheit),
# löscht die doppelt importierten Texturen, stellt Metall/Rauheit auf linear (Masken) und speichert den Ordner.
# Bautabelle danach: Tools/ash_tables/apply_building_meshes.py (Zeile Ash_Bedroll in Tools/building_meshes_plan.py).
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/setup_bedroll_mesh.py"
import unreal

D = "/Game/Ash/Items/Bedroll/"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-BEDROLLMESH Play läuft")

tex = {n: unreal.load_asset(D + "T_AshBedroll_" + n) for n in ["BaseColor", "Normal", "Metallic", "Roughness"]}
for n in ["Metallic", "Roughness"]:
    tex[n].set_editor_property("srgb", False)
    tex[n].set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)

if not eal.does_asset_exist(D + "MI_AshBedroll"):
    unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "MI_AshBedroll", D[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
mi = unreal.load_asset(D + "MI_AshBedroll")
mel.set_material_instance_parent(mi, unreal.load_asset("/InterchangeAssets/Materials/PBRSurfaceMaterial_MR"))
for p, n in [("BaseColorMap", "BaseColor"), ("NormalMap", "Normal"), ("MetallicMap", "Metallic"), ("RoughnessMap", "Roughness")]:
    mel.set_material_instance_texture_parameter_value(mi, p, tex[n])
    mel.set_material_instance_scalar_parameter_value(mi, p + "Weight", 1.0)
mel.update_material_instance(mi)

sm = unreal.load_asset(D + "SM_AshBedroll_001")
sm.modify()
sm.set_material(0, mi)

for a in ["Material_01"] + ["sleeping-bag-3d-model-wunsfsvxbun_Material_01_" + n for n in tex]:
    if eal.does_asset_exist(D + a):
        print("ASH-BEDROLLMESH löschen", a, eal.delete_asset(D + a))
eal.save_directory(D[:-1], only_if_is_dirty=False)
print("ASH-BEDROLLMESH fertig", sorted(p.split(".")[-1] for p in eal.list_assets(D[:-1], True, False)))
