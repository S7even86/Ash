# AshLager: Wolf-Vergleich (S7even 30.10.: „mit Bildern und Handkarte“): /Game/Sichtung/L_Sichtung_19_Wolf.
# Vier Wölfe nebeneinander (Spalten), je Handlung eine Reihe. Bilder: Saved/Screenshots/WindowsEditor/wolf_<wolf>_<handlung>.png,
# Auswahl der Clips: Saved/wolf_vergleich.json. Aufruf im offenen Lager: ue_remote.py "G:/Game/Tools/wolf_vergleich.py" --project AshLager --timeout 30
import builtins
import json
import math
import re
import unreal

MAP = "/Game/Sichtung/L_Sichtung_19_Wolf"
idx = json.load(open("G:/AshLager/AshLager/Saved/sichtung_tiere.json", encoding="utf-8"))["index"]
WOELFE = [("animx_ohne_fell", "AnimX ohne Fell", "T25", "/Game/Vendor/AnimX"), ("animx_fell", "AnimX mit Fell", "T24", "/Game/Vendor/AnimX"),
          ("forest", "Forest / Animal Variety (der Wolf in Ash)", "T41", "/Game/Vendor/AnimalVarietyPack"), ("rog", "ROG Creatures", "T33", "/Game/Vendor/ROG_Creatures")]
HANDLUNGEN = [("stehen", "Stehen", r"idle", r"look|add|pose|sit|lie|lying|yaw|stretch"), ("gehen", "Gehen", r"walk", r"_l$|_r$|left|right|_b$|back|_rm|add|turn|sit|-ip"),
              ("rennen", "Rennen", r"run|gallop|sprint", r"jump|_l$|_r$|left|right|_b$|back|_rm|add|turn|start|stop"), ("angriff", "Angriff", r"attack|bite", r"_rm|add|-ip|paw"),
              ("treffer", "Treffer", r"gethit|get_hit|(^|_)hit|hurt|damage", r"_rm|add"), ("tod", "Tod", r"die|death|dead", r"_rm|add|pose")]
ABST_X, ABST_Y = 500.0, 450.0
BLAU = unreal.Color(r=40, g=110, b=255, a=255)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
AR = unreal.AssetRegistryHelpers.get_asset_registry()
U = unreal.EditorLoadingAndSavingUtils
offen = [p.get_name() for p in U.get_dirty_map_packages()] + [p.get_name() for p in U.get_dirty_content_packages()]
if les.is_in_play_in_editor() or offen:
    raise RuntimeError(f"ASH-WOLF Abbruch: Play oder ungespeichert {offen[:8]}")
if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
else:
    les.new_level(MAP)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Karte_"):
        eas.destroy_actor(a)
eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-50, yaw=40)).set_actor_label("Karte_Licht")
eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600)).set_actor_label("Karte_Himmel")
boden = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(800, 1100, 0))
boden.set_actor_label("Karte_Boden")
boden.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
boden.set_actor_scale3d(unreal.Vector(60, 60, 1))


def schild(text, x, y, z, groesse, label):
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=180))
    t.set_actor_label(label)
    t.text_render.set_editor_property("text", text)
    t.text_render.set_editor_property("world_size", groesse)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    t.text_render.set_editor_property("text_render_color", BLAU)


auswahl, plan = {}, []
for s, (wid, wname, tnr, ordner) in enumerate(WOELFE):
    mesh = unreal.load_asset(idx[tnr[1:]]["modell"])
    sk = mesh.get_editor_property("skeleton").get_path_name()
    clips = []
    for a in AR.get_assets_by_path(ordner, recursive=True):
        if str(a.asset_class_path.asset_name) == "AnimSequence":
            c = unreal.load_asset(str(a.package_name) + "." + str(a.asset_name))
            if c and c.get_editor_property("skeleton").get_path_name() == sk and c.get_editor_property("additive_anim_type") == unreal.AdditiveAnimationType.AAT_NONE:
                clips.append(c)
    auswahl[wid] = {"name": wname, "t": tnr, "clips_gesamt": len(clips), "alle": sorted(c.get_name() for c in clips), "handlung": {}}
    x = s * ABST_X
    schild(wname, x, -300, 170, 34.0, f"Karte_Wolf_{wid}")
    for r, (hid, hname, ja, nein) in enumerate(HANDLUNGEN):
        passend = [c for c in clips if re.search(ja, c.get_name().lower()) and not re.search(nein, c.get_name().lower())] or [c for c in clips if re.search(ja, c.get_name().lower())]
        y = r * ABST_Y
        if s == 0:
            schild(hname, -320, y, 60, 60.0, f"Karte_Reihe_{hid}")
        if not passend:
            auswahl[wid]["handlung"][hid] = None
            continue
        c = min(passend, key=lambda k: (len(k.get_name()), k.get_name()))
        auswahl[wid]["handlung"][hid] = {"clip": c.get_name(), "anzahl": len(passend), "sek": round(c.get_play_length(), 2)}
        f = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(x, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=180))
        f.set_actor_label(f"Karte_{wid}_{hid}")
        k = f.skeletal_mesh_component
        k.set_editor_property("skeletal_mesh_asset", mesh)
        k.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        # Standbild aus der Mitte des Clips, bei Tod vom Ende; im Spiel-Modus läuft der Clip in Schleife
        pos = c.get_play_length() * (0.9 if hid == "tod" else 0.45)
        k.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=c, saved_looping=True, saved_playing=True, saved_position=pos, saved_play_rate=1.0))
        k.set_editor_property("cast_shadow", False)
        schild(c.get_name(), x, y - 80, 130, 11.0, f"Karte_{wid}_{hid}_Schild")
        pk = unreal.Vector(x - 130, y - 240, 90)   # Tiere schauen nach -y: Kamera schräg von vorn
        ziel = unreal.Vector(x, y, 50)
        v = ziel - pk
        plan.append((f"wolf_{wid}_{hid}", pk, unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))))
les.save_current_level()
json.dump(auswahl, open("G:/AshLager/AshLager/Saved/wolf_vergleich.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
st = {"t": 0.0, "i": -1, "p": "n"}


def takt(dt):
    st["t"] += dt
    if st["p"] == "n":
        st["i"] += 1
        if st["i"] >= len(plan):
            unreal.unregister_slate_post_tick_callback(builtins._ash_wolf)
            ues.set_level_viewport_camera_info(unreal.Vector(-900, 1100, 700), unreal.Rotator(roll=0, pitch=-25, yaw=0))
            unreal.log_warning("ASH-WOLF Bilder fertig")
            return
        ues.set_level_viewport_camera_info(plan[st["i"]][1], plan[st["i"]][2])
        st["p"], st["t"] = "b", 0.0
    elif st["p"] == "b" and st["t"] > 1.5:
        unreal.AutomationLibrary.take_high_res_screenshot(900, 600, plan[st["i"]][0] + ".png")
        st["p"], st["t"] = "w", 0.0
    elif st["p"] == "w" and st["t"] > 0.6:
        st["p"] = "n"


builtins._ash_wolf = unreal.register_slate_post_tick_callback(takt)
print("ASH-WOLF gestartet", len(plan))
