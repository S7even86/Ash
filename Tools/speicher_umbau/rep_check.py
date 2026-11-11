import unreal
cls = unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C")
cdo = unreal.get_default_object(cls)
for n in ("replicates", "component_replicates", "is_replicated"):
    try: print("PROBE cdo", n, cdo.get_editor_property(n))
    except Exception as e: print("PROBE cdo?", n, str(e)[:80])
try: print("PROBE cdo func", cdo.get_editor_property("replicates"))
except Exception as e: print("PROBE f?", str(e)[:80])
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for p in ("/Game/Ash/Core/BP_PlayerController", "/Game/Ash/Core/BP_LobbyController"):
    bp = unreal.load_asset(p)
    if not bp:
        print("PROBE fehlt", p); continue
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        d = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h)
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(d)
        if o and "CharakterClient" in o.get_class().get_name():
            print("PROBE", p, o.get_name(), o.get_editor_property("replicates"))
