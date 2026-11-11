"""Treffer-Oberflächen und Blut-Decals (S7even 15.10. Handtest im Testraum):
- „Wolf-Treffer klingt nicht gut (der Schlag-Ton selbst)“: Kapsel war schon PM_Flesh, das Körper-Mesh nicht -> trifft der Schlag
  den Körper, meldet ESRPG Standard (Faust: Knochen auf Holz). Mesh von Wolf und Bandit-Basis bekommt PM_Flesh.
- „Blut-Decals glänzen ein wenig“: Roughness_Mul der drei Decal-Instanzen hoch (BloodDecals liegt unter Vendor/, nicht in Git –
  nach neuem Laden des Pakets dieses Skript erneut laufen lassen).
Aufruf: ue_remote.py "G:/Game/Tools/treffer_material.py" --project Ash   (kein Play)"""
import unreal

RAUH = 2.5   # Roughness_Mul (Grundwert im Material: s. Ausgabe)
FLEISCH = "/Game/EasySurvivalRPG/Blueprints/PhysicalMaterials/PM_Flesh"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play läuft – erst beenden")
MEL = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
m = unreal.load_asset("/Game/Vendor/BloodDecals/Materials/M_BloodDecal_Master")
print("ASH-TMAT Roughness_Mul Grundwert", MEL.get_material_default_scalar_parameter_value(m, "Roughness_Mul"))
for mi in ["MI_Blood_Splatter", "MI_Blood_Trail", "MI_Blood_PoolFootprints"]:
    a = unreal.load_asset("/Game/Vendor/BloodDecals/Materials/" + mi)
    MEL.set_material_instance_scalar_parameter_value(a, "Roughness_Mul", RAUH)
    MEL.update_material_instance(a)
    eal.save_loaded_asset(a, only_if_is_dirty=False)
    print("ASH-TMAT", mi, MEL.get_material_instance_scalar_parameter_value(a, "Roughness_Mul"))
pm = unreal.load_asset(FLEISCH)
for p in ["/Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf", "/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base"]:
    bp = unreal.load_asset(p)
    mesh = unreal.get_default_object(bp.generated_class()).get_editor_property("mesh")
    mesh.set_phys_material_override(pm)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    o = unreal.get_default_object(unreal.load_asset(p).generated_class()).get_editor_property("mesh").get_editor_property("body_instance").get_editor_property("phys_material_override")
    print("ASH-TMAT", p.split("/")[-1], "Mesh-Material", o.get_name() if o else None)
