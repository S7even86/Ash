import unreal
o=""
m=unreal.load_asset("/Game/Ash/Characters/Player/Kleidung/SK_AshBruche_Knie_MH")
o+="mesh mats %s\n"%[(s.material_slot_name, s.material_interface.get_path_name() if s.material_interface else None) for s in m.get_editor_property("materials")]
for p in ARGS:
    mi=unreal.load_asset(p)
    if not mi: o+="fehlt "+p+"\n"; continue
    o+="%s parent=%s\n"%(p, mi.get_editor_property("parent").get_path_name() if hasattr(mi,"get_editor_property") and mi.get_editor_property("parent") else None)
    try:
        for t in mi.get_editor_property("texture_parameter_values"): o+="  tex %s = %s\n"%(t.parameter_info.name, t.parameter_value.get_path_name() if t.parameter_value else None)
        for t in mi.get_editor_property("vector_parameter_values"): o+="  vec %s = %s\n"%(t.parameter_info.name, t.parameter_value)
        for t in mi.get_editor_property("scalar_parameter_values"): o+="  sca %s = %s\n"%(t.parameter_info.name, t.parameter_value)
    except Exception as e: o+=" ERR %s\n"%e
open(OUT,"w",encoding="utf-8").write(o)
