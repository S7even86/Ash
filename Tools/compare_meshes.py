"""Musterreihe (04.10.): Kandidaten-Meshes nebeneinander auf eine Wiese im Tal stellen, aus Spielerhöhe fotografieren, wieder löschen.
Aufruf: ue_remote.py "G:/Game/Tools/compare_meshes.py <Name> <X> <Y> <Pfad:Skala>,<Pfad:Skala>,... [Kamera-m Zielhöhe-m Abstand-m]" --project Ash
Bild: Ash/Saved/Screenshots/Views/Muster_<Name>.png (Reihe von links nach rechts, 1,6 m Abstand, Kamera 4,5 m davor)."""
import math
import sys
import unreal

name, cx, cy = sys.argv[1], float(sys.argv[2]) * 100, float(sys.argv[3]) * 100
items = [(p.rsplit(":", 1)[0], float(p.rsplit(":", 1)[1])) for p in sys.argv[4].split(",")]
cam_d = float(sys.argv[5]) * 100 if len(sys.argv) > 5 else 450.0      # optional: Kameraabstand m, Zielhöhe m, Abstand der Objekte m
tgt_h = float(sys.argv[6]) * 100 if len(sys.argv) > 6 else 40.0
gap = float(sys.argv[7]) * 100 if len(sys.argv) > 7 else 160.0
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def gz(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 80000), unreal.Vector(x, y, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z if hit else 0.0


spawned = []
x0 = -gap * (len(items) - 1) / 2
for i, (path, sc) in enumerate(items):
    y = cy + x0 + i * gap
    a = eas.spawn_actor_from_object(unreal.load_asset(path), unreal.Vector(cx, y, gz(cx, y)), unreal.Rotator(roll=0, pitch=0, yaw=30 * i))
    a.set_actor_scale3d(unreal.Vector(sc, sc, sc))
    spawned.append(a)
cam = unreal.Vector(cx - cam_d, cy, gz(cx - cam_d, cy) + 170)
tgt = unreal.Vector(cx, cy, gz(cx, cy) + tgt_h)
v = tgt - cam
rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))
rt = unreal.RenderingLibrary.create_render_target2d(world, 1800, 700, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, cam, rot)
c = cap.capture_component2d
c.set_editor_property("texture_target", rt)
c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property("fov_angle", 75.0)
pp = c.get_editor_property("post_process_settings")
pp.set_editor_property("override_auto_exposure_method", True)
pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property("override_auto_exposure_bias", True)
pp.set_editor_property("auto_exposure_bias", 7.0)
c.set_editor_property("post_process_settings", pp)
c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, "G:/Game/Ash/Saved/Screenshots/Views", f"Muster_{name}.png")
for a in spawned + [cap]:
    eas.destroy_actor(a)
print(f"ASH-MUSTER {name}: " + " | ".join(p.rsplit('/', 1)[1] + f" x{s}" for p, s in items))
