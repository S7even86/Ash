import unreal
K="/Game/Ash/Characters/Player/Kleidung/"
ar = unreal.AssetRegistryHelpers.get_asset_registry()
o=""
for a in ar.get_assets_by_path(K, recursive=True):
    o+="%s %s\n"%(a.asset_name, a.asset_class_path.asset_name)
m=unreal.load_asset(K+"SK_AshBruche_Knie_MH")
for i,s in enumerate(m.get_editor_property("materials")):
    o+="slot %d %s -> %s\n"%(i, s.material_slot_name, s.material_interface.get_path_name() if s.material_interface else None)
mat=unreal.load_asset("/Game/MetaHumans/Common/Optional/Clothing/DefaultGarment/ClothAssets/bodyShapeA/Materials/M_DG_bodyShapeA_Short")
o+="parent mat %s\n"%mat
open(OUT,"w",encoding="utf-8").write(o)
