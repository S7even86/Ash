import unreal
out=[]
K="/Game/Ash/Characters/Player/Kleidung/"
for n in ["MI_AshUnderwear_Short","MI_AshWool_Pants","MI_AshCloth_Wool_Legs","MI_AshBody_Base","MI_AshBruche"]:
    a=unreal.load_asset(K+n); p=a.get_editor_property("parent")
    out.append("## %s parent=%s"%(n,p.get_path_name()))
    q=p
    while isinstance(q, unreal.MaterialInstanceConstant): q=q.get_editor_property("parent")
    out.append("   master %s blend=%s two=%s"%(q.get_path_name(), q.get_editor_property("blend_mode"), q.get_editor_property("two_sided")))
    for t in a.get_editor_property("texture_parameter_values"): out.append("  tex %s = %s"%(t.parameter_info.name, t.parameter_value.get_path_name() if t.parameter_value else None))
    for t in a.get_editor_property("vector_parameter_values"): out.append("  vec %s = %s"%(t.parameter_info.name, t.parameter_value))
    for t in a.get_editor_property("scalar_parameter_values"): out.append("  sc %s = %s"%(t.parameter_info.name, t.parameter_value))
open(OUT,"w").write("\n".join(out)); print("ok")
