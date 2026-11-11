# Tier-Kapitel 31.10.: Kontrollbilder der fertigen Ställe (nur zur Prüfung beim Bau). Bilder Ash/Saved/Screenshots/WindowsEditor/fs_<Teil>_<Seite>.png. Aufruf: ue_remote.py "G:/Game/Tools/stall_foto.py" --project Ash --timeout 60
import builtins, json, math, unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
U = unreal.EditorLoadingAndSavingUtils
U.new_blank_map(False)
eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-40, yaw=35)); eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600))
g = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -3)); g.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane")); g.set_actor_scale3d(unreal.Vector(800, 300, 1))
B = json.load(open("G:/Game/Tools/stall_beweglich.json", encoding="utf-8")); plan = []
for i, t in enumerate(("holz",)):
    x0 = (i - 0.5) * 6000
    m = unreal.load_asset(f"/Game/Ash/Systems/Farming/Stall/SM_AshStall_{t.capitalize()}")
    if not m: continue
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x0, 0, 0)); a.static_mesh_component.set_static_mesh(m)
    for b in B.get(t, []):
        f = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x0 + b["ort"][0], b["ort"][1], b["ort"][2]), unreal.Rotator(roll=0, pitch=0, yaw=b["zu"])); f.static_mesh_component.set_static_mesh(unreal.load_asset(b["netz"]))
    for s, yaw in (("vorn", 60), ("hinten", 240), ("seite", -30), ("oben", 140)):
        r = math.radians(yaw); d = 1500; h = 500 if s != "oben" else 1500
        pk = unreal.Vector(x0 + d * math.cos(r), d * math.sin(r), h); z = unreal.Vector(x0, 0, 300); v = z - pk
        plan.append((f"fs_{t}_{s}", pk, unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))))
st = {"t": 0.0, "i": -1, "p": "n"}
def takt(dt):
    st["t"] += dt
    if st["p"] == "n":
        st["i"] += 1
        if st["i"] >= len(plan):
            unreal.unregister_slate_post_tick_callback(builtins._ash_fs); les.load_level("/Game/Ash/Dev/Maps/L_AshTests_V2"); unreal.log_warning("ASH-FOTO fertig"); return
        ues.set_level_viewport_camera_info(plan[st["i"]][1], plan[st["i"]][2]); st["p"], st["t"] = "b", 0.0
    elif st["p"] == "b" and st["t"] > (10.0 if st["i"] == 0 else 2.5):
        unreal.AutomationLibrary.take_high_res_screenshot(1000, 660, plan[st["i"]][0] + ".png"); st["p"], st["t"] = "w", 0.0
    elif st["p"] == "w" and st["t"] > 0.6: st["p"] = "n"
builtins._ash_fs = unreal.register_slate_post_tick_callback(takt)
print("ASH-FOTO", len(plan))
