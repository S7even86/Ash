# ED49: Wird AshZuletzt im Spiel gesetzt und von selbst in die Welt-Datei geschrieben? PIE auf der geladenen Karte, nichts speichern. Ausgabe ED49-ZULETZT.
import json
import subprocess
import time
import unreal

TAG = "ED49-ZULETZT"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft schon")
st = {"t": 0.0, "n": 0}


def tick(dt):
    try:
        st["t"] += dt
        ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)]
        if not ws:
            return
        w = ws[-1]
        gm = unreal.GameplayStatics.get_game_mode(w)
        if gm is None:
            return
        if st["t"] > st["n"] * 5 + 5 and st["n"] < 4:
            st["n"] += 1
            sv = gm.call_method("BPI_ServerSaveSystem_GetServerSave")
            z = None if sv is None else sv.get_editor_property("AshZuletzt")
            nm = unreal.GameplayStatics.get_game_instance(w).call_method("BPI_GameInstance_GetServerSaveName")
            print(f"{TAG} t={st['t']:.1f} jetzt={int(time.time())} Speicherobjekt={sv.get_name() if sv else None} AshZuletzt={z} Slot={nm} GM={gm.get_class().get_name()}")
        if st["n"] >= 4:
            print(f"{TAG} PASSED")
            unreal.unregister_slate_post_tick_callback(h)
            les.editor_request_end_play()
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} FAILED: {e}")
        unreal.unregister_slate_post_tick_callback(h)
        les.editor_request_end_play()


h = unreal.register_slate_post_tick_callback(tick)
r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 0}}))
print(f"{TAG} gestartet {str(r.error) or 'ok'}")
