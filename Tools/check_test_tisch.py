# Prüfung Beispieltisch (Tools/place_test_tisch.py): nach dem Play-Start liegen alle Gegenstände Ash_Test_Tisch_Beispiel_* noch
# mit der Unterkante auf der Tischplatte (Physik aus, sie bewegen sich nicht).
# Aufruf: Tools/run_check.sh Tools/check_test_tisch.py ASH-TISCHCHECK   (Editor offen, L_AshTests, kein Play)
import unreal

TAG = "ASH-TISCHCHECK"
LABEL = "Ash_Test_Tisch_Beispiel"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
table = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == LABEL)
TOP = table.get_actor_location().z + table.static_mesh_component.static_mesh.get_bounding_box().max.z
WANT = [a.get_actor_label() for a in eas.get_all_level_actors() if a.get_actor_label().startswith(LABEL + "_")]
errs = []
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
        print(f"{TAG} {name}: Unterkante {bottom:.1f} (Platte {TOP:.1f})")
        if abs(bottom - TOP) > 2:
            errs.append(f"{name}: Unterkante {bottom:.1f} statt {TOP:.1f}")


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
