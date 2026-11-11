# Tier-Kapitel 31.10.: Stall und Zaun aus „Modular Town“ (Lager /Game/Town) in einer ungespeicherten Karte fotografieren. Hellgraue Säule = 1,80 m als Größenvergleich.
# Bilder: AshLager/Saved/Screenshots/WindowsEditor/town_<name>_<a|b>.png, Maße: AshLager/Saved/town_vergleich.json. Aufruf: ue_remote.py "G:/Game/Tools/stall_town.py" --project AshLager --timeout 120
import builtins
import json
import math
import unreal

NAMEN = {"BP_Barn_01": "stall", "BP_Barn_02": "stall", "BP_Barn_03": "stall", "BP_Barn_Out": "stall", "BP_Barn_Out_02": "stall", "SM_Fence_01": "zaun", "SM_Fence_02": "zaun", "SM_Fence_03": "zaun"}
ABST = 8000.0
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
AR = unreal.AssetRegistryHelpers.get_asset_registry()
AR.scan_paths_synchronous(["/Game/Town"], True)
PFAD = {str(a.asset_name): str(a.package_name) for a in AR.get_assets_by_path("/Game/Town", recursive=True) if str(a.asset_name) in NAMEN}
print("ASH-TOWN gefunden", PFAD)
U = unreal.EditorLoadingAndSavingUtils
U.new_blank_map(False)
eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-40, yaw=35))
eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600))
boden = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(ABST * len(NAMEN) / 2, 0, 0))
boden.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
boden.set_actor_scale3d(unreal.Vector(ABST * (len(NAMEN) + 2) / 100, 400, 1))
plan, masse = [], {}
for i, (n, gruppe) in enumerate(NAMEN.items()):
    if n not in PFAD:
        continue
    x = i * ABST
    obj = unreal.load_asset(PFAD[n])
    if n.startswith("BP_"):
        f = eas.spawn_actor_from_class(obj.generated_class(), unreal.Vector(x, 0, 0))
    else:
        f = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, 0, 0))
        f.static_mesh_component.set_static_mesh(obj)
    o, e = f.get_actor_bounds(False)
    f.set_actor_location(unreal.Vector(x, 0, o.z * -1 + e.z), False, False)
    o, e = f.get_actor_bounds(False)
    dreiecke = sum(k.static_mesh.get_num_triangles(0) for k in f.get_components_by_class(unreal.StaticMeshComponent) if k.static_mesh)
    masse[n] = {"gruppe": gruppe, "masse_m": [round(e.x * 2 / 100, 2), round(e.y * 2 / 100, 2), round(e.z * 2 / 100, 2)], "dreiecke": dreiecke, "pfad": PFAD[n]}
    s = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(o.x + e.x + 150, o.y, 90))
    s.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cylinder"))
    s.set_actor_scale3d(unreal.Vector(0.5, 0.5, 1.8))
    d = max(max(e.x, e.y, e.z) * 2 * (1.25 if gruppe == "stall" else 1.3), 450.0)
    for seite, yaw in (("a", -40.0), ("b", 140.0)):
        r = math.radians(yaw)
        ziel = unreal.Vector(o.x, o.y, e.z * 0.8)
        pk = unreal.Vector(o.x + d * math.cos(r), o.y + d * math.sin(r), ziel.z + d * 0.28)
        v = ziel - pk
        plan.append((f"town_{n}_{seite}", pk, unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))))
json.dump(masse, open(unreal.Paths.project_saved_dir() + "town_vergleich.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
st = {"t": 0.0, "i": -1, "p": "n"}


def takt(dt):
    st["t"] += dt
    if st["p"] == "n":
        st["i"] += 1
        if st["i"] >= len(plan):
            unreal.unregister_slate_post_tick_callback(builtins._ash_town)
            unreal.log_warning("ASH-TOWN Bilder fertig")
            return
        ues.set_level_viewport_camera_info(plan[st["i"]][1], plan[st["i"]][2])
        st["p"], st["t"] = "b", 0.0
    elif st["p"] == "b" and st["t"] > (12.0 if st["i"] == 0 else 3.0):   # beim ersten Bild Materialien übersetzen lassen
        unreal.AutomationLibrary.take_high_res_screenshot(1600, 1056, plan[st["i"]][0] + ".png")
        st["p"], st["t"] = "w", 0.0
    elif st["p"] == "w" and st["t"] > 0.8:
        st["p"] = "n"


builtins._ash_town = unreal.register_slate_post_tick_callback(takt)
print("ASH-TOWN gestartet", len(plan), masse)
