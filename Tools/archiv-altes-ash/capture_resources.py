"""Nahaufnahmen aller Ressourcen im Tal aus Spielersicht (04.10., S7even: "Prüfe nochmal alle Ressourcen nach Optik").
Je Art die nächste Stelle zum Start: Kamera 1,7 m hoch, Abstand je nach Größe (2,5-6 m), Blick auf die Mitte des Objekts.
Bilder: Ash/Saved/Screenshots/Ressourcen/<Name>.png (1200x800, SceneCapture, feste Belichtung wie capture_view.py).
Aufruf: ue_remote.py "G:/Game/Tools/capture_resources.py" --project Ash --timeout 600   (L_AshValley offen, kein Play)"""
import math
import unreal

M = 100.0
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
R = "/Game/Ash/Items/Resources/"
START = unreal.Vector(18800, 60900, 0)
ACTORS = {"Stein_1": "BP_AshMine_Stone_01", "Stein_2": "BP_AshMine_Stone_02", "Kupfer": "BP_AshMine_Copper",
          "Eisen": "BP_AshMine_Iron", "Lehm": "BP_AshCollectable_Clay"}
FOLIAGE = {"Beere": "BP_AshInstanced_Berry", "Moos": "BP_AshInstanced_Moss", "Brennnessel": "BP_AshInstanced_Nettle",
           "Schafgarbe": "BP_AshInstanced_Yarrow", "Busch_S": "BP_AshInstanced_Bush_S", "Busch_M": "BP_AshInstanced_Bush_M",
           "Busch_L": "BP_AshInstanced_Bush_L", "Grasbueschel": "BP_AshInstanced_Grass_A", "Schilf": "BP_AshInstanced_Reed_A"}
spots = {}
for name, bp in ACTORS.items():
    cls = unreal.load_asset(R + bp).generated_class()
    acts = unreal.GameplayStatics.get_all_actors_of_class(world, cls)
    if acts:
        a = min(acts, key=lambda a: (a.get_actor_location() - START).length())
        o, e = a.get_actor_bounds(False)
        spots[name] = (o, e)
for name, bp in FOLIAGE.items():
    cls = unreal.load_asset(R + bp).generated_class()
    best = None
    for ifa in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.InstancedFoliageActor):
        for c in ifa.get_components_by_class(cls):
            n = c.get_instance_count()
            for i in range(0, n, max(1, n // 300)):
                t = c.get_instance_transform(i, True)
                d = (t.translation - START).length()
                if best is None or d < best[0]:
                    best = (d, t, c.get_editor_property("static_mesh"))
    if best:
        _, t, m = best
        e = m.get_bounds().box_extent * t.scale3d.z
        spots[name] = (t.translation + unreal.Vector(0, 0, e.z), e)
rt = unreal.RenderingLibrary.create_render_target2d(world, 1200, 800, unreal.TextureRenderTargetFormat.RTF_RGBA8)
for name, (o, e) in spots.items():
    size = max(e.x, e.y, e.z) / M
    dist = min(6.0, max(2.5, size * 3.0))
    best_cam = None
    for k in range(8):                     # Blickrichtung mit freier Sicht suchen (nicht in einem Baum/Busch stehen)
        ang = math.radians(k * 45 + 200)
        cx, cy = o.x + math.cos(ang) * dist * M, o.y + math.sin(ang) * dist * M
        hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(cx, cy, o.z + 5000), unreal.Vector(cx, cy, o.z - 5000),
                                                     unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if hit:
            t = hit.to_tuple()
            cls = t[9].get_class().get_name() if t[9] else ""
            if cls in ("Landscape", "LandscapeStreamingProxy"):
                best_cam = unreal.Vector(cx, cy, t[4].z + 170)
                break
    if best_cam is None:
        best_cam = unreal.Vector(o.x - dist * M, o.y, o.z + 170)
    v = o - best_cam
    rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, best_cam, rot)
    c = cap.capture_component2d
    c.set_editor_property("texture_target", rt)
    c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    c.set_editor_property("fov_angle", 60.0)
    pp = c.get_editor_property("post_process_settings")
    pp.set_editor_property("override_auto_exposure_method", True)
    pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    pp.set_editor_property("override_auto_exposure_bias", True)
    pp.set_editor_property("auto_exposure_bias", 7.0)
    c.set_editor_property("post_process_settings", pp)
    c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, "G:/Game/Ash/Saved/Screenshots/Ressourcen", f"{name}.png")
    eas.destroy_actor(cap)
    print(f"ASH-RESBILD {name}: {o.x / M:.0f}/{o.y / M:.0f}, Größe {size * 2:.1f} m, Abstand {dist:.1f} m")
