"""Kontrollbilder der Kleidungs-Sichtungskarte L_Sichtung_12_Kleidung (neu 27.10.: alle 650+ Teile, sortiert nach Paket/Stück/Material).
Je Teil ein Bild (Kamera schräg von vorn +y, Nummern-Schild mit im Bild), je Vorschlags-Kombination ein Bild, je Paket ein Überblick von oben.
Grundlage: J:/Lager/AshLager_Environment/Saved/kleidung_karte.json (Tools/lager_kleidung_karte.py). Editor-Viewport + HighResShot 1280x720 im Takt.
Bilder: J:/Lager/AshLager_Environment/Saved/Screenshots/WindowsEditor/kl_<nr>.png, kombi_<n>.png, paket_<n>.png.
Aufruf im offenen Lager (kein Play): python Tools/ue_remote.py "G:/Game/Tools/sichtung_kleidung_bilder.py [ab_nr]" --project AshLager
Lehre 19.10.: SceneCapture2D lieferte schwarze Bilder – Editor-Viewport mit Auto-Belichtung ist der sichere Weg; Editor muss vorn sein."""
import builtins
import json
import math
import sys

import unreal

MAP = "/Game/Sichtung/L_Sichtung_12_Kleidung"
INDEX = "J:/Lager/AshLager_Environment/Saved/kleidung_karte.json"
FOV, TAKT, NEIGUNG = 60.0, 1.0, 25.0
AB = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 0
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
if not world or not world.get_path_name().startswith(MAP):
    if not les.load_level(MAP):
        raise RuntimeError(f"ASH-BILD {MAP} nicht geladen")
daten = json.load(open(INDEX, encoding="utf-8"))


def blick(pos, ziel):
    v = ziel - pos
    return unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))


def kamera(cx, cy, zmitte, groesse, extra=1.0):
    dist = (groesse / 2) / math.tan(math.radians(FOV / 2)) * 1.05 * extra   # 27.10.: 1,5 ließ die Teile zu klein
    pos = unreal.Vector(cx, cy + dist * math.cos(math.radians(NEIGUNG)), zmitte + dist * math.sin(math.radians(NEIGUNG)))
    return pos, blick(pos, unreal.Vector(cx, cy, zmitte))


plan = []
for e in daten["teile"]:
    if e["nr"] < AB:
        continue
    h = e["hoehe"]
    groesse = max(e["breite"], h * 1.7, 70.0)   # Bild 16:9 -> Höhe braucht mehr Abstand als Breite
    pos, rot = kamera(e["x"], e["y"], h / 2, groesse)
    plan.append((f"kl_{e['nr']:03d}", pos, rot))
for i, k in enumerate(daten["kombis"], 1):
    pos, rot = kamera(k["x"], k["y"], 95.0, 340.0)
    plan.append((f"kombi_{i:02d}", pos, rot))
plan.append(("kleidung_uebersicht", unreal.Vector(4800, 33000, 90000), unreal.Rotator(roll=0, pitch=-90, yaw=-90)))

alt = getattr(builtins, "_ash_kleidung_bilder", None)
if alt:
    unreal.unregister_slate_post_tick_callback(alt)
st = {"t": 0.0, "i": -1, "phase": "naechster"}


def takt(dt):
    st["t"] += dt
    if st["phase"] == "naechster":
        st["i"] += 1
        if st["i"] >= len(plan):
            unreal.unregister_slate_post_tick_callback(builtins._ash_kleidung_bilder)
            builtins._ash_kleidung_bilder = None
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


builtins._ash_kleidung_bilder = unreal.register_slate_post_tick_callback(takt)
print(f"ASH-BILD gestartet: {len(plan)} Bilder (ab Nr. {AB})")
