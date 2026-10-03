# Prüfung Paket 7a Kampf (Plan docs/superpowers/plans/2026-10-04-paket7a-bewegung.md). Wächst mit Task 2–7.
# Aufruf: Tools/run_check.sh Tools/check_combat.py ASH-COMBATCHECK   (Editor offen, kein Play)
# Teil „Daten“ (ohne Play): Kampfwerte am Spieler, ESRPG-Ausdauerwerte am Kind, Testpuppen auf L_AshTests,
#   Schadenszahlen standardmäßig aus (ESRPG-Einstellung ShowFloatingText) und Haken im Spiel-Einstellungsmenü vorhanden.
# Teil „Ausdauer“ (Play, Host): nach einem Verbrauch steigt die Ausdauer 1 s lang nicht, danach wieder.
# Teil „Block“ (Play, Task 3): Treffer über die ESRPG-Schadens-Bibliothek, Angreifer = Testpuppe A. Ohne Block voller Treffer;
#   Block von vorn hält und kostet 10 Ausdauer, von hinten nicht; Parieren im ersten Moment (Puppe zuckt); zu wenig
#   Ausdauer bricht den Block; Treffer ohne Angreifer stürzt nicht ab; Mitspieler pariert auf dem Server.
import unreal

TAG = "ASH-COMBATCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)
st = {"t": 0.0, "i": 0, "errs": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def load_cls(path):
    return unreal.load_asset(path).generated_class() if eal.does_asset_exist(path) else None


PC = load_cls("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
cdo = unreal.get_default_object(PC)
DMG_LIB = load_cls("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_DamageSystemLibrary")
MELEE_TYPE = load_cls("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee")
TEST_SPOT = unreal.Vector(600.0, -1300.0, 100.0)


def prop(obj, name):
    try:
        return obj.get_editor_property(name)
    except Exception:
        err(f"{obj.get_class().get_name()}: Variable {name} fehlt")
        return None


# ---------- Daten ----------
for name, want in (("ParryWindow", 0.2), ("BlockConeDegrees", 120.0), ("BlockStaminaCost", 10.0), ("StaggerSeconds", 1.5)):
    v = prop(cdo, name)
    if v is not None and abs(v - want) > 1e-4:
        err(f"{name} {v}, erwartet {want}")
v = prop(cdo, "AttackEnergyConsumption")
if v is not None and abs(abs(v) - 15.0) > 1e-4:
    err(f"AttackEnergyConsumption {v}, erwartet Betrag 15 (Spec: Angriff 15 Ausdauer)")
v = prop(cdo, "BlockEnergyRestorationTime")
if v is not None and abs(v - 1.0) > 1e-4:
    err(f"BlockEnergyRestorationTime {v}, erwartet 1,0 (Spec: Regeneration pausiert 1 s)")
# Schadenszahlen: ESRPG hat den Haken „Show floating text“ im Spiel-Einstellungsmenü (UI_GameSettings) – nur der Standard
# im Einstellungs-Spielstand muss „aus“ sein (Fragerunde Kampf E1)
gs = unreal.get_default_object(load_cls("/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Settings"))
if prop(gs, "ShowFloatingText"):
    err("ShowFloatingText (BP_GameSave_Settings) standardmäßig an, erwartet aus")
with open("G:/Game/Ash/Content/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_GameSettings.uasset", "rb") as f:
    if b"ShowFloatingTextCheckBox" not in f.read():
        err("Haken für Schadenszahlen im Spiel-Einstellungsmenü nicht gefunden")
world = ues.get_editor_world()
dummies = [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.actor_has_tag("AshKampfPuppe")]
print(f"{TAG} Testpuppen: {[a.get_actor_label() for a in dummies]}")
if len(dummies) != 2:
    err(f"{len(dummies)} Testpuppen auf L_AshTests, erwartet 2 (Tag AshKampfPuppe)")
for a in dummies:
    if a.get_editor_property("auto_possess_ai") != unreal.AutoPossessAI.DISABLED:
        err(f"{a.get_actor_label()}: auto_possess_ai {a.get_editor_property('auto_possess_ai')}, erwartet DISABLED (still, greift nicht an)")


# ---------- Play ----------
def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def host():
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], PC) if p.is_locally_controlled()][0]


