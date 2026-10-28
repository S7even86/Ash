# Testkarte V2: Material-Kopien mit passender Kachelgröße für die Bodenplatten (S7even 28.10.: Ablage Ash/Dev/Maps/V2_Material).
# Die Vorlagen sind für Landschaften gedacht; auf einer Platte entspricht UV 0..1 der ganzen Platte, darum wird die Kachelung
# mit der Plattengröße in Metern multipliziert. Wiederholbar: vorhandene Kopien werden nur neu eingestellt.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/materialien.py   → Log ASH-MAT
import unreal
ORT = "/Game/Ash/Dev/Maps/V2_Material"
mel, eal = unreal.MaterialEditingLibrary, unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
# Name, Vorlage, {Regler: Faktor auf den Vorgabewert}
KOPIEN = [
    ("MI_V2_Wiese", "/Game/Vendor/Brushify/DesignPacks/MasterMaterial/Presets/Landscape/MI_Grass",
     {"Global_Tiling": 40, "Detail_Tiling": 40, "Macro_Tiling": 40}),          # Wiesenplatte 40 × 40 m
    ("MI_V2_Gasse", "/Game/Vendor/UltimateFarming/Materials/MI_Ground", {"UV": 3}),   # Gassenstück etwa 6 × 6 m
    ("MI_V2_Sand", "/Game/Vendor/Brushify/Materials/Landscape/ProceduralMeshes/Rocks/Pebbles_01/MI_Pebbles_01_beach",
     {"Tiling": 12, "DetailTiling": 12}),                                       # Arena 48 m
]
for name, vorlage, regler in KOPIEN:
    pfad = f"{ORT}/{name}"
    eltern = unreal.load_asset(vorlage)
    mi = unreal.load_asset(pfad) if eal.does_asset_exist(pfad) else \
        tools.create_asset(name, ORT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, eltern)
    werte = {}
    for r, faktor in regler.items():
        v = mel.get_material_instance_scalar_parameter_value(eltern, r) or 1.0
        mel.set_material_instance_scalar_parameter_value(mi, r, v * faktor); werte[r] = round(v * faktor, 3)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi, False)
    unreal.log(f"ASH-MAT {name}: {werte}")
unreal.log("ASH-MAT PASSED")
