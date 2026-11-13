"""Bilder der Bauteil-Sichtungskarte L_Sichtung_14_Bauteile (Kapitel Bauen 27.10.): ein Bild je Form aus bauteile_formen.json
(Tools/build_bauteile_sichtung.py formen), Kamera schräg von vorn-rechts und oben.
Editor-Viewport + HighResShot 1280x720 im Takt (wie sichtung_kleidung_bilder.py; SceneCapture2D lieferte 19.10. schwarze Bilder).
Bilder: J:/Lager/AshLager_Environment/Saved/Screenshots/WindowsEditor/bt_<nr>.png
Aufruf im offenen Lager (kein Play, Editor vorn): python Tools/ue_remote.py "G:/Game/Tools/sichtung_bauteile_bilder.py" --project AshLager"""
import builtins
import json
import math

import unreal

MAP = "/Game/Sichtung/L_Sichtung_14_Bauteile"
FORMEN = "J:/Lager/AshLager_Environment/Saved/bauteile_formen.json"
TAKT, NEIGUNG, DREHUNG = 1.0, 30.0, 35.0   # Blick von +y, um DREHUNG Grad nach +x geschwenkt, NEIGUNG Grad von oben
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = ues.get_editor_world()
if not world or not world.get_path_name().startswith(MAP):
    if not les.load_level(MAP):
        raise RuntimeError(f"ASH-BILD {MAP} nicht geladen")
nach_nr = {}
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.StaticMeshActor) and a.get_actor_label()[:3].isdigit():
        nach_nr[int(a.get_actor_label()[:3])] = a


def blick(pos, ziel):
    v = ziel - pos
    return unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))


plan = []
for e in json.load(open(FORMEN, encoding="utf-8")):
    a = nach_nr.get(e["nr"])
    if not a:
        unreal.log_warning(f"ASH-BILD Nr. {e['nr']} {e['name']} fehlt auf der Karte")
        continue
    c, ext = a.get_actor_bounds(False)
    dist = max(ext.length(), 60.0) / math.sin(math.radians(29)) * 1.05   # Hüllkugel passt in die Bildhöhe (16:9 bei 90° waagerecht = 58° senkrecht)
    n, d = math.radians(NEIGUNG), math.radians(DREHUNG)
    pos = c + unreal.Vector(dist * math.cos(n) * math.sin(d), dist * math.cos(n) * math.cos(d), dist * math.sin(n))
    plan.append((f"bt_{e['nr']:03d}", pos, blick(pos, c)))

alt = getattr(builtins, "_ash_bauteile_bilder", None)
if alt:
    unreal.unregister_slate_post_tick_callback(alt)
st = {"t": 0.0, "i": -1, "phase": "naechster"}


def takt(dt):
    st["t"] += dt
    if st["phase"] == "naechster":
        st["i"] += 1
        if st["i"] >= len(plan):
            unreal.unregister_slate_post_tick_callback(builtins._ash_bauteile_bilder)
            builtins._ash_bauteile_bilder = None
            unreal.log_warning(f"ASH-BILD fertig: {len(plan)} Bilder -> Saved/Screenshots/WindowsEditor")
            return
        name, pos, rot = plan[st["i"]]
        ues.set_level_viewport_camera_info(pos, rot)
        st["phase"], st["t"] = "bild", 0.0
    elif st["phase"] == "bild" and st["t"] > TAKT:
        unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, plan[st["i"]][0] + ".png")
        st["phase"], st["t"] = "pause", 0.0
    elif st["phase"] == "pause" and st["t"] > 0.4:
        st["phase"] = "naechster"


builtins._ash_bauteile_bilder = unreal.register_slate_post_tick_callback(takt)
print(f"ASH-BILD gestartet: {len(plan)} Bilder")
