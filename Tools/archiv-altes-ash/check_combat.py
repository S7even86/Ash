# Prüfung Paket 7a Kampf (Plan docs/superpowers/plans/2026-10-04-paket7a-bewegung.md). Wächst mit Task 2–7.
# Aufruf: Tools/run_check.sh Tools/check_combat.py ASH-COMBATCHECK   (Editor offen, kein Play)
# Teil „Daten“ (ohne Play): Kampfwerte am Spieler, ESRPG-Ausdauerwerte am Kind, Testpuppen auf L_AshTests_V2,
#   Schadenszahlen standardmäßig aus (ESRPG-Einstellung ShowFloatingText) und Haken im Spiel-Einstellungsmenü vorhanden.
# Teil „Ausdauer“ (Play, Host): nach einem Verbrauch steigt die Ausdauer 1 s lang nicht, danach wieder.
# Teil „Block“ (Play, Task 3): Treffer über die ESRPG-Schadens-Bibliothek, Angreifer = Testpuppe A. Ohne Block voller Treffer;
#   Block von vorn hält und kostet 10 Ausdauer, von hinten nicht; Parieren im ersten Moment (Puppe zuckt); zu wenig
#   Ausdauer bricht den Block; Treffer ohne Angreifer stürzt nicht ab; Mitspieler pariert auf dem Server.
# Teil „Lock-on“ (Play, Task 4): Ziel = Puppe A; Kamera dreht zum Ziel zurück; Lebensbalken nur am Ziel; lösen;
#   Ziel stirbt → nächstes (B); zu weit weg → frei; getroffener Gegner zeigt den Balken 5 s.
# Teil „Ausweichen“ (Play, Task 6): Rolle kostet 20 Ausdauer, 0,3 s unverwundbar (Treffer ohne Wirkung), Abklingzeit 0,8 s,
#   ohne Ausdauer keine Rolle (während eines Angriffs: Handtest); Mitspieler rollt über den Server-Befehl; Tod während der Rolle
#   lässt die Figur unverwundbar-tot (bCanBeDamaged bleibt aus).
# Teil „Richtung“ (Play, Task 7): Treffer von vorn/hinten/links/rechts spielen die passende Treffer-Animation (Host).
import json
import unreal

TAG = "ASH-COMBATCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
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
LOCK_SPOT = unreal.Vector(8000.0, -4500.0, 100.0)   # 01.11.: Lock-on auf freier Fläche im Hof Bauen (Reichweite 25 m; im Hof Kampf stehen Banditen im Blickkegel)
LOCKON = load_cls("/Game/Ash/Systems/Combat/AC_AshLockOn")
DODGE = load_cls("/Game/Ash/Systems/Combat/AC_AshDodge")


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
    err(f"{len(dummies)} Testpuppen auf L_AshTests_V2, erwartet 2 (Tag AshKampfPuppe)")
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
    print(f"{TAG} Laufzeit nach Verbrauch: BlockEnergyRestoration {h.get_editor_property('BlockEnergyRestoration')}, BlockEnergyRestorationTime {h.get_editor_property('BlockEnergyRestorationTime')}")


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
    # Review 04.10. (Fund 1): nur Treffer von Figuren sind blockbar – Umgebung (Feuer, Fallen, ohne Angreifer) trifft immer
    w, hst = worlds()[0], host()
    h0 = hp(hst)
    hit(hst, None)
    expect_hit("blockend, Treffer ohne Angreifer", h0, hp(hst), False)
    refill(hst)
    tp = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.TargetPoint) if a.get_actor_label() == "Kampf_Testpunkt"][0]
    face(hst, tp)
    hst.call_method("SetBlockingMode", (True,))
    st["envblock"] = True


def b_env():
    w, hst = worlds()[0], host()
    tp = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.TargetPoint) if a.get_actor_label() == "Kampf_Testpunkt"][0]
    h0, e0 = hp(hst), en(hst)
    hit(hst, tp)
    expect_hit("blockend gegen Umgebung (kein Angreifer-Figur)", h0, hp(hst), False)
    refill(hst)
    face(hst, dummy(w, "Kampf_Puppe_A"))
    hst.call_method("SetBlockingMode", (False,))


def b_spam_on():
    host().call_method("SetBlockingMode", (True,))


def b_spam_off():
    host().call_method("SetBlockingMode", (False,))


