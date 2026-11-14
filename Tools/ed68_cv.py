import unreal
bp=unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
sub=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
L=unreal.SubobjectDataBlueprintFunctionLibrary
o=""
for h in sub.k2_gather_subobject_data_for_blueprint(bp):
    d=sub.k2_find_subobject_data_from_handle(h)
    c=L.get_object(d, True)
    if c is None: continue
    o+="%s %s\n"%(c.get_name(), c.get_class().get_name())
    if isinstance(c, unreal.SceneCaptureComponent2D):
        for p in ["capture_source","primitive_render_mode","post_process_blend_weight","capture_every_frame","use_ray_tracing_if_enabled"]:
            try: o+="  %s=%s\n"%(p,c.get_editor_property(p))
            except Exception as e: o+="  %s ERR\n"%p
        try: o+="  show_flags=%s\n"%[(s.show_flag_name,s.enabled) for s in c.get_editor_property("show_flag_settings")]
        except Exception as e: o+=" sf ERR %s\n"%e
        try:
            pp=c.get_editor_property("post_process_settings")
            for p in ["override_auto_exposure_method","auto_exposure_method","override_auto_exposure_bias","auto_exposure_bias","override_auto_exposure_min_brightness","auto_exposure_min_brightness","auto_exposure_max_brightness"]:
                o+="  pp.%s=%s\n"%(p,pp.get_editor_property(p))
        except Exception as e: o+=" pp ERR %s\n"%e
    if isinstance(c, unreal.LightComponent):
        o+="  intensity=%s color=%s loc=%s rot=%s\n"%(c.get_editor_property("intensity"),c.get_editor_property("light_color"),c.get_editor_property("relative_location"),c.get_editor_property("relative_rotation"))
open(OUT,"w",encoding="utf-8").write(o)
