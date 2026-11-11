"""Liest Brushify-Stellschrauben in Ash aus (nur lesend): Landschafts-Material, Grastypen, Wind-MPC, Landschaft im offenen Level.
Aufruf: ue_remote.py "G:/Game/Tools/probe_brushify.py" --project Ash"""
import unreal

TAG = "ASH-BRUSH"
B = "/Game/Vendor/Brushify/Materials"
mel = unreal.MaterialEditingLibrary


def mi_info(path):
    mi = unreal.load_asset(path)
    if not mi:
        print(f"{TAG} fehlt {path}")
        return
    print(f"{TAG} MI {path} parent={mi.get_editor_property('parent').get_path_name() if mi.get_editor_property('parent') else None}")
    for n in mel.get_static_switch_parameter_names(mi):
        print(f"{TAG}   switch {n} = {mel.get_material_instance_static_switch_parameter_value(mi, n)}")
    for n in mel.get_scalar_parameter_names(mi):
        print(f"{TAG}   scalar {n} = {round(mel.get_material_instance_scalar_parameter_value(mi, n), 3)}")


world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print(f"{TAG} Level {world.get_path_name()}")
lands = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.LandscapeProxy)
seen = set()
for l in lands[:3]:
    mat = l.get_editor_property("landscape_material")
    p = mat.get_path_name() if mat else None
    props = {}
    for k in ["nanite_enabled", "use_dynamic_material_instance", "runtime_virtual_textures", "lod_distribution_setting",
              "lod0_distribution_setting", "lod0_screen_size", "static_lighting_lod", "cast_shadow", "used_for_navigation",
              "bake_material_position_offset_into_collision", "collision_mip_level", "simple_collision_mip_level",
              "virtual_texture_render_with_quad", "max_lod_level", "component_screen_size_to_use_sub_sections"]:
        try:
            v = l.get_editor_property(k)
            props[k] = v if not isinstance(v, unreal.Array) else [x.get_name() for x in v]
        except Exception:
            pass
    print(f"{TAG} Landschaft {l.get_name()} ({l.get_class().get_name()}) mat={p} {props}")
    if p and p not in seen:
        seen.add(p)
        mi_info(p)
print(f"{TAG} Landschafts-Actors gesamt {len(lands)}")

reg = unreal.AssetRegistryHelpers.get_asset_registry()
for a in reg.get_assets_by_path(f"{B}/Landscape/GrassTypes"):
    gt = a.get_asset()
    for v in gt.get_editor_property("grass_varieties"):
        m = v.get_editor_property("grass_mesh")
        dens = v.get_editor_property("grass_density").get_editor_property("default")
        sc = v.get_editor_property("start_cull_distance").get_editor_property("default")
        ec = v.get_editor_property("end_cull_distance").get_editor_property("default")
        nan = m.get_editor_property("nanite_settings").get_editor_property("enabled") if m else None
        print(f"{TAG} Gras {a.asset_name}: {m.get_name() if m else None} dichte={dens} cull={sc}-{ec} "
              f"schatten={v.get_editor_property('cast_shadow_mode') if hasattr(v, 'cast_shadow_mode') else v.get_editor_property('cast_dynamic_shadow')} "
              f"nanite={nan} grid={v.get_editor_property('use_grid')} lods={m.get_num_lods() if m else None}")

mpc = unreal.load_asset(f"{B}/Wind/MPC_Wind")
print(f"{TAG} MPC_Wind scalars={[(p.parameter_name, p.default_value) for p in mpc.get_editor_property('scalar_parameters')]} "
      f"vectors={[(p.parameter_name, p.default_value) for p in mpc.get_editor_property('vector_parameters')]}")
pp = unreal.load_asset(f"{B}/Landscape/Collections/PlayerPosition")
print(f"{TAG} PlayerPosition scalars={[p.parameter_name for p in pp.get_editor_property('scalar_parameters')]} "
      f"vectors={[p.parameter_name for p in pp.get_editor_property('vector_parameters')]}")
mi_info(f"{B}/Landscape/MI_Landscape")