def b_spam_hit():
    # Review 04.10. (Fund 2): erneutes Drücken kurz nach dem Loslassen öffnet kein Parier-Fenster (Sperre) – normaler Block
    w, hst = worlds()[0], host()
    hst.call_method("SetBlockingMode", (True,))
    h0, e0 = hp(hst), en(hst)
    hit(hst, dummy(w, "Kampf_Puppe_A"))
    expect_hit("Block-Tippen (0,3 s nach Loslassen)", h0, hp(hst), True)
    print(f"{TAG} Block – Tippen: Ausdauer {e0:.0f} → {en(hst):.0f} (Parieren kostet nichts, Block 10)")
    if abs((e0 - en(hst)) - 10.0) > 0.6:
        err("schnelles Tippen gab wieder ein Parier-Fenster (keine Block-Kosten)")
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


def lockon():
    return host().get_component_by_class(LOCKON)


def bar(a):
    w = a.get_editor_property("StateWidget")
    return bool(w and w.is_visible())


def yaw_err(p, target):
    want = unreal.MathLibrary.make_rot_from_x(target.get_actor_location() - p.get_actor_location()).yaw
    have = p.get_controller().get_control_rotation().yaw
    return abs((have - want + 180.0) % 360.0 - 180.0)


def l_start():
    w, hst = worlds()[0], host()
    if LOCKON is None or lockon() is None:
        err("AC_AshLockOn fehlt am Spieler")
        st["i"] = len(STEPS) - 1
        return
    # Handtest 03.10. „Fixieren ruckelt“: Ziel bewusst NICHT bei Gier 0° (A liegt von hier aus bei 90°) und Neigung −20° –
    # eine Lock-on-Drehung, die von einer leeren Drehung (0, 0, 0) aus rechnet, fällt so auf
    dummy(w, "Kampf_Puppe_A").set_actor_location(LOCK_SPOT + unreal.Vector(0.0, 700.0, 0.0), False, False)
    dummy(w, "Kampf_Puppe_B").set_actor_location(LOCK_SPOT + unreal.Vector(150.0, 900.0, 0.0), False, False)
    hst.set_actor_location(LOCK_SPOT, False, False)
    face(hst, dummy(w, "Kampf_Puppe_A"))
    r = hst.get_controller().get_control_rotation()
    hst.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=-20.0, yaw=r.yaw))


def l_start2():   # 1,2 s später: Das Ziel wird von der Kamera aus gesucht, und die läuft dem 80-m-Sprung mit ihrem Nachlauf hinterher
    w, hst = worlds()[0], host()
    lockon().call_method("ToggleLockOn")
    t = lockon().get_editor_property("LockedTarget")
    print(f"{TAG} Lock-on: Ziel {t.get_actor_label() if t else None}")
    if t != dummy(w, "Kampf_Puppe_A"):
        err(f"Lock-on-Ziel {t.get_actor_label() if t else None}, erwartet Kampf_Puppe_A")
    r = hst.get_controller().get_control_rotation()
    hst.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=r.pitch, yaw=r.yaw + 90.0))


def l_follow():
    w, hst = worlds()[0], host()
    e = yaw_err(hst, dummy(w, "Kampf_Puppe_A"))
    print(f"{TAG} Lock-on: Kamera 1 s nach 90°-Wegdrehen {e:.1f}° neben dem Ziel")
    if e > 10.0:
        err(f"Kamera folgt dem Ziel nicht ({e:.1f}° daneben)")
    pitch = hst.get_controller().get_control_rotation().pitch
    pitch = pitch - 360.0 if pitch > 180.0 else pitch
    print(f"{TAG} Lock-on: Neigung nach 1 s {pitch:.1f}° (vorher −20°, bleibt frei)")
    if abs(pitch + 20.0) > 3.0:
        err(f"Lock-on verstellt die Neigung ({pitch:.1f}°, erwartet −20°)")
    a, b = dummy(w, "Kampf_Puppe_A"), dummy(w, "Kampf_Puppe_B")
    print(f"{TAG} Lock-on: Balken A {bar(a)}, B {bar(b)}")
    if not bar(a) or bar(b):
        err(f"Lebensbalken: A {bar(a)} (erwartet an), B {bar(b)} (erwartet aus)")
    lockon().call_method("ToggleLockOn")
    if lockon().get_editor_property("LockedTarget") is not None:
        err("Lock-on löst sich nicht per Taste")
    hst.set_actor_location(LOCK_SPOT, False, False)   # zurück: von hier liegt B im Blickkegel neben A (für „nächstes Ziel“)
    face(hst, a)
    lockon().call_method("ToggleLockOn")


def l_kill():
    # erst ein Bild später: die Kamera (PlayerCameraManager) muss schon am neuen Platz stehen, sonst sucht das nächste Ziel
    # noch vom alten Blickpunkt aus
    dummy(worlds()[0], "Kampf_Puppe_A").call_method("ChangeHealth", (-10000.0, False, None))   # A stirbt


