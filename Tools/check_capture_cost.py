"""Was kosten die Szenenkameras (SceneCapture2D) im Brushify-Tal? (05.10. nachts, Aufgabe 5: CSV-Profil zeigte 2 Kameras, die jedes
Bild mitrendern.) Play, 1 Spieler am Start, klares Wetter 13 Uhr: 8 s Bildrate messen, Kameras auflisten (Besitzer, Modus, Größe),
alle anhalten (Deactivate, nur in der Spielwelt), 8 s messen. Ergebnis im Log.
Aufruf: Tools/run_check.sh "Tools/check_capture_cost.py" ASH-CAPCOST   (Tal offen, kein Play)"""
import unreal

TAG = "ASH-CAPCOST"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
MGR = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
st = {"t": 0.0, "i": 0, "frames": 0, "ft": 0.0, "measure": False, "res": {}}
h = None


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def captures():
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        for c in a.get_components_by_class(unreal.SceneCaptureComponent2D):
            out.append((a, c))
    return out


def setup():
    m = unreal.GameplayStatics.get_all_actors_of_class(world(), MGR)[0]
    t = unreal.GameplayTag()
    t.import_text('(TagName="Ash.Weather.Clear")')
    m.call_method("SetWeather", (t,))
    m.call_method("SetTimeOfDay", (13.0,))


def meas(on):
    def f():
        st["measure"], st["frames"], st["ft"] = on, 0, 0.0
    return f


def stop(name):
    def f():
        st["measure"] = False
        st["res"][name] = st["frames"] / max(st["ft"], 0.001)
        print(f"{TAG} {name}: {st['res'][name]:.1f} fps")
    return f


def list_and_disable():
    for a, c in captures():
        rt = c.get_editor_property("texture_target")
        print(f"{TAG} Kamera {a.get_class().get_name()}.{c.get_name()}: jedes Bild {c.get_editor_property('capture_every_frame')}, "
              f"Modus {c.get_editor_property('primitive_render_mode')}, nur-Liste {len(c.get_editor_property('show_only_actors'))} Actors, "
              f"Ziel {rt.get_name() if rt else None} {rt.size_x if rt else ''}x{rt.size_y if rt else ''}, aktiv {c.is_active()}")
        c.deactivate()


STEPS = [(6.0, setup), (20.0, meas(True)), (28.0, stop("mit Kameras")), (28.1, list_and_disable), (31.0, meas(True)),
         (39.0, stop("ohne Kameras")), (39.5, None)]


def tick(dt):
    try:
        _tick(dt)
    except Exception as e:
        unreal.unregister_slate_post_tick_callback(h)
        print(f"{TAG} FAILED Ausnahme {e!r}")
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def _tick(dt):
    st["t"] += dt
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: ein Editor im Hintergrund läuft mit 3–15 Bildern/s, die Slate-Zeit misst
    # dann zu kurz); vor dem Play zählt weiter die Slate-Zeit, ein Setzen von st["t"] von außen verankert neu
    _pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if _pw:
        _gt = unreal.GameplayStatics.get_time_seconds(_pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or _gt < st.get("_gt_prev", _gt):
            st["_gt0"] = _gt - (st["t"] - dt)
        st["t"] = _gt - st["_gt0"]
        st["_gt_last"] = st["t"]; st["_gt_prev"] = _gt
    if st["measure"]:
        st["frames"] += 1
        st["ft"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} PASSED {st['res']}")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    fn() if fn else les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
