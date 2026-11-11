# Paket 5: Kupfer-Aussehen für BP_AshMine_Copper (Kind der ESRPG-Eisenader).
# MI_AshRock_Copper: ESRPG-Gestein, grünlich-braun getönt (Parameter "Tint" aus MM_Rocks).
# MI_AshOre_CopperVein: ESRPG-Metalladern (MI_Metallic_M) in Kupferfarbe. Zuweisung im Konstruktions-Skript des Blueprints.
import unreal

DEST = "/Game/Ash/Items/Resources/Materials"
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary


def instance(name, parent_path):
    mi = unreal.load_asset(f"{DEST}/{name}")
    if not mi:
        mi = at.create_asset(name, DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, unreal.load_asset(parent_path))
    return mi


rock = instance("MI_AshRock_Copper", "/Game/EasySurvivalRPG/Materials/Instances/MI_Rocks_M_NoMoss")
mel.set_material_instance_vector_parameter_value(rock, "Tint", unreal.LinearColor(0.62, 0.85, 0.66, 1.0))
unreal.EditorAssetLibrary.save_loaded_asset(rock, only_if_is_dirty=False)

vein = instance("MI_AshOre_CopperVein", "/Game/EasySurvivalRPG/Materials/Instances/MI_Metallic_M")
names = [str(n) for n in mel.get_vector_parameter_names(vein.get_base_material())]
color_param = next((n for n in names if "color" in n.lower() or "tint" in n.lower()), None)
if color_param:
    mel.set_material_instance_vector_parameter_value(vein, color_param, unreal.LinearColor(0.72, 0.36, 0.18, 1.0))
unreal.EditorAssetLibrary.save_loaded_asset(vein, only_if_is_dirty=False)
print("ASH-CU Gestein Tint gesetzt; Adern-Parameter:", names, "->", color_param)
