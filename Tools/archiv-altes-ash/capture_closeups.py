"""Nahaufnahmen (ohne Play) je Foliage-Art im neuen Tal: nächste Instanz zum Start, Kamera 9 m davor auf 1,7 m Augenhöhe,
Blick auf die halbe Höhe (Bäume) bzw. den Strauch. Bilder: Ash/Saved/Screenshots/Closeups/<Name>.png.
Aufruf: ue_remote.py "G:/Game/Tools/capture_closeups.py Name1,Name2,..." --project Ash   (Name = Mesh-Name, z. B. S_Pine_01)"""
import math
import sys
import unreal

names = sys.argv[1].split(",")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
import os
start = unreal.Vector(*[float(v) for v in os.environ.get("ASH_CLOSE_START", "18600,60700,0").split(",")])
found = {}
for ifa in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.InstancedFoliageActor):
    for c in ifa.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m = c.get_editor_property("static_mesh")
        if not m or m.get_name() not in names:
            continue
        for i in range(0, c.get_instance_count(), max(1, c.get_instance_count() // 200)):
            t = c.get_instance_transform(i, True)
            d = math.hypot(t.translation.x - start.x, t.translation.y - start.y)
            if m.get_name() not in found or d < found[m.get_name()][0]:
                found[m.get_name()] = (d, t, m)
rt = unreal.RenderingLibrary.create_render_target2d(world, 1200, 800, unreal.TextureRenderTargetFormat.RTF_RGBA8)
for name, (d, t, m) in found.items():
    b = m.get_bounds()
    h = (b.origin.z + b.box_extent.z) * t.scale3d.z          # Höhe in cm
    target = t.translation + unreal.Vector(0, 0, max(min(h * 0.45, 900), 60))
    dist = max(900.0, h * 0.9) if h > 400 else 350.0
    cam = t.translation + unreal.Vector(-dist, -dist * 0.3, 170 if h <= 400 else 250)
    v = target - cam
    rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, cam, rot)
    cc = cap.capture_component2d
    cc.set_editor_property("texture_target", rt)
    cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    cc.set_editor_property("fov_angle", 60.0)
    pp = cc.get_editor_property("post_process_settings")
    pp.set_editor_property("override_auto_exposure_method", True)
    pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    pp.set_editor_property("override_auto_exposure_bias", True)
    pp.set_editor_property("auto_exposure_bias", 7.0)
    cc.set_editor_property("post_process_settings", pp)
    cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, "G:/Game/Ash/Saved/Screenshots/Closeups", f"{name}.png")
    eas.destroy_actor(cap)
    print(f"ASH-CLOSE {name}: Instanz {d / 100:.0f} m vom Start, Höhe {h / 100:.0f} m")
print("ASH-CLOSE fehlt:", [n for n in names if n not in found])