def l_next():
    w = worlds()[0]
    t = lockon().get_editor_property("LockedTarget")
    print(f"{TAG} Lock-on: nach Tod von A Ziel {t.get_actor_label() if t else None}")
    if t != dummy(w, "Kampf_Puppe_B"):
        err(f"nach Tod des Ziels: {t.get_actor_label() if t else None}, erwartet Kampf_Puppe_B")
    host().set_actor_location(LOCK_SPOT + unreal.Vector(0.0, -2600.0, 50.0), False, False)   # 35 m von B, die Grenze liegt bei 30 m


def l_far():
    t = lockon().get_editor_property("LockedTarget")
    print(f"{TAG} Lock-on: weit weg Ziel {t.get_actor_label() if t else None}")
    if t is not None:
        err("Lock-on hält über 30 m Abstand")
    host().set_actor_location(LOCK_SPOT, False, False)
    b = dummy(worlds()[0], "Kampf_Puppe_B")
    h0 = b.get_editor_property("Health")
    hit(b, host(), 30.0)
    print(f"{TAG} Lock-on: Treffer auf B, Leben {h0:.0f} → {b.get_editor_property('Health'):.0f}")


def l_hitbar():
    b = dummy(worlds()[0], "Kampf_Puppe_B")
    sp = b.get_editor_property("StateWidget").get_editor_property("space")
    print(f"{TAG} Lock-on: B getroffen, Balken {bar(b)}, Darstellung {sp}")
    if sp != unreal.WidgetSpace.SCREEN:   # Handtest 04.10. l4: als Welt-Fläche macht die Belichtung den Balken schwarz
        err(f"Lebensbalken wird in der Welt gezeichnet ({sp}) – erwartet Bildschirm")
    if not bar(b):
        err("getroffener Gegner zeigt keinen Lebensbalken")


def l_hitbar_gone():
    b = dummy(worlds()[0], "Kampf_Puppe_B")
    print(f"{TAG} Lock-on: 6 s nach dem Treffer Balken B {bar(b)}")
    if bar(b):
        err("Lebensbalken nach 6 s noch sichtbar (erwartet 5 s)")


def dodge_of(p):
    return p.get_component_by_class(DODGE) if DODGE else None


def montage_on(p):
    ai = p.get_editor_property("mesh").get_anim_instance()
    m = ai.get_current_active_montage() if ai else None
    return m.get_name() if m else None


def d_start():
    hst = host()
    if dodge_of(hst) is None:
        err("AC_AshDodge fehlt am Spieler")
        st["i"] = len(STEPS) - 1
        return
    hst.set_actor_location(TEST_SPOT, False, False)
    face(hst, dummy(worlds()[0], "Kampf_Puppe_B"))
    refill(hst)
    st["e0"] = en(hst)
    st["camdev"] = 0.0   # Handtest 03.10. „Kamera bugt beim Rollen“: größter Abstand Kamera-Gier ↔ Maus-Gier je Bild
    dodge_of(hst).call_method("QueueDodge", (unreal.Vector2D(0.0, -1.0),))


def cam_watch():
    # jedes Bild während der ersten Rolle: die Kamera folgt nur der Maus (Steuer-Drehung), nie der Figur
    if "camdev" not in st or st.get("camdone"):
        return
    hst = host()
    pcm = unreal.GameplayStatics.get_player_camera_manager(worlds()[0], 0)
    d = abs((pcm.get_camera_rotation().yaw - hst.get_controller().get_control_rotation().yaw + 180.0) % 360.0 - 180.0)
    st["camdev"] = max(st["camdev"], d)


def d_during():
    hst = host()
    print(f"{TAG} Ausweichen: kann Schaden nehmen {hst.get_editor_property('bCanBeDamaged')}, Ausdauer {st['e0']:.0f} → {en(hst):.0f}, Montage {montage_on(hst)}")
    if hst.get_editor_property("bCanBeDamaged"):
        err("während der Rolle verwundbar")
    if abs((st["e0"] - en(hst)) - 20.0) > 0.6:
        err(f"Rolle kostete {st['e0'] - en(hst):.1f} Ausdauer, erwartet 20")
    if not montage_on(hst):
        err("Rolle spielt keine Animation")
    # Handtest 06.10. (k7): A/D während der Rolle gehalten und losgelassen = kleiner Teleport zurück (Eingabe-Vorhersage
    # gegen die Wurzelbewegung der Rolle) -> während der Rolle ist die Bewegungseingabe beim Spieler ausgeschaltet
    ignored = hst.get_controller().is_move_input_ignored()
    print(f"{TAG} Ausweichen: Bewegungseingabe während der Rolle ignoriert {ignored}")
    if not ignored:
        err("Bewegungseingabe während der Rolle nicht ausgeschaltet (k7)")
    h0 = hp(hst)
    hit(hst, dummy(worlds()[0], "Kampf_Puppe_B"))
    if hp(hst) < h0 - 0.5:
        err(f"Treffer während der Rolle wirkte (Leben {h0:.0f} → {hp(hst):.0f})")
    st["e1"] = en(hst)
    dodge_of(hst).call_method("QueueDodge", (unreal.Vector2D(0.0, -1.0),))   # zu früh (Abklingzeit 0,8 s)


