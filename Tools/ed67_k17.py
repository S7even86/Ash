import unreal
cv=unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
sub=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
hs=sub.k2_gather_subobject_data_for_blueprint(cv)
o=""
for h in hs:
    d=unreal.SubobjectDataBlueprintFunctionLibrary.get_data(sub.k2_gather_subobject_data_for_blueprint(cv)[0]) if False else None
    obj=unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h)) if False else None
for h in hs:
    data=sub.k2_find_subobject_data_from_handle(h) if hasattr(sub,"k2_find_subobject_data_from_handle") else None
    o+=str(data)+"\n"
open(OUT,"w",encoding="utf-8").write(o)
