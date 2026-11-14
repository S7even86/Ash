import unreal
mi=unreal.load_asset("/Game/Vendor/CGTrader/medieval_clothes/Material")
L=unreal.MaterialEditingLibrary
o=""
for pn in L.get_vector_parameter_names(mi): o+="vec %s=%s\n"%(pn,L.get_material_instance_vector_parameter_value(mi,pn))
for pn in L.get_scalar_parameter_names(mi): o+="sc %s=%s\n"%(pn,L.get_material_instance_scalar_parameter_value(mi,pn))
for pn in L.get_texture_parameter_names(mi): 
    t=L.get_material_instance_texture_parameter_value(mi,pn); o+="tex %s=%s\n"%(pn,t.get_path_name() if t else None)
open(OUT,"w",encoding="utf-8").write(o)