def d_chain():
    # Durchsicht 07.10. (Befund 2): zweite Rolle 0,85 s nach der ersten (Abklingzeit 0,8 s vorbei) – die Sperre muss neu laden
    dodge_of(host()).call_method("QueueDodge", (unreal.Vector2D(0.0, -1.0),))


def d_chain_locked():
    hst = host()
    ignored = hst.get_controller().is_move_input_ignored()
    print(f"{TAG} Ausweichen: 0,5 s in der zweiten Rolle Bewegungseingabe ignoriert {ignored}")
    if not ignored:
        err("verkettete Rolle: Eingabesperre wurde nicht neu geladen (Teleport beim Loslassen kommt zurück)")


def d_input_free():
    hst = host()
    ignored = hst.get_controller().is_move_input_ignored()
    print(f"{TAG} Ausweichen: nach der zweiten Rolle Bewegungseingabe ignoriert {ignored}")
    if ignored:
        err("Bewegungseingabe nach der Rolle bleibt ausgeschaltet")


def d_after():
    hst = host()
    st["camdone"] = True
    print(f"{TAG} Ausweichen: Kamera während der Rolle höchstens {st['camdev']:.1f}° neben der Maus-Richtung")
    if st["camdev"] > 5.0:
        err(f"Kamera springt beim Rollen ({st['camdev']:.0f}° für ein Bild – dreht mit der Figur statt mit der Maus)")
    print(f"{TAG} Ausweichen: nach 0,5 s kann Schaden nehmen {hst.get_editor_property('bCanBeDamaged')}, zweite Rolle zu früh: Ausdauer {st['e1']:.0f} → {en(hst):.0f}")
    if not hst.get_editor_property("bCanBeDamaged"):
        err("nach der Rolle weiter unverwundbar")
    if en(hst) < st["e1"] - 0.5:
        err("zweite Rolle innerhalb der Abklingzeit wurde ausgeführt")


def d_noenergy():
    hst = host()
    hst.call_method("ChangeEnergy", (-1000.0, False))
    hst.call_method("ChangeEnergy", (10.0, False))
    st["e2"] = en(hst)
    dodge_of(hst).call_method("QueueDodge", (unreal.Vector2D(1.0, 0.0),))


def d_noenergy_check():
    hst = host()
    print(f"{TAG} Ausweichen: mit {st['e2']:.0f} Ausdauer – kann Schaden nehmen {hst.get_editor_property('bCanBeDamaged')}, Ausdauer {en(hst):.0f}")
    if not hst.get_editor_property("bCanBeDamaged") or en(hst) < st["e2"] - 0.5:
        err("Rolle trotz zu wenig Ausdauer")
    if hst.get_controller().is_move_input_ignored():
        err("abgelehnte Rolle (keine Ausdauer) hat die Bewegungseingabe gesperrt")
    refill(hst)
    # „keine Rolle während eines Angriffs“ (IsAttacking/UpperBody) lässt sich aus Python nicht herstellen: der ESRPG-Typ
    # E_InteractionState ist in Python nicht erreichbar, ein echter Angriff braucht eine Waffe in der Hand → Handtest


def d_attack_check():
    m = [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[1], PC) if p.is_locally_controlled()][0]
    dodge_of(m).call_method("QueueDodge", (unreal.Vector2D(-1.0, 0.0),))   # Mitspieler, im Client-Fenster


