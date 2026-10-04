"""Freie Kamera (ohne Play): von Punkt A (X Y, Höhe über Boden) auf Punkt B (X Y, Höhe über Boden) blicken, PNG 1600x900.
Aufruf: ue_remote.py "G:/Game/Tools/capture_view.py AX AY AH BX BY BH Name" --project Ash  -> Ash/Saved/Screenshots/Views/<Name>.png"""
import math
import sys
import unreal

ax, ay, ah, bx, by, bh = (float(v) for v in sys.argv[1:7])
name = sys.argv[7]
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def gz(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x * 100, y * 100, 80000), unreal.Vector(x * 100, y * 100, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z if hit else 0.0


cam = unreal.Vector(ax * 100, ay * 100, gz(ax, ay) + ah * 100)
tgt = unreal.Vector(bx * 100, by * 100, gz(bx, by) + bh * 100)
v = tgt - cam
rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))
rt = unreal.RenderingLibrary.create_render_target2d(world, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, cam, rot)
c = cap.capture_component2d
c.set_editor_property("texture_target", rt)
c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property("fov_angle", 70.0)
pp = c.get_editor_property("post_process_settings")
pp.set_editor_property("override_auto_exposure_method", True)
pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property("override_auto_exposure_bias", True)
pp.set_editor_property("auto_exposure_bias", 7.0)
c.set_editor_property("post_process_settings", pp)
c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, "G:/Game/Ash/Saved/Screenshots/Views", f"{name}.png")
eas.destroy_actor(cap)
print(f"ASH-VIEW {name}.png")
