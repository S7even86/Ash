"""Grünere Fichten (04.10.): Die MGE/PN-Fichte ist herstellerseitig gelbbraun (Blatt-Farbton "Leaf Tint" 0,82/0,59/1,0;
schon am 29.09. vor dem Wetter-Eingriff so). Eigene Material-Kinder unter Ash/World/Regions/Valley, zugewiesen nur über
Override-Materialien des Foliage-Typs FT_AshTree_Spruce (Hersteller-Material bleibt unberührt, zurücknehmen = Override leeren).
Aufruf: ue_remote.py "G:/Game/Tools/green_spruce.py [R G B]" --project Ash   (kein Play)"""
import sys
import unreal

TAG = "ASH-FICHTE"
DIR = "/Game/Ash/World/Regions/Valley"
SRC = "/Game/Vendor/MedievalGameEnvironment/ThirdParty/PN_interactiveSpruceForest/Materials/MaterialInstances/full/high/spruce_full_01_leaf"
tint = [float(v) for v in sys.argv[1:4]] if len(sys.argv) > 3 else [0.42, 0.78, 0.36]
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
path = f"{DIR}/MI_Ash_Fichte_Blatt"
if not eal.does_asset_exist(path):
    mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset("MI_Ash_Fichte_Blatt", DIR, unreal.MaterialInstanceConstant,
                                                                 unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, unreal.load_asset(SRC))
mi = unreal.load_asset(path)
mel.set_material_instance_vector_parameter_value(mi, "Leaf Tint", unreal.LinearColor(tint[0], tint[1], tint[2], 0.0))
mel.update_material_instance(mi)
eal.save_loaded_asset(mi, False)
ft = unreal.load_asset("/Game/Ash/Items/Resources/FT_AshTree_Spruce")
ft.modify()
ft.set_editor_property("override_materials", [None, mi, None, None])
eal.save_loaded_asset(ft, False)
print(f"{TAG} Leaf Tint {tint}, Override an FT_AshTree_Spruce gesetzt")