def d_client_check():
    m = [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], PC) if not p.is_locally_controlled()][0]
    mc = [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[1], PC) if p.is_locally_controlled()][0]
    dy = abs((mc.get_actor_rotation().yaw - m.get_actor_rotation().yaw + 180.0) % 360.0 - 180.0)
    print(f"{TAG} Ausweichen: Mitspieler-Drehung Server {m.get_actor_rotation().yaw:.0f}°, eigenes Fenster {mc.get_actor_rotation().yaw:.0f}° (Abstand {dy:.0f}°)")
    if dy > 20.0:
        err(f"Mitspieler-Rolle: eigenes Fenster dreht anders als der Server ({dy:.0f}°) – Zurückschnappen")
    print(f"{TAG} Ausweichen: Mitspieler auf dem Server – kann Schaden nehmen {m.get_editor_property('bCanBeDamaged')}, Montage {montage_on(m)}")
    if m.get_editor_property("bCanBeDamaged"):
        err("Mitspieler-Rolle kam nicht beim Server an (verwundbar)")


def d_death():
    hst = host()
    refill(hst)
    dodge_of(hst).call_method("QueueDodge", (unreal.Vector2D(0.0, -1.0),))


def d_death_kill():
    host().call_method("ChangeHealth", (-10000.0, False, None))


def d_death_check():
    hst = host()
    print(f"{TAG} Ausweichen: tot während der Rolle – lebt {hst.get_editor_property('IsAlive')}, kann Schaden nehmen {hst.get_editor_property('bCanBeDamaged')}")
    if hst.get_editor_property("bCanBeDamaged"):
        err("Tod während der Rolle: danach wieder verwundbar (bCanBeDamaged an)")


def played_anim(p):
    ai = p.get_editor_property("mesh").get_anim_instance()
    m = ai.get_current_active_montage() if ai else None
    if not m:
        return None
    try:
        return m.get_editor_property("slot_anim_tracks")[0].get_editor_property("anim_track").get_editor_property("anim_segments")[0].get_editor_property("anim_reference").get_name()
    except Exception as e:
        return f"? {e}"


# seit Ash-Figur Task 4 (Paket-Animationen): Survival-Pack-Treffer, 0,9 s, blendet ab 0,65 s aus
DIRS = [("vorn", 0.0, "AS_BH_Hurt_Light_F_Seq_MH"), ("hinten", 180.0, "AS_BH_Hurt_Light_B_Seq_MH"),
        ("links", 90.0, "AS_BH_Hurt_Light_L_Seq_MH"), ("rechts", -90.0, "AS_BH_Hurt_Light_R_Seq_MH")]


def r_hit(k):
    def f():
        w, hst = worlds()[0], host()
        name, turn, want = DIRS[k]
        a = dummy(w, "Kampf_Puppe_B")
        hst.set_actor_location(TEST_SPOT, False, False)
        d = a.get_actor_location() - hst.get_actor_location()
        yaw = unreal.MathLibrary.make_rot_from_x(d).yaw + turn     # Angreifer vorn/hinten/links (+90: Puppe rechts von vorn ... )
        rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)
        hst.get_controller().set_control_rotation(rot)
        hst.set_actor_rotation(rot, False)
        refill(hst)
        hit(hst, a)
        st[f"r{k}"] = want
    return f


def r_check(k):
    def f():
        name, turn, want = DIRS[k]
        got = played_anim(host())
        # Mitspieler-Fenster nicht prüfbar: ein aus Python ausgelöster Treffer verteilt ESRPGs Animations-Multicast nicht
        print(f"{TAG} Richtung {name}: Host spielt {got}")
        if got != want:
            err(f"Treffer von {name}: Animation {got}, erwartet {want}")
    return f


def d_air():
    # Abgleich Tutorials 03.10. (pmJIRqKzI_U): keine Rolle in der Luft
    hst = host()
    hst.set_actor_location(TEST_SPOT + unreal.Vector(0.0, 0.0, 400.0), False, False)
    refill(hst)
    st["e_air"] = en(hst)
    dodge_of(hst).call_method("QueueDodge", (unreal.Vector2D(1.0, 0.0),))


def d_air_check():
    hst = host()
    print(f"{TAG} Ausweichen: in der Luft – Ausdauer {st['e_air']:.0f} → {en(hst):.0f}, Montage {montage_on(hst)}")
    if st["e_air"] - en(hst) > 0.5 or montage_on(hst):
        err("Rolle in der Luft möglich (erwartet: gesperrt)")


def s_again():
    # Abgleich Tutorials 03.10. (Stunlock): zweiter Treffer innerhalb HitReactCooldown startet keine neue Reaktion
    r_hit(0)()


def s_again_check():
    got = played_anim(host())
    print(f"{TAG} Treffer-Abklingzeit: zweiter Treffer nach 0,5 s – Host spielt {got}")
    # die erste Reaktion läuft noch oder blendet schon aus (None) – nur eine neue Reaktion (von vorn) wäre falsch
    if got not in (DIRS[3][2], None):
        err(f"zweiter Treffer kurz danach startete eine neue Reaktion ({got}, erwartet weiter {DIRS[3][2]})")


