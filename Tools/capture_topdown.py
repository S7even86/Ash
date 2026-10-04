"""Draufsicht (ohne Play) auf einen Punkt im Tal als PNG: SceneCapture2D senkrecht von oben, feste Belichtung.
Aufruf: ue_remote.py "G:/Game/Tools/capture_topdown.py <X m> <Y m> <Höhe über Boden m> <Name>" --project Ash
Bild: Ash/Saved/Screenshots/Topdown/<Name>.png (oben = Norden = +X)."""
import sys
import unreal

x, y, h, name = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x * 100, y * 100, 60000), unreal.Vector(x * 100, y * 100, -60000),
                                             unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
z = hit.to_tuple()[4].z if hit else 0.0
rt = unreal.RenderingLibrary.create_render_target2d(world, 1600, 1600, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(x * 100, y * 100, z + h * 100),
                                 unreal.Rotator(roll=0, pitch=-90, yaw=0))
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
unreal.RenderingLibrary.export_render_target(world, rt, "G:/Game/Ash/Saved/Screenshots/Topdown", f"{name}.png")
eas.destroy_actor(cap)
print(f"ASH-TOPDOWN {name}.png bei ({x}, {y}) aus {h} m")
