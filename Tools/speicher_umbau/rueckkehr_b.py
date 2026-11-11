"""Rueckkehr-Pruefung Teil B: Welt-Datei mit Bett aus Teil A, Schalter an. Erwartet: Figur steht nach dem Laden am Bett (Respawn Point)."""
import unreal, os
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
SOLL = [float(x) for x in open("G:/Game/Tools/speicher_umbau/rueckkehr_soll.txt").read().split()]
def w0():
    return [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)][0]
def schritt(dt):
    st["t"] += dt
    if st["i"] == 0 and st["t"] > 25.0:
        gm = unreal.GameplayStatics.get_game_mode(w0())
        sv = gm.call_method("BPI_ServerSaveSystem_GetServerSave")
        e = [v for k, v in sv.get_editor_property("Players Save").items() if str(k) == "demo"][0]
        rp = e.get_editor_property("Respawn Point")
        d = ((rp.x - SOLL[0]) ** 2 + (rp.y - SOLL[1]) ** 2) ** 0.5
        print("PROBE Respawn Point im Welt-Eintrag", rp, "Bett", SOLL, "Abstand xy", d)
        print("PROBE", "OK " if d < 1 else "FEHL", "Bett (Respawn Point) nach dem Eintragen im Welt-Eintrag")
        les.editor_request_end_play(); st["i"] = 1
    elif st["i"] == 1 and not les.is_in_play_in_editor():
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
def takt(dt):
    try: schritt(dt)
    except Exception as e:
        import traceback
        print("PROBE FEHLER", e, traceback.format_exc())
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor(): les.editor_request_end_play()
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
h = unreal.register_slate_post_tick_callback(takt)
cdo.set_editor_property("AshCharakterDateiAn", True, unreal.PropertyAccessChangeNotifyMode.NEVER)
les.load_level("/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
