"""Grüne MGE-Fichten 01–03 (04.10.): Hersteller-Blatt ist gelbbraun. Je Variante eigenes Material-Kind MI_Ash_Fichte_Blatt[_0N]
(Leaf Tint natürlich-dunkelgrün; erster Versuch 0,42/0,78/0,36 war neongrün) und eigenes Modell SM_AshTree_Spruce_Gruen[_0N]
(Kopie spruce_full_0N, Blatt-Platz getauscht) für Foliage-Typ UND Ernte-Blueprint (ESRPG tauscht beim Axthieb gegen DefaultMesh).
Lädt vorher alle Gelände-/Foliage-Teile. Aufruf: ue_remote.py "G:/Game/Tools/green_spruce_mesh.py [R G B]" --project Ash"""
import sys
import unreal

TAG = "ASH-FICHTE"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
R = "/Game/Ash/Items/Resources/"
PN = "/Game/Vendor/MedievalGameEnvironment/ThirdParty/PN_interactiveSpruceForest/"
tint = [float(v) for v in sys.argv[1:4]] if len(sys.argv) > 3 else [0.52, 0.64, 0.44]
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
wpl = unreal.WorldPartitionBlueprintLibrary
wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()
                 if any(k in str(d.get_editor_property("native_class")) for k in ("Landscape", "InstancedFoliageActor"))])
# Variante: (Suffix, Foliage-Typ, Ernte-Blueprint)
VARIANTS = [("01", "FT_AshTree_Spruce", "BP_AshTree_Spruce"), ("02", "FT_AshTree_SpruceValley_02", "BP_AshTree_Spruce_02"),
            ("03", "FT_AshTree_SpruceValley_03", "BP_AshTree_Spruce_03")]
for v, ft_name, bp_name in VARIANTS:
    suf = "" if v == "01" else f"_{v}"
    mi_path = f"/Game/Ash/World/Regions/Valley/MI_Ash_Fichte_Blatt{suf}"
    if not eal.does_asset_exist(mi_path):
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(mi_path.rsplit("/", 1)[1], "/Game/Ash/World/Regions/Valley",
                                                                unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi = unreal.load_asset(mi_path)
    mel.set_material_instance_parent(mi, unreal.load_asset(PN + f"Materials/MaterialInstances/full/high/spruce_full_{v}_leaf"))
    mel.set_material_instance_vector_parameter_value(mi, "Leaf Tint", unreal.LinearColor(tint[0], tint[1], tint[2], 0.0))
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi, False)
    mesh_path = R + f"SM_AshTree_Spruce_Gruen{suf}"
    if not eal.does_asset_exist(mesh_path):
        eal.duplicate_asset(PN + f"Meshes/full/high/spruce_full_{v}", mesh_path)
    mesh = unreal.load_asset(mesh_path)
    mesh.modify()
    slot = next(i for i, s in enumerate(mesh.static_materials) if s.material_interface and "leaf" in s.material_interface.get_name().lower()
                or (s.material_interface and s.material_interface.get_name().startswith("MI_Ash_Fichte")))
    mesh.set_material(slot, mi)
    eal.save_loaded_asset(mesh, False)
    ft = unreal.load_asset(R + ft_name)
    ft.modify()
    ft.set_editor_property("mesh", mesh)
    ft.set_editor_property("override_materials", [])
    eal.save_loaded_asset(ft, False)
    bp = unreal.load_asset(R + bp_name)
    unreal.get_default_object(bp.generated_class()).set_editor_property("DefaultMesh", mesh)
    eal.save_loaded_asset(bp, False)
    print(f"{TAG} {v}: {mesh.get_name()} Platz {slot} = {mi.get_name()}, Tint {tint}, {ft_name} + {bp_name}")
print(f"{TAG} Karte gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
