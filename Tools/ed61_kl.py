import unreal
tpc=unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
ss=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
out=[]
for h in ss.k2_gather_subobject_data_for_blueprint(tpc):
    o=unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(ss.k2_find_subobject_data_from_handle(h)) if hasattr(unreal.SubobjectDataBlueprintFunctionLibrary,"get_associated_object") else None
    if o and "Kleidung" in o.get_name():
        out.append("COMP "+o.get_name()+" "+o.get_class().get_name())
        for n in ["Zeilen","Plaetze","Modelle","Materialien","Masken"]:
            try: v=o.get_editor_property(n); out.append(n+" %d: "%len(v)+str([x.get_path_name() if hasattr(x,"get_path_name") else str(x) for x in v]))
            except Exception as e: out.append(n+" ERR "+str(e)[:80])
open(OUT,"w",encoding="utf-8").write("\n".join(out)); print("ok",len(out))
