# 01.11.: Schmiede-Stationen auf V2 müssen im Spiel ein sichtbares Modell haben. Macht ein Kontrollbild.
# Aufruf: bash Tools/run_check.sh Tools/check_stationen_sichtbar.py ASH-STATIONSICHT   (L_AshTests_V2 offen, kein Play)
import unreal

TAG = "ASH-STATIONSICHT"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(TAG + ": Play läuft")
NAMEN = ["Ash_Test_WB_Schleifstein", "Ash_Test_WB_Schmelzofen", "Ash_Test_WB_Amboss", "Ash_Test_WB_Blasebalg", "Ash_Test_WB_Loeschtrog"]
fehler = []
st = {"warte": 0.0, "i": 0, "t": 0.0}


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def akteur(n):
    return next(a for a in unreal.GameplayStatics.get_all_actors_of_class(welt(), unreal.Actor) if a.get_actor_label() == n)


def pruefen():
    for n in NAMEN:
        a = akteur(n)
        sm = a.get_components_by_class(unreal.StaticMeshComponent)
        sk = a.get_components_by_class(unreal.SkeletalMeshComponent)
        sichtbar = any(c.get_editor_property("static_mesh") and c.is_visible() and not c.get_editor_property("hidden_in_game") for c in sm)
        sichtbar = sichtbar or any(c.get_editor_property("skeletal_mesh_asset") and c.is_visible() and not c.get_editor_property("hidden_in_game") for c in sk)
        fx = [(c.get_name(), c.is_active()) for c in a.get_components_by_class(unreal.ParticleSystemComponent)] + [(c.get_name(), c.is_active()) for c in a.get_components_by_class(unreal.NiagaraComponent)]
        print(TAG, "OK" if sichtbar else "FEHLER", n, "Modell sichtbar", sichtbar, "Effekte", fx)
        if not sichtbar:
            fehler.append(n)
    # ganze Karte: Bauteile mit Modell, dessen Standmodell aus ist, ohne sichtbares Skelett
    for a in unreal.GameplayStatics.get_all_actors_of_class(welt(), unreal.Actor):
        sk = a.get_components_by_class(unreal.SkeletalMeshComponent)
        sm = [c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "StaticMesh" and c.get_editor_property("static_mesh")]
        if sm and sk and sm[0].get_editor_property("hidden_in_game") and not any(c.get_editor_property("skeletal_mesh_asset") and not c.get_editor_property("hidden_in_game") for c in sk):
            print(TAG, "FEHLER unsichtbar", a.get_actor_label(), a.get_class().get_name())
            fehler.append(a.get_actor_label())


def hin():
    l = akteur("Ash_Test_WB_Schleifstein").get_actor_location()
    p = unreal.GameplayStatics.get_player_controller(welt(), 0)
    ort = l + unreal.Vector(-350, -250, 170)
    p.get_controlled_pawn().set_actor_location(ort, False, True)
    p.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(ort + unreal.Vector(0, 0, 65), l))


def bild():
    unreal.SystemLibrary.execute_console_command(welt(), "HighResShot 1600x900")


STEPS = [(0.0, pruefen), (0.5, hin), (5.0, bild), (8.0, None)]


def takt(dt):
    try:
        if st["i"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(h)
                print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({len(fehler)} Fehler)")
            return
        w = unreal.EditorLevelLibrary.get_pie_worlds(False)
        if not w or not unreal.GameplayStatics.get_player_pawn(w[0], 0) or st["warte"] < 10.0:
            st["warte"] += dt if w else 0.0
            return
        st["t"] += dt
        t_, fn = STEPS[st["i"]]
        if st["t"] < t_:
            return
        st["i"] += 1
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        fehler.append(str(e))
        print(f"{TAG} FEHLER Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(takt)
print(TAG, "gestartet")