def stamina_spend():
    h = host()
    print(f"{TAG} Laufzeit: Energy {h.get_editor_property('Energy'):.1f}, MaxEnergy {h.get_editor_property('MaxEnergy'):.1f}, "
          f"EnergyRegeneration {h.get_editor_property('EnergyRegeneration'):.2f}, BaseEnergyRestoration {h.get_editor_property('BaseEnergyRestoration'):.1f}")
    h.call_method("ChangeEnergy", (-40.0, False))
    st["e0"] = h.get_editor_property("Energy")


def stamina_paused():
    e = host().get_editor_property("Energy")
    print(f"{TAG} Ausdauer nach Verbrauch {st['e0']:.1f}, nach 0,7 s {e:.1f}")
    if e > st["e0"] + 0.01:
        err(f"Ausdauer stieg schon nach 0,7 s ({st['e0']:.1f} → {e:.1f}), erwartet 1 s Pause")


def stamina_back():
    e = host().get_editor_property("Energy")
    print(f"{TAG} Ausdauer nach 2,5 s {e:.1f}")
    if e <= st["e0"] + 0.5:
        err(f"Ausdauer stieg nach 2,5 s nicht ({st['e0']:.1f} → {e:.1f})")


def dummy(w, label):
    return [a for a in unreal.GameplayStatics.get_all_actors_with_tag(w, "AshKampfPuppe") if a.get_actor_label() == label][0]


def bpl(name, *args):
    """BP-Bibliotheksfunktion: versteckter Welt-Parameter steht vorn oder hinten (wie check_lumen_option.py)."""
    lib = unreal.get_default_object(DMG_LIB)
    w = worlds()[0]
    try:
        return lib.call_method(name, args + (w,))
    except TypeError:
        return lib.call_method(name, (w,) + args)


def hit(victim, causer, dmg=30.0):
    data = bpl("MakeCommonDamageData", dmg, MELEE_TYPE, False)
    data = data[-1] if isinstance(data, tuple) else data
    loc = causer.get_actor_location() if causer else victim.get_actor_location()
    bpl("ApplyAdvancedPointDamage", victim, data, loc, unreal.HitResult(), None, causer)


def face(pawn, target, back=False):
    d = target.get_actor_location() - pawn.get_actor_location()
    yaw = unreal.MathLibrary.make_rot_from_x(d).yaw + (180.0 if back else 0.0)
    rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)
    pawn.get_controller().set_control_rotation(rot)
    pawn.set_actor_rotation(rot, False)


def refill(p):
    p.call_method("ChangeHealth", (1000.0, False, None))
    p.call_method("ChangeEnergy", (1000.0, False))


def hp(p):
    return p.get_editor_property("Health")


def en(p):
    return p.get_editor_property("Energy")


def expect_hit(label, before, after, blocked):
    lost = before - after
    print(f"{TAG} Block – {label}: Leben {before:.0f} → {after:.0f}")
    if blocked and lost > 0.5:
        err(f"{label}: Leben −{lost:.0f}, erwartet abgefangen")
    if not blocked and lost < 10.0:
        err(f"{label}: Leben −{lost:.0f}, erwartet voller Treffer")


def b_setup():
    w = worlds()[0]
    hst = host()
    hst.set_actor_location(TEST_SPOT, False, False)
    face(hst, dummy(w, "Kampf_Puppe_A"))
    refill(hst)
    st["hp"] = hp(hst)
    hit(hst, dummy(w, "Kampf_Puppe_A"))
    expect_hit("ohne Block, von vorn", st["hp"], hp(hst), False)
    refill(hst)
    hst.call_method("SetBlockingMode", (True,))


