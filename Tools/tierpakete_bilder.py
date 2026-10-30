# Vergleichsbilder ausgewählter Tiere von L_Sichtung_18_Tiere (S7even 30.10., Prüfung der Tier-Pakete): Editor-Ansicht + HighResShot je Nummer.
# Bilder: G:/AshLager/AshLager/Saved/Screenshots/WindowsEditor/tier_T<nr>.png. Aufruf im offenen Lager, Karte offen, kein Play.
import builtins
import math
import unreal

NR = [1,2,3,4,5,6,7,8,9,10,13,18,19,21,24,25,26,33,34,35,36,40,42,43,44,46,50,54,55,57,58,59,61,63,64,68,69,76,77,78,79,90,91,92,112,113,114,123]
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if not ues.get_editor_world().get_path_name().startswith("/Game/Sichtung/L_Sichtung_18_Tiere"):
    raise RuntimeError("ASH-BILD falsche Karte")
akt = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
plan = []
for n in NR:
    a = akt.get(f"Karte_T{n:04d}")
    if not a:
        continue
    o, e = a.get_actor_bounds(False)
    d = max(e.x, e.y, e.z, 40.0) * 2.0
    pos = unreal.Vector(o.x - d * 0.55, o.y - d, o.z + d * 0.3)   # Tiere schauen nach -y: Kamera schräg von vorn
    v = o - pos
    plan.append((f"tier_T{n}", pos, unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))))
st = {"t": 0.0, "i": -1, "p": "n"}


def takt(dt):
    st["t"] += dt
    if st["p"] == "n":
        st["i"] += 1
        if st["i"] >= len(plan):
            unreal.unregister_slate_post_tick_callback(builtins._ash_tier_bilder)
            unreal.log_warning("ASH-BILD fertig")
            return
        ues.set_level_viewport_camera_info(plan[st["i"]][1], plan[st["i"]][2])
        st["p"], st["t"] = "b", 0.0
    elif st["p"] == "b" and st["t"] > 1.5:
        unreal.AutomationLibrary.take_high_res_screenshot(1000, 700, plan[st["i"]][0] + ".png")
        st["p"], st["t"] = "w", 0.0
    elif st["p"] == "w" and st["t"] > 0.6:
        st["p"] = "n"


builtins._ash_tier_bilder = unreal.register_slate_post_tick_callback(takt)
print("ASH-BILD gestartet", len(plan))
