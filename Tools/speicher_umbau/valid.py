import unreal
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
cid = cdo.call_method("CharakterNeu", ("Pruefung",))
print("PROBE id", cid)
