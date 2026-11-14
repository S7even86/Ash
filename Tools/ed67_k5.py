import unreal
K="/Game/Ash/Characters/Player/Kleidung/"
o=""
for n in ["SK_AshLinen_Pants_MH","SK_AshLinen_Shirt_MH","SK_AshWool_Pants_MH","SK_AshLinen_Shoes_MH","SK_AshLinen_Helm_MH"]:
    m=unreal.load_asset(K+n)
    for i,s in enumerate(m.get_editor_property("materials")):
        mi=s.material_interface
        o+="%s slot %d %s -> %s\n"%(n,i, s.material_slot_name, mi.get_path_name() if mi else None)
dt=unreal.load_asset("/Game/Ash/Data/DT_ItemData") if unreal.EditorAssetLibrary.does_asset_exist("/Game/Ash/Data/DT_ItemData") else None
o+=str(dt)+"\n"
open(OUT,"w",encoding="utf-8").write(o)
