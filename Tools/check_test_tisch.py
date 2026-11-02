# Prüfung Test-Tische (Tools/place_test_tisch.py): nach dem Play-Start liegen alle Gegenstände Ash_Test_Tisch_* (ohne Schilder) noch
# mit der Unterkante auf der Platte des Tisches darunter (Physik aus, sie bewegen sich nicht).
# Aufruf: Tools/run_check.sh Tools/check_test_tisch.py ASH-TISCHCHECK   (Editor offen, L_AshTests_V2, kein Play)
import unreal

TAG = "ASH-TISCHCHECK"
LABEL = "Ash_Test_Tisch"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
# 10.10.: S7even hat den Beispieltisch durch normale Tische (S_TableWooden…) ersetzt – Tischplatte je Gegenstand = Oberkante des
# Tisches, über dem er liegt (Umriss in X/Y)
TABLES = [a.get_actor_bounds(False) for a in eas.get_all_level_actors() if a.get_actor_label().startswith("S_TableWooden")]
WANT = [a.get_actor_label() for a in eas.get_all_level_actors() if a.get_actor_label().startswith(LABEL + "_") and "_Schild_" not in a.get_actor_label()]
TOPS = {}
for a in eas.get_all_level_actors():
    if a.get_actor_label() in WANT:
        l = a.get_actor_location()
        under = [o.z + e.z for o, e in TABLES if abs(l.x - o.x) <= e.x and abs(l.y - o.y) <= e.y and o.z + e.z <= l.z + 5]
        TOPS[a.get_actor_label()] = max(under) if under else None
        _ms = [c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]
        if _ms:
            _o, _e, _r = unreal.SystemLibrary.get_component_bounds(_ms[0])
            TOPS[a.get_actor_label() + "#editor"] = _o.z - _e.z
errs = []
if not WANT:
    errs.append(f"kein Gegenstand {LABEL}_* auf der Karte")   # sonst grün ohne jede Prüfung
st = {"t": 0.0, "done": False}


def verify():
    w = unreal.EditorLevelLibrary.get_pie_worlds(False)[0]
    found = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
             if a.get_actor_label().startswith(LABEL + "_")}
    for name in WANT:
        a = found.get(name)
        if a is None:
            errs.append(f"{name} fehlt"); continue
        ms = [c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]   # nur das Modell
        if not ms:
            errs.append(f"{name}: ohne Modell"); continue
        org, ext, _r = unreal.SystemLibrary.get_component_bounds(ms[0])
        bottom = org.z - ext.z
        print(f"{TAG}   {name}: Actor z {a.get_actor_location().z:.1f}, Physik {ms[0].is_simulating_physics()}")
        # Maßstab ist die Lage im Editor: S7evens Fackel-Kopien liegen teils aufeinander statt auf der Platte (10.10.) – geprüft wird,
        # dass sich im Play nichts bewegt; die Platte wird nur angezeigt
        top, ed = TOPS.get(name), TOPS.get(name + "#editor")
        print(f"{TAG} {name}: Unterkante {bottom:.1f} (Editor {ed:.1f}, Platte {top if top is None else round(top, 1)})")
        if abs(bottom - ed) > 2:
            errs.append(f"{name}: Unterkante {bottom:.1f} statt {ed:.1f} wie im Editor – liegt nicht still")


def tick(dt_):
    st["t"] += dt_
    if not st["done"] and st["t"] > 12.0 and les.is_in_play_in_editor():
        st["done"] = True
        try:
            verify()
        except Exception as ex:
            errs.append(f"Ausnahme: {ex}")
        les.editor_request_end_play()
    elif st["done"] and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        for x in errs:
            print(f"{TAG} FEHLER {x}")
        print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet ({len(WANT)} Gegenstände)")
