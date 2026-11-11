"""Licht/Himmel/Belichtung/Foliage-Einstellungen einer Karte auflisten (Vergleich Lager-Demo <-> Ash, 04.10.).
Headless: UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="G:/Game/Tools/inspect_lighting.py <Kartenpfad>"
Im Editor: ue_remote.py "G:/Game/Tools/inspect_lighting.py" (nimmt die offene Karte). Ausgabe als Warnung ASH-LIGHT ..."""
import sys
import unreal


def out(*a):
    unreal.log_warning("ASH-LIGHT " + " ".join(str(x) for x in a))


if len(sys.argv) > 1:
    unreal.EditorLoadingAndSavingUtils.load_map(sys.argv[1])
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
out("Karte", world.get_path_name())
SL = unreal.SystemLibrary
out("CVars", {c: SL.get_console_variable_float_value(c) for c in ["r.DynamicGlobalIlluminationMethod", "r.ReflectionMethod", "r.Shadow.Virtual.Enable",
    "r.Lumen.HardwareRayTracing", "r.RayTracing", "r.AntiAliasingMethod", "r.Nanite.Foliage", "sg.FoliageQuality", "r.ScreenPercentage"]})


def g(o, k):
    try:
        v = o.get_editor_property(k)
        return round(v, 3) if isinstance(v, float) else (str(v).split(".")[-1] if hasattr(v, "name") and not isinstance(v, (int, float, str)) else v)
    except Exception:
        return "-"


def comps(actor):
    for c in actor.get_components_by_class(unreal.ActorComponent):
        yield c


for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    for c in comps(a):
        n = c.get_class().get_name()
        if n == "DirectionalLightComponent":
            out("Sonne", a.get_actor_label(), {k: g(c, k) for k in ("intensity", "temperature", "use_temperature", "cast_shadows",
                "atmosphere_sun_light", "visible", "light_source_angle", "dynamic_shadow_distance_movable_light", "indirect_lighting_intensity")})
        elif n == "SkyLightComponent":
            out("Himmelslicht", a.get_actor_label(), {k: g(c, k) for k in ("intensity", "real_time_capture", "source_type", "lower_hemisphere_is_black",
                "visible", "indirect_lighting_intensity", "volumetric_scattering_intensity")})
        elif n == "ExponentialHeightFogComponent":
            out("Nebel", a.get_actor_label(), {k: g(c, k) for k in ("fog_density", "fog_height_falloff", "volumetric_fog", "start_distance", "visible")})
        elif n in ("SkyAtmosphereComponent", "VolumetricCloudComponent"):
            out(n, a.get_actor_label(), "sichtbar", g(c, "visible"))
    if isinstance(a, unreal.PostProcessVolume):
        s = a.get_editor_property("settings")
        keys = ("auto_exposure_method", "auto_exposure_bias", "auto_exposure_min_brightness", "auto_exposure_max_brightness",
                "dynamic_global_illumination_method", "reflection_method", "lumen_scene_lighting_quality", "lumen_final_gather_quality",
                "color_saturation", "color_contrast", "bloom_intensity", "ambient_occlusion_intensity", "indirect_lighting_intensity")
        over = {k: g(s, k) for k in keys if g(s, "override_" + k) is True}
        out("Nachbearbeitung", a.get_actor_label(), "unbound", a.get_editor_property("unbound"), "überschrieben", over)
for ifa in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.InstancedFoliageActor):
    for c in ifa.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m = c.get_editor_property("static_mesh")
        if m and any(k in m.get_name() for k in ("Pine", "Spruce", "Tree", "Beech", "Oak")):
            out("Foliage", m.get_name(), c.get_class().get_name(), "n", c.get_instance_count(), "Schatten", g(c, "cast_shadow"),
                "Cull", g(c, "instance_start_cull_distance"), g(c, "instance_end_cull_distance"), "WPO-Aus", g(c, "world_position_offset_disable_distance"),
                "DF", g(c, "affect_distance_field_lighting"), "Mat", [mi.get_name() for mi in c.get_materials()][:3])
            break
