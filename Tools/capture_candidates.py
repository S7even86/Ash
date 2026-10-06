"""Kandidaten-Nahaufnahmen für die Asset-Leiter (ohne Play, ohne Speichern): spawnt jedes Modell aus einer
JSON-Liste kurz auf einer eigenen Bühne weit außerhalb der Karte, rendert ein Bild und löscht alles wieder.
Aufruf: ue_remote.py "G:/Game/Tools/capture_candidates.py <spec.json> <Ausgabeordner>" --project Ash|AshLager --timeout 900
spec.json = {"gruppe": [{"label": "...", "name": "SM_x", "pack": "/Game/Vendor/Pfad" (optional), "path": "/Game/.../SM_x" (optional)}, ...]}
Bild je Eintrag: <Ausgabeordner>/<gruppe>__<nr>_<label>.png (1200x800, feste Belichtung wie capture_closeups.py).
Bühne: graue Platte bei STAGE (Umgebungsvariable ASH_STAGE "x,y,z", Standard 0,-400000,20000), Kamera schräg von vorn links."""
import json
import math
import os
import re
import sys
import unreal

spec_path, out_dir = sys.argv[1], sys.argv[2]
spec = json.load(open(spec_path, encoding="utf-8"))
os.makedirs(out_dir, exist_ok=True)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
stage = unreal.Vector(*[float(v) for v in os.environ.get("ASH_STAGE", "0,-400000,20000").split(",")])

# ---------------------------------------------------------------- Modelle finden
index = {}
flt = unreal.ARFilter(package_paths=["/Game"], recursive_paths=True,
                      class_names=["StaticMesh", "SkeletalMesh", "Blueprint"])
for a in ar.get_assets(flt):
    index.setdefault(str(a.asset_name), []).append(str(a.package_name))

def resolve(e):
    if e.get("path"):
        return e["path"] if unreal.EditorAssetLibrary.does_asset_exist(e["path"]) else None
    cands = index.get(e["name"], [])
    if e.get("pack"):
        cands = [c for c in cands if c.startswith(e["pack"])]
    cands = [c for c in cands if "/Vendor/" in c or "/EasySurvivalRPG/" in c or "/Game/" in c]
    return sorted(cands, key=len)[0] if cands else None

# ---------------------------------------------------------------- Texturen vollständig laden (Bühne liegt weit weg vom Editor-Blick)
unreal.SystemLibrary.execute_console_command(world, "r.Streaming.FullyLoadUsedTextures 1")

# ---------------------------------------------------------------- eigene Beleuchtung (ASH_LIGHTRIG=1, für Karten mit gebackenem Licht)
rig = []
if os.environ.get("ASH_LIGHTRIG", "0") == "1":
    sun = eas.spawn_actor_from_class(unreal.DirectionalLight, stage + unreal.Vector(0, 0, 5000), unreal.Rotator(roll=0.0, pitch=-50.0, yaw=40.0))
    sun.light_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sun.light_component.set_editor_property("intensity", 8.0)
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    atm = eas.spawn_actor_from_class(unreal.SkyAtmosphere, stage)
    sky = eas.spawn_actor_from_class(unreal.SkyLight, stage + unreal.Vector(0, 0, 1000))
    sky.light_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sky.light_component.set_editor_property("real_time_capture", True)
    rig = [sun, atm, sky]
    for a in rig:
        a.set_actor_label("_Kandidaten_Licht")

# ---------------------------------------------------------------- Bühne
plane = unreal.load_asset("/Engine/BasicShapes/Plane")
floor = eas.spawn_actor_from_object(plane, stage, unreal.Rotator(0, 0, 0))
floor.set_actor_scale3d(unreal.Vector(60, 60, 1))
floor.set_actor_label("_Kandidaten_Buehne")
mat = unreal.load_asset("/Game/Ash/Dev/Materials/Zoo/MI_Zoo_boden")
if mat:
    floor.static_mesh_component.set_material(0, mat)
