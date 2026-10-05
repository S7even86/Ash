"""Wohin geht die Bildzeit im Brushify-Tal? (05.10. nachts, Aufgabe 5) Play, 1 Spieler, klares Wetter 13 Uhr, Spieler am Start,
nach 30 s `csvprofile frames=300` (Unreals CSV-Profiler: je Bild Spiellogik, Zeichen-Thread, Grafikkarte, Statistik je Bereich).
Datei: Ash/Saved/Profiling/CSV/*.csv (neueste). Auswertung: Tools/read_frame_csv.py.
Aufruf: Tools/run_check.sh "Tools/profile_valley_frame.py" ASH-PROFIL   (Tal offen, kein Play)"""
import unreal

TAG = "ASH-PROFIL"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
MGR = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
st = {"t": 0.0, "i": 0}
h = None


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def setup():
    m = unreal.GameplayStatics.get_all_actors_of_class(world(), MGR)[0]
    t = unreal.GameplayTag()
    t.import_text('(TagName="Ash.Weather.Clear")')
    m.call_method("SetWeather", (t,))
    m.call_method("SetTimeOfDay", (13.0,))


def start():
    unreal.SystemLibrary.execute_console_command(world(), "csvprofile frames=300")
    print(f"{TAG} CSV-Profil läuft (300 Bilder)")


STEPS = [(6.0, setup), (30.0, start), (42.0, None)]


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
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} PASSED (fertig)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    fn() if fn else les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