def s_after_check():
    got = played_anim(host())
    print(f"{TAG} Treffer-Abklingzeit: Treffer nach 3 s – Host spielt {got}")
    if got != DIRS[0][2]:
        err(f"nach der Abklingzeit keine neue Reaktion ({got}, erwartet {DIRS[0][2]})")


# ---------- Rolle aus dem eigenen Schlag (Handtest 04.10. k5: „Delay kürzer, damit man besser ausweichen kann“) ----------
# Schlag über die Spieler-Zeile Attack_Sword_A1 (ESRPG spielt sie mit den Notifies, IsAttacking an). Rolle im Ausholen
# (0,15 s, vor dem Treffer bei ca. 0,28 s) bleibt gesperrt; nach DodgeAttackCancel (0,35 s) rollt die Figur und bricht
# den Schlag ab (vorher: ganze Schlag-Animation, ca. 1,6 s, keine Rolle).
def play_attack(p):
    h = unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player"),
                                  row_name="Attack_Sword_A1")
    res = p.call_method("FindInteractionPlayData", (h,))
    data = res[-1] if isinstance(res, tuple) else res
    # ESRPG-Struct STR_InteractionPlayData: Feldnamen tragen GUIDs (MontageToPlay_4_…, AnimationToPlay_5_…)
    import re
    names = re.findall(r"(?:^\(|,)((?:MontageToPlay|AnimationToPlay)_[0-9A-Za-z_]+)=", data.export_text())
    vals = [data.get_editor_property(n) for n in names]
    p.call_method("TryPlayMontageOrAnimation", tuple(vals[:2]))


def kc_attack(mode):
    # Nacht 06.10.: bildraten-fest. „früh“ = Ausweich-Befehl im selben Bild wie der Schlagbeginn (darf frühestens ab dem
    # Treffer-Moment rollen, ESRPG-Puffer rollt dann nach); „spät“ = Befehl erst, wenn die Schlag-Montage über 0,45 s steht
    # (kc_watch). Vorher feste Zeitpunkte 0,15/0,40 s – bei ca. 3–12 Bildern/s landeten sie bei 0,47 s und prüften Falsches.
    def f():
        hst = host()
        refill(hst)
        play_attack(hst)
        st["kc_t0"] = st["t"]
        st["kc_gt0"] = unreal.GameplayStatics.get_time_seconds(worlds()[0])
        st["kc_e"] = en(hst)
        st["kc_mode"], st["kc_log"], st["kc_sent"] = mode, [], False
        if mode == "früh":
            dodge_of(hst).call_method("QueueDodge", (unreal.Vector2D(-1.0, 0.0),))
            st["kc_sent"] = 0.0
    return f


def kc_watch():
    if "kc_log" not in st:
        return
    hst = host()
    ai = hst.get_editor_property("mesh").get_anim_instance()
    m = ai.get_current_active_montage() if ai else None
    pos = ai.montage_get_position(m) if m else -1.0
    if st["kc_mode"] == "spät" and st["kc_sent"] is False and hst.get_editor_property("IsAttacking") and pos >= 0.45:
        dodge_of(hst).call_method("QueueDodge", (unreal.Vector2D(-1.0, 0.0),))
        st["kc_sent"] = round(st["t"] - st["kc_t0"], 2)
    st["kc_log"].append((round(st["t"] - st["kc_t0"], 2), hst.get_editor_property("IsAttacking"), m.get_name() if m else None,
                         round(pos, 2), round(dodge_of(hst).get_editor_property("LastDodge") - st["kc_gt0"], 2),
                         hst.get_controller().is_move_input_ignored()))