else:
    # dunkle Platte wie im Zoo, damit eine Automatik-Belichtung nicht auf eine weisse Flaeche einregelt
    mid = floor.static_mesh_component.create_dynamic_material_instance(0, unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial"))
    if mid:
        mid.set_vector_parameter_value("Color", unreal.LinearColor(0.16, 0.16, 0.17, 1.0))
rt = unreal.RenderingLibrary.create_render_target2d(world, 1200, 800, unreal.TextureRenderTargetFormat.RTF_RGBA8)

def mesh_bounds(actor):
    o, ext = actor.get_actor_bounds(False)
    return o, ext

def capture(actor, fname):
    o, ext = mesh_bounds(actor)
    radius = max(ext.x, ext.y, ext.z, 20.0)
    dist = radius / math.tan(math.radians(60.0 / 2)) * 1.25 + radius
    yaw = math.radians(-145.0)   # von vorn links
    pitch_down = math.radians(22.0)
    cam = unreal.Vector(o.x + math.cos(yaw) * dist * math.cos(pitch_down),
                        o.y + math.sin(yaw) * dist * math.cos(pitch_down),
                        o.z + dist * math.sin(pitch_down))
    v = o - cam
    rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))),
                         yaw=math.degrees(math.atan2(v.y, v.x)))
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, cam, rot)
    cc = cap.capture_component2d
    cc.set_editor_property("texture_target", rt)
    src = os.environ.get("ASH_SOURCE", "final")
    cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_BASE_COLOR if src == "basecolor" else unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    cc.set_editor_property("fov_angle", 60.0)
    pp = cc.get_editor_property("post_process_settings")
    pp.set_editor_property("override_auto_exposure_method", True)
    pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    pp.set_editor_property("override_auto_exposure_bias", True)
    pp.set_editor_property("auto_exposure_bias", float(os.environ.get("ASH_EXPOSURE", "7.0")))
    cc.set_editor_property("post_process_settings", pp)
    cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, fname)
    eas.destroy_actor(cap)
    return radius

results = []
for group, entries in spec.items():
    for n, e in enumerate(entries, 1):
        path = resolve(e)
        label = re.sub(r"[^A-Za-z0-9_.-]+", "_", e["label"])
        fname = f"{group}__{n:02d}_{label}.png"
        if not path:
            results.append(dict(group=group, label=e["label"], ok=False, why="nicht gefunden", name=e.get("name")))
            print(f"ASH-KAND fehlt: {group} / {e['label']} ({e.get('name')})")
            continue
        obj = unreal.load_asset(path)
        try:
            act = eas.spawn_actor_from_object(obj, stage + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0))
        except Exception as ex:
            act = None
        if not act:
            results.append(dict(group=group, label=e["label"], ok=False, why="spawn fehlgeschlagen", path=path))
            print(f"ASH-KAND spawn fehlgeschlagen: {group} / {e['label']} ({path})")
            continue
        # auf die Platte stellen (Unterkante auf Bühne)
        o, ext = mesh_bounds(act)
        loc = act.get_actor_location()
        act.set_actor_location(unreal.Vector(stage.x - (o.x - loc.x), stage.y - (o.y - loc.y), stage.z + 1 - (o.z - ext.z - loc.z)), False, False)
        try:
            act.prestream_textures(2.0, True)
        except Exception:
            pass
        radius = capture(act, fname)
        eas.destroy_actor(act)
        results.append(dict(group=group, label=e["label"], ok=True, path=path, file=fname, size_cm=round(radius * 2)))
        print(f"ASH-KAND {group} / {e['label']}: {path} ({radius * 2:.0f} cm) -> {fname}")

eas.destroy_actor(floor)
for a in rig:
    eas.destroy_actor(a)
unreal.SystemLibrary.execute_console_command(world, "r.Streaming.FullyLoadUsedTextures 0")
json.dump(results, open(os.path.join(out_dir, "_ergebnis.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"ASH-KAND DONE {sum(1 for r in results if r['ok'])}/{len(results)} Bilder in {out_dir}")
