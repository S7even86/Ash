# Alchemiestation 02.11.: Kontrollbilder des verschmolzenen Tischs SM_AshAlchemyTable_001, hoch über der offenen Karte (kein Kartenwechsel).
# Bilder Ash/Saved/Screenshots/WindowsEditor/fa_<Seite>.png. Aufruf: ue_remote.py "G:/Game/Tools/alchemytable_foto.py" --timeout 60
import builtins, math, unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-FOTO: Play läuft")
Z = unreal.Vector(0, 0, 20000)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("AshFotoAlchemie"):
        eas.destroy_actor(a)
hilfe = []
g = eas.spawn_actor_from_class(unreal.StaticMeshActor, Z - unreal.Vector(0, 0, 1)); g.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane")); g.set_actor_scale3d(unreal.Vector(20, 20, 1)); hilfe.append(g)
t = eas.spawn_actor_from_class(unreal.StaticMeshActor, Z); t.static_mesh_component.set_static_mesh(unreal.load_asset("/Game/Ash/Items/AlchemyTable/SM_AshAlchemyTable_001")); hilfe.append(t)
for a in hilfe:
    a.set_actor_label("AshFotoAlchemie")
plan = []
for s, yaw, d, h in (("vorn", -90, 330, 180), ("schraeg", -140, 380, 230), ("seite", 180, 330, 170), ("nah", -100, 170, 150)):
    r = math.radians(yaw); pk = Z + unreal.Vector(d * math.cos(r), d * math.sin(r), h); v = Z + unreal.Vector(0, 0, 80) - pk
    plan.append((f"fa_{s}", pk, unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))))
st = {"t": 0.0, "i": -1, "p": "n"}
def takt(dt):
    st["t"] += dt
    if st["p"] == "n":
        st["i"] += 1
        if st["i"] >= len(plan):
            unreal.unregister_slate_post_tick_callback(builtins._ash_fa)
            for a in hilfe:
                eas.destroy_actor(a)
            unreal.log_warning("ASH-FOTO fertig"); return
        ues.set_level_viewport_camera_info(plan[st["i"]][1], plan[st["i"]][2]); st["p"], st["t"] = "b", 0.0
    elif st["p"] == "b" and st["t"] > (8.0 if st["i"] == 0 else 2.5):
        unreal.AutomationLibrary.take_high_res_screenshot(1200, 800, plan[st["i"]][0] + ".png"); st["p"], st["t"] = "w", 0.0
    elif st["p"] == "w" and st["t"] > 0.6: st["p"] = "n"
builtins._ash_fa = unreal.register_slate_post_tick_callback(takt)
print("ASH-FOTO", len(plan))
