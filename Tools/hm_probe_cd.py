import unreal
c = unreal.load_class(None, "/Game/Ash/Core/Save/SAV_Customization.SAV_Customization_C")
o = unreal.get_default_object(c)
for n in ("CustomizationData", "Customization Data"):
    try:
        print("HM-PROBE", n, o.get_editor_property(n).export_text()[:600])
    except Exception as e:
        print("HM-PROBE", n, "?", str(e)[:100])
p = unreal.load_class(None, "/Game/Ash/Core/BP_LobbyPod.BP_LobbyPod_C")
po = unreal.get_default_object(p)
for n in ("PlayerData", "GenderType", "IsMainPod"):
    try:
        print("HM-PROBE", n, str(po.get_editor_property(n))[:200])
    except Exception as e:
        print("HM-PROBE", n, "?", str(e)[:100])