def kc_check(want_roll):
    def f():
        hst = host()
        log = st.pop("kc_log", [])
        roll = dodge_of(hst).get_editor_property("LastDodge") - st["kc_gt0"]   # < 0: keine Rolle seit Schlagbeginn
        print(f"{TAG} Rolle aus dem Schlag ({st['kc_mode']}): Befehl bei {st['kc_sent']} s, Rolle bei {roll:.2f} s nach Schlagbeginn, "
              f"Verlauf (t, greift an, Montage, Position, Rolle) {log[:14]}")
        if not want_roll:
            if 0.0 <= roll < 0.30:   # Sperre bis DodgeAttackCancel 0,35 s (Treffer ca. 0,28 s); ein Bild Spielraum
                err(f"Rolle mitten im Ausholen des eigenen Schlags (bei {roll:.2f} s, vor dem Treffer) – sollte gesperrt sein")
            # Durchsicht 07.10. (Befund 1): eine abgelehnte Rolle darf die Bewegungseingabe nicht sperren (sonst 0,95 s Stillstand)
            # nur bis zur Rolle zählen: eine aufgehobene Rolle nach dem Treffer-Moment (z. B. bei 0,40 s) sperrt zu Recht (09.10.)
            if any(r[5] for r in log if r[0] >= st["kc_sent"] and (roll < 0.0 or r[0] < roll)):
                err("abgelehnte Rolle im Ausholen hat die Bewegungseingabe gesperrt (Figur stünde 0,95 s still)")
            return
        if roll < 0.0:
            err("nach dem Treffer-Moment des eigenen Schlags keine Rolle möglich (k5)")
            return
        after = [r for r in log if r[0] >= roll + 0.25]
        if not after:
            err("Rolle aus dem Schlag: zu wenig Verlauf nach der Rolle (Prüfschritt zu früh)")
        elif after[0][1]:
            err(f"Rolle aus dem Schlag: Schlag läuft weiter (IsAttacking {after[0][0] - roll:.2f} s nach der Rolle noch an)")
    return f


# ---------- Rolle um das Ziel (Handtest 04.10. l2: „rolle einfach seitlich, nicht um das Ziel“) ----------
# Spieler 3 m vor Übungspuppe B (A ist im Lock-on-Teil gestorben), Blick auf sie, Rolle nach rechts: Der Abstand wächst dabei von 3 m auf rund 4,13 m
# (gemessen 413 und 459 cm, schwankt mit der Bildrate). So soll es bleiben (S7even 01.11., Frage F5 auf der Koordinator-Seite).
def or_start():
    hst, a = host(), dummy(worlds()[0], "Kampf_Puppe_B")
    refill(hst)
    # auf die Seite zur Bodenmitte (die Puppen stehen am Südrand – sonst rollt/fällt die Figur über die Kante)
    floor = [x for x in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.StaticMeshActor) if x.get_actor_label() == "Ash_Test_Boden"]
    to_mid = (floor[0].get_actor_location() - a.get_actor_location()) if floor else unreal.Vector(0.0, -1.0, 0.0)
    to_mid = unreal.Vector(to_mid.x, to_mid.y, 0.0)
    to_mid = to_mid * (300.0 / max(to_mid.length(), 1.0))
    hst.set_actor_location(a.get_actor_location() + to_mid, False, False)
    if lockon().get_editor_property("LockedTarget") is not None:   # Lock-on eines früheren Schritts lösen
        lockon().call_method("ToggleLockOn")
    face(hst, a)


def or_lock():   # 1,2 s später, Grund siehe l_start2
    hst, a = host(), dummy(worlds()[0], "Kampf_Puppe_B")
    lockon().call_method("ToggleLockOn")   # wie im Handtest: Ziel fassen, dann seitlich rollen
    t = lockon().get_editor_property("LockedTarget")
    print(f"{TAG} Rolle ums Ziel: Lock-on auf {t.get_actor_label() if t else None}")
    if t != a:
        err(f"Rolle ums Ziel: Lock-on auf {t.get_actor_label() if t else None}, erwartet Kampf_Puppe_B")
    st["or_d0"] = (hst.get_actor_location() - a.get_actor_location()).length()
    st["or_p0"] = hst.get_actor_location()


def or_roll():
    hst, a = host(), dummy(worlds()[0], "Kampf_Puppe_B")
    to = a.get_actor_location() - hst.get_actor_location()
    st["or_d0"], st["or_p0"], st["or_tr"] = to.length(), hst.get_actor_location(), st["t"]
    print(f"{TAG} Rolle ums Ziel: Figur blickt {hst.get_actor_rotation().yaw:.0f}°, Puppe liegt bei {unreal.MathLibrary.make_rot_from_x(to).yaw:.0f}°, Abstand {to.length():.0f}")
    dodge_of(hst).call_method("QueueDodge", (unreal.Vector2D(1.0, 0.0),))


def or_watch():
    if "or_p0" in st and "or_done" not in st and st["t"] - st.get("or_tl", 0.0) >= 0.1 and st["t"] > st.get("or_tr", 1e9):
        st["or_tl"] = st["t"]
        h = host()
        st.setdefault("or_trace", []).append((round(st["t"] - st["or_tr"], 1), round((h.get_actor_location() - st["or_p0"]).length()), round(h.get_velocity().length()), montage_on(h)))


