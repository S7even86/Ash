# Vergleichsbilder ausgewählter Tiere von L_Sichtung_18_Tiere (S7even 30.10., Prüfung der Tier-Pakete): Editor-Ansicht + HighResShot je Nummer.
# Bilder: G:/AshLager/AshLager/Saved/Screenshots/WindowsEditor/tier_T<nr>.png. Aufruf im offenen Lager, Karte offen, kein Play.
import builtins
import math
import unreal

import json
NR = json.load(open("G:/AshLager/AshLager/Saved/tier_abnahme_nummern.json"))
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not ues.get_editor_world().get_path_name().startswith("/Game/Sichtung/L_Sichtung_18_Tiere"):
    U = unreal.EditorLoadingAndSavingUtils
    if les.is_in_play_in_editor() or U.get_dirty_map_packages() or U.get_dirty_content_packages():
        raise RuntimeError("ASH-BILD Play oder ungespeichert")
    les.load_level("/Game/Sichtung/L_Sichtung_18_Tiere")
schilder = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.TextRenderActor)]
for a in schilder:   # nur für die Aufnahme ausblenden, wird nicht gespeichert
    a.set_is_temporarily_hidden_in_editor(True)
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
            for a in schilder:
                a.set_is_temporarily_hidden_in_editor(False)
            unreal.log_warning("ASH-BILD fertig")
            return
        ues.set_level_viewport_camera_info(plan[st["i"]][1], plan[st["i"]][2])
        st["p"], st["t"] = "b", 0.0
    elif st["p"] == "b" and st["t"] > 2.0:
        unreal.AutomationLibrary.take_high_res_screenshot(1000, 700, plan[st["i"]][0] + ".png")
        st["p"], st["t"] = "w", 0.0
    elif st["p"] == "w" and st["t"] > 0.6:
        st["p"] = "n"


builtins._ash_tier_bilder = unreal.register_slate_post_tick_callback(takt)
print("ASH-BILD gestartet", len(plan))
