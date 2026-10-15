"""Bilder von Treffer-Effekten der Vergleichskarte (L_Sichtung_6_TrefferFX) für die Auswahl: Simulieren starten, je Nummer
Kamera seitlich davor, Effekt auslösen, nach WARTE s ein Bild (Saved/Screenshots/…/tfx_T<n>.png), danach Simulieren beenden.
Aufruf (Lager, Karte offen, kein Play): ue_remote.py "G:/Game/Tools/sichtung_fx_bilder.py 1,55,56,…" --project AshLager"""
import builtins
import json
import sys
import unreal

WARTE = (0.12, 0.45)   # zwei Bilder: kurz nach dem Auslösen und später
nummern = [int(x) for x in sys.argv[1].split(",")]
index = json.load(open(unreal.Paths.project_saved_dir() + "sichtung_treffer_fx.json", encoding="utf-8"))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
st = {"t": 0.0, "i": -1, "phase": "start", "orte": {}}
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.get_actor_label().startswith("FX_T"):
        st["orte"][int(a.get_actor_label()[4:])] = a.get_actor_location()
alt = getattr(builtins, "_ash_fx_takt", None)   # Wiederhol-Takt würde dazwischenfunken
if alt:
    unreal.unregister_slate_post_tick_callback(alt)
    builtins._ash_fx_takt = None


def pie_akteur(n):
    for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
            if a.get_actor_label() == f"FX_T{n:03d}":
                return a
    return None


def takt(dt):
    st["t"] += dt
    if st["phase"] == "start":
        les.editor_play_simulate()
        st["phase"], st["t"] = "warten", 0.0
    elif st["phase"] == "warten" and st["t"] > 2.0:
        st["phase"], st["t"] = "naechster", 0.0
    elif st["phase"] == "naechster":
        st["i"] += 1
        if st["i"] >= len(nummern):
            les.editor_request_end_play()
            unreal.unregister_slate_post_tick_callback(builtins._ash_fx_bilder)
            print("ASH-TFXBILD fertig", len(nummern))
            return
        n = nummern[st["i"]]
        o = st["orte"].get(n)
        if o is None:
            return
        ues.set_level_viewport_camera_info(o + unreal.Vector(-190, -110, 85), unreal.Rotator(roll=0, pitch=-14, yaw=30))
        a = pie_akteur(n)
        for c in (a.get_components_by_class(unreal.FXSystemComponent) if a else []):
            c.activate(True)
        st["phase"], st["t"] = "bild", 0.0
    elif st["phase"] == "bild" and st["t"] > WARTE[0]:
        unreal.AutomationLibrary.take_high_res_screenshot(640, 360, f"tfx_T{nummern[st['i']]}_a.png")
        st["phase"] = "bild2"
    elif st["phase"] == "bild2" and st["t"] > WARTE[1]:
        unreal.AutomationLibrary.take_high_res_screenshot(640, 360, f"tfx_T{nummern[st['i']]}_b.png")
        st["phase"], st["t"] = "pause", 0.0
    elif st["phase"] == "pause" and st["t"] > 0.3:
        st["phase"] = "naechster"


builtins._ash_fx_bilder = unreal.register_slate_post_tick_callback(takt)
print("ASH-TFXBILD gestartet", len(nummern))
