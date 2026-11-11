# Prüfung Test-Befehl `ke * AshTestBeruf Holz 2` (Tools/add_test_beruf.mjs): im Play (1 Spieler) setzt er den Beruf Holz auf
# Stufe 2 (Erfahrung 100) und die Figur kennt danach das Rezept „Stein-Beil (gut)“ (Character_StoneHatchet_Gut).
# Aufruf: Tools/run_check.sh Tools/check_test_beruf.py ASH-BERUFCHECK   (Editor offen, kein Play)
import unreal

TAG = "ASH-BERUFCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
PROF = unreal.load_asset("/Game/Ash/Systems/Crafting/AC_AshProfessions").generated_class()
errs, st = [], {"t": 0.0, "i": 0}


def pawn_prof():
    w = unreal.EditorLevelLibrary.get_pie_worlds(False)[0]
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    return w, pc, pc.get_controlled_pawn().get_component_by_class(PROF)


def before():
    w, pc, p = pawn_prof()
    print(f"{TAG} vorher Holz-Erfahrung {p.call_method('GetXP', (unreal.Name('Holz'),))}")
    unreal.SystemLibrary.execute_console_command(w, "ke * AshTestBeruf Holz 2", pc)


def after():
    w, pc, p = pawn_prof()
    xp = p.call_method("GetXP", (unreal.Name("Holz"),))
    knows = p.call_method("KnowsRecipe", (unreal.Name("Character_StoneHatchet_Gut"),))
    print(f"{TAG} nachher Holz-Erfahrung {xp}, kennt Stein-Beil (gut): {knows}")
    if abs(float(xp) - 100.0) > 0.1:
        errs.append(f"Erfahrung {xp} statt 100")
    if not knows:
        errs.append("Rezept Stein-Beil (gut) nicht gelernt")


STEPS = [(14.0, before), (17.0, after), (17.5, None)]


def tick(dt_):
    st["t"] += dt_
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            for x in errs:
                print(f"{TAG} FEHLER {x}")
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as ex:
        errs.append(f"Ausnahme: {ex}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
