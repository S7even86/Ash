import unreal
bp = unreal.load_asset(ARGS[0])
ss = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
h = ss.k2_gather_subobject_data_for_blueprint(bp)
L=[]
for d in h:
    o = ss.k2_find_subobject_data_from_handle(d)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(o)
    s = obj.get_name()+" "+obj.get_class().get_name()
    try:
        if isinstance(obj, unreal.SkinnedMeshComponent):
            m = obj.get_editor_property("skinned_asset"); s += " mesh=%s mats=%s" % (m.get_path_name() if m else None, [x.get_path_name() if x else None for x in obj.get_materials()])
            try: s += " LC=%s"%obj.get_editor_property("lighting_channels")
            except Exception as e2: s+=" LCERR"
            s += " vis=%s hidden=%s" % (obj.get_editor_property("visible"), obj.get_editor_property("hidden_in_game"))
    except Exception as e: s += " ERR "+str(e)
    L.append(s)
open(OUT,"w",encoding="utf-8").write("\n".join(L))
