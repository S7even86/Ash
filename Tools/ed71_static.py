import unreal
o=""
for p in ARGS:
    mi=unreal.load_asset(p)
    o+="## %s parent=%s\n"%(p, mi.get_editor_property("parent").get_path_name() if mi.get_editor_property("parent") else None)
    try:
        sp=mi.get_editor_property("static_parameters") if False else None
    except: pass
    try:
        o+=" static_switch overrides: %s\n"%[(str(x.parameter_info.name),x.value,x.override) for x in mi.get_editor_property("static_parameters").static_switch_parameters] if hasattr(mi,"get_editor_property") else ""
    except Exception as e: o+=" static ERR %s\n"%e
    for k in ("texture_parameter_values","vector_parameter_values","scalar_parameter_values"):
        try:
            vals=mi.get_editor_property(k)
            o+=" %s: %s\n"%(k,[(str(v.parameter_info.name), (v.parameter_value.get_path_name() if hasattr(v.parameter_value,"get_path_name") and v.parameter_value else (str(v.parameter_value) if not hasattr(v.parameter_value,"get_path_name") else None))) for v in vals][:60])
        except Exception as e: o+=" %s ERR %s\n"%(k,e)
open(OUT,"w",encoding="utf-8").write(o)
