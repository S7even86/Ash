"""Rueckkehr-Pruefung Teil A (Aufgabe 5/6 Nachtrag): Welt-Eintrag mit Respawn Point (Bett) setzen und per Sicherung als Datei ablegen."""
import unreal, os
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
def w0():
    return [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)][0]
def schritt(dt):
    st["t"] += dt
    if st["i"] == 0 and st["t"] > 20.0:
        w = w0()
        gm = unreal.GameplayStatics.get_game_mode(w)
        srv = gm.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer_C"))
        p = unreal.GameplayStatics.get_player_pawn(w, 0).get_actor_location()
        print("PROBE Start", p)
        ds = unreal.GameplayStatics.load_game_from_slot("DefaultServerSave", 0)
        e = [v for k, v in ds.get_editor_property("Players Save").items()][0].copy()
        bett = unreal.Vector(p.x + 400.0, p.y, p.z + 20.0)
        e.set_editor_property("Respawn Point", bett)
        gm.call_method("BPI_ServerSaveSystem_SetPlayerSave", ("demo", e))
        print("PROBE Bett", bett, "Suffix", srv.call_method("SicherungAnlegen", ("",)))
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