def or_check():
    st["or_done"] = True
    print(f"{TAG} Rolle ums Ziel: Verlauf {st.get('or_trace')}")
    hst, a = host(), dummy(worlds()[0], "Kampf_Puppe_B")
    d1 = (hst.get_actor_location() - a.get_actor_location()).length()
    moved = (hst.get_actor_location() - st["or_p0"]).length()
    rd = unreal.MathLibrary.make_rot_from_x(hst.get_actor_location() - st["or_p0"]).yaw
    print(f"{TAG} Rolle ums Ziel: Abstand {st['or_d0']:.0f} -> {d1:.0f} cm, gerollt {moved:.0f} cm Richtung {rd:.0f}°")
    if moved < 100.0:
        err("Rolle ums Ziel: Figur hat nicht gerollt")
    elif not 350.0 <= d1 <= 500.0:
        err(f"Seitrolle mit Zielaufschaltung: Abstand {st['or_d0']:.0f} -> {d1:.0f} cm, erwartet rund 413 cm")
    if lockon().get_editor_property("LockedTarget") is not None:
        lockon().call_method("ToggleLockOn")


STEPS = [(10.0, stamina_spend), (10.7, stamina_paused), (12.5, stamina_back),
         (13.0, b_setup), (14.3, b_front), (14.6, b_back), (15.2, b_parry), (15.3, b_parry_check),
         (15.8, b_break_prep), (17.0, b_break), (18.3, b_nocauser), (18.6, b_env), (18.8, b_client), (19.0, b_spam_on), (19.1, b_spam_off), (19.4, b_spam_hit),
         (19.5, l_start), (20.7, l_start2), (21.4, l_follow), (21.8, l_kill), (22.2, l_next), (22.8, l_far), (23.5, l_hitbar), (28.8, l_hitbar_gone),
         (29.5, d_start), (29.65, d_during), (30.1, d_after), (30.35, d_chain), (30.85, d_chain_locked), (31.45, d_input_free), (31.5, d_noenergy), (31.8, d_noenergy_check), (32.1, d_attack_check),
         (32.4, d_client_check), (32.8, d_air), (33.1, d_air_check),
         # Treffer nach Richtung im Abstand > HitReactCooldown (2,5 s), danach die Abklingzeit selbst
         (34.5, r_hit(0)), (34.8, r_check(0)), (38.0, r_hit(1)), (38.3, r_check(1)), (41.5, r_hit(2)), (41.8, r_check(2)),
         (45.0, r_hit(3)), (45.3, r_check(3)), (45.5, s_again), (45.7, s_again_check), (48.0, r_hit(0)), (48.3, s_after_check),
         (48.6, kc_attack("früh")), (49.6, kc_check(False)), (50.4, kc_attack("spät")), (52.4, kc_check(True)),
         (53.1, or_start), (54.3, or_lock), (54.6, or_roll), (55.9, or_check),   # Nacht 06.10.: je 1,5 s Luft – bei 3 Bildern/s lief die Rolle sonst noch
         (56.5, d_death), (56.6, d_death_kill), (57.2, d_death_check), (57.7, None)]   # Tod zuletzt: danach bleibt die Figur tot


def tick(dt):
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: Editor im Hintergrund lief mit ca. 3 Bildern/s; mit der Slate-Zeit
    # lagen „0,25 s nach Schlagbeginn“ im Spiel schon bei 0,67 s – Rollen-Sperre und Abbruch wurden falsch gemessen)
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        w = worlds()[0]
        gt = unreal.GameplayStatics.get_time_seconds(w)
        if "gt0" not in st:
            st["gt0"] = gt - st["t"]
        st["t"] = gt - st["gt0"]
        st["dmax"] = max(st.get("dmax", 0.0), unreal.GameplayStatics.get_world_delta_seconds(w))
        st["frames"] = st.get("frames", 0) + 1
    else:
        st["t"] += dt
    if les.is_in_play_in_editor():
        try:
            cam_watch()
            kc_watch()
            or_watch()
        except Exception as e:
            err(f"Kamera-Messung: {e}")
            st["camdone"] = True
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
            print(f"{TAG} grösstes Bild-Delta im Spiel {st.get('dmax', 0.0):.3f} s, im Schnitt {st.get('frames', 0) / max(st['t'], 1e-3):.0f} Bilder/s")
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
    # 2 verbundene Fenster nur für den Lauf (S7even stellt für Koop auf Standalone – dann fehlt der Mitspieler; 10.10.)
    CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
    SEC = ("Editor", "LevelEditor", "PlayIn")
    BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
    CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"})))
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet")