def b_front():
    w, hst = worlds()[0], host()
    print(f"{TAG} Block – IsBlocking {hst.get_editor_property('IsBlocking')}, ShouldBlocking {hst.get_editor_property('ShouldBlocking')}")
    h0, e0 = hp(hst), en(hst)
    hit(hst, dummy(w, "Kampf_Puppe_A"))
    expect_hit("blockend von vorn", h0, hp(hst), True)
    print(f"{TAG} Block – Ausdauer {e0:.0f} → {en(hst):.0f}")
    if abs((e0 - en(hst)) - 10.0) > 0.6:
        err(f"Block von vorn kostete {e0 - en(hst):.1f} Ausdauer, erwartet 10")


def b_back():
    w, hst = worlds()[0], host()
    face(hst, dummy(w, "Kampf_Puppe_A"), back=True)
    h0 = hp(hst)
    hit(hst, dummy(w, "Kampf_Puppe_A"))
    expect_hit("blockend von hinten", h0, hp(hst), False)
    face(hst, dummy(w, "Kampf_Puppe_A"))
    refill(hst)
    hst.call_method("SetBlockingMode", (False,))


def b_parry():
    w, hst = worlds()[0], host()
    a = dummy(w, "Kampf_Puppe_A")
    h0 = hp(hst)
    hst.call_method("SetBlockingMode", (True,))
    hit(hst, a)                                        # gleicher Schritt: innerhalb der 0,2 s
    expect_hit("Parieren (sofort nach Block-Beginn)", h0, hp(hst), True)


def b_parry_check():
    a = dummy(worlds()[0], "Kampf_Puppe_A")
    ai = a.get_editor_property("mesh").get_anim_instance()
    playing = ai.is_any_montage_playing() if ai else False
    print(f"{TAG} Block – Puppe nach Parieren: Montage läuft {playing}")
    if not playing:
        err("Parieren: Puppe zeigt keine Reaktion (keine Montage)")
    host().call_method("SetBlockingMode", (False,))


def b_break_prep():
    host().call_method("SetBlockingMode", (True,))


def b_break():
    w, hst = worlds()[0], host()
    hst.call_method("ChangeEnergy", (-1000.0, False))
    h0 = hp(hst)
    hit(hst, dummy(w, "Kampf_Puppe_A"))
    expect_hit(f"blockend mit {en(hst):.0f} Ausdauer", h0, hp(hst), False)
    refill(hst)
    hst.call_method("SetBlockingMode", (True,))


def b_nocauser():
    hst = host()
    h0 = hp(hst)
    hit(hst, None)
    expect_hit("blockend, Treffer ohne Angreifer", h0, hp(hst), True)
    hst.call_method("SetBlockingMode", (False,))


def b_client():
    w = worlds()[0]
    m = [p for p in unreal.GameplayStatics.get_all_actors_of_class(w, PC) if not p.is_locally_controlled()][0]
    a = dummy(w, "Kampf_Puppe_A")
    fwd = m.get_actor_forward_vector()
    m.set_actor_location(a.get_actor_location() - fwd * 150.0, False, False)   # Puppe genau vor dem Mitspieler
    refill(m)
    h0 = hp(m)
    m.call_method("SetBlockingMode", (True,))
    hit(m, a)
    expect_hit("Mitspieler pariert (Server)", h0, hp(m), True)
    m.call_method("SetBlockingMode", (False,))


STEPS = [(10.0, stamina_spend), (10.7, stamina_paused), (12.5, stamina_back),
         (13.0, b_setup), (14.3, b_front), (14.6, b_back), (15.2, b_parry), (15.3, b_parry_check),
         (15.8, b_break_prep), (17.0, b_break), (18.3, b_nocauser), (18.8, b_client), (19.5, None)]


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


if st["errs"]:
    print(f"{TAG} FAILED ({len(st['errs'])} Fehler)")
else:
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet")
