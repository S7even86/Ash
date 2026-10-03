# Prüfung Paket 7b Banditen (Plan docs/superpowers/plans/2026-10-03-paket7b-banditen.md). Wächst mit den Tasks.
# Aufruf: Tools/run_check.sh Tools/check_bandits.py ASH-BANDITCHECK   (Editor offen, kein Play)
# Teil „KI läuft“ (Task 1): Testpuppe A bekommt ihren ESRPG-KI-Controller, der Spieler trifft sie aus 4 m → sie läuft auf
#   ihn zu (braucht ein Navigationsnetz auf der Testkarte).
import unreal

TAG = "ASH-BANDITCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)
st = {"t": 0.0, "i": 0, "errs": []}
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
DMG_LIB = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_DamageSystemLibrary").generated_class()
MELEE_TYPE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee").generated_class()
TEST_SPOT = unreal.Vector(400.0, -1300.0, 100.0)


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def host():
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], PC) if p.is_locally_controlled()][0]


def dummy(label):
    return [a for a in unreal.GameplayStatics.get_all_actors_with_tag(worlds()[0], "AshKampfPuppe") if a.get_actor_label() == label][0]


def bpl(name, *args):
    lib = unreal.get_default_object(DMG_LIB)
    w = worlds()[0]
    try:
        return lib.call_method(name, args + (w,))
    except TypeError:
        return lib.call_method(name, (w,) + args)


def hit(victim, causer, dmg=10.0):
    data = bpl("MakeCommonDamageData", dmg, MELEE_TYPE, False)
    data = data[-1] if isinstance(data, tuple) else data
    bpl("ApplyAdvancedPointDamage", victim, data, causer.get_actor_location(), unreal.HitResult(), causer.get_controller(), causer)


# ---------- KI läuft (Task 1) ----------
def k_start():
    hst = host()
    hst.set_actor_location(TEST_SPOT, False, False)
    a = dummy("Kampf_Puppe_A")
    a.spawn_default_controller()
    st["d0"] = (a.get_actor_location() - hst.get_actor_location()).length()


def k_hit():
    hit(dummy("Kampf_Puppe_A"), host())


def k_check():
    a, hst = dummy("Kampf_Puppe_A"), host()
    d = (a.get_actor_location() - hst.get_actor_location()).length()
    print(f"{TAG} KI läuft: Abstand Puppe–Spieler {st['d0']:.0f} → {d:.0f} cm (3 s nach dem Treffer)")
    if st["d0"] - d < 100.0:
        err(f"KI bewegt sich nicht auf den Spieler zu (Abstand {st['d0']:.0f} → {d:.0f}; Navigationsnetz?)")


STEPS = [(4.0, k_start), (4.5, k_hit), (7.5, k_check), (8.0, None)]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
