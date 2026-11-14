exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
MODE = ARGS
kein_play()
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
L = unreal.SubobjectDataBlueprintFunctionLibrary
by = {}
for h in sub.k2_gather_subobject_data_for_blueprint(bp):
    c = L.get_object(sub.k2_find_subobject_data_from_handle(h), True)
    if c is not None: by.setdefault(c.get_name(), c)
for n in ("BodyMesh","Bottom","Feet","Torso","Mesh"):
    c = by[n+"_GEN_VARIABLE"]
    o = n
    for p in ("visible","hidden_in_game","visible_in_ray_tracing","render_in_main_pass","render_custom_depth"):
        try: o += " %s=%s" % (p, c.get_editor_property(p))
        except Exception as e: o += " %s=?" % p
    try: o += " mesh=%s" % (c.get_editor_property("skeletal_mesh_asset").get_name() if c.get_editor_property("skeletal_mesh_asset") else None)
    except Exception: pass
    print(o)
if MODE == "hide": by["BodyMesh_GEN_VARIABLE"].set_editor_property("visible", False)
if MODE == "show": by["BodyMesh_GEN_VARIABLE"].set_editor_property("visible", True)
BT.compile_blueprint(bp)
