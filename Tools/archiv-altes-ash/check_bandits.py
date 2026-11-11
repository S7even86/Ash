# Prüfung Paket 7b Banditen (Plan docs/superpowers/plans/2026-10-03-paket7b-banditen.md). Wächst mit den Tasks.
# Aufruf: Tools/run_check.sh Tools/check_bandits.py ASH-BANDITCHECK   (Editor offen, kein Play)
# Teil „KI läuft“ (Task 1): Testpuppe A bekommt ihren ESRPG-KI-Controller, der Spieler trifft sie aus 4 m → sie läuft auf
#   ihn zu (braucht ein Navigationsnetz auf der Testkarte).
# Teil „Aussehen“ (Task 3): Test-Bandit Kampf_Bandit_A – Jess-Teile unsichtbar, Fantasy-Modell sichtbar, beide Hände des
#   Fantasy-Modells höchstens 20 cm von den Jess-Händen (Pose kommt an) im Stand und beim Laufen; im Mitspieler-Fenster ebenso.
# Teil „Werte und Fraktion“ (Task 4): Bandit 90 Leben (Handtest 04.10., vorher 120), keine Zufalls-Rüstung; greift den Spieler auf Sicht an (ohne Treffer);
#   ein Treffer von Bandit A macht Bandit B nicht feindlich und kostet B kein Leben.
# Teil „Taumeln“ (Task 4d): Treffer-Reaktion eines Banditen höchstens alle 2,5 s (kein Dauer-Taumeln); pariert der Spieler,
#   steht der Bandit 1,5 s ohne KI (greift nicht an) und kämpft danach weiter.
# Teil „Flucht“ (Task 5): Bandit unter 25 % Leben läuft weg (Abstand wächst um ≥ 3 m in 3 s), greift nicht mehr an
#   (Spieler-Leben bleibt), stirbt bei 0.
# Teil „Lager“ (Task 6): Spieler trifft Bandit A → Bandit B 10 m weiter greift ebenfalls an (Alarm 30 m statt ESRPG 5 m).
#   Anführer aus 9 m: holt aus (steht ca. 0,6 s) und stürmt dann los (schneller als 600 cm/s), trifft (Ansturm-Schaden 30).
# Teil „Verteilen“ (Task 4c): drei Nahkämpfer, die von derselben Seite kommen, stehen nach 9 s um den Spieler verteilt
#   (kleinster Winkelabstand zwischen zwei Banditen ≥ 45°, alle näher als 3 m) und schlagen zu (≥ 2 Treffer in 12 s; je Bandit ein Schlag alle 3 s).
# Teil „Fluss“ (S7even 03.10.: „bewegen sich wie Bots, bissl flüssiger“ – Anlaufen und Umstellen im Kampf): drei Banditen
#   verfolgen den Spieler, der seitlich wegläuft, und stellen sich um ihn; je Bild Drehtempo (°/s) und Beschleunigung
#   (cm/s², über 0,1 s gemittelt): keine Rucke über 800 °/s, höchstens 8000 cm/s².
# Teil „Rollen“ (Task 4b): Nahkämpfer (Kampf_Bandit_A) trifft den Spieler mit 14–22 (18 ± ESRPG-Streuung 20 %, Handtest 04.10.: vorher 30), Anführer
#   (Kampf_Bandit_Chef) mit Grundschaden laut Tabelle + Schwert 18, ±20 % (Mittel der Einzeltreffer) und hat 180 Leben; Bogenschütze (Kampf_Bandit_Bogen) weicht aus 6 m binnen 12 s auf mindestens 9 m zurück (Pfeilschaden nur ausgegeben, Zielen im Handtest).
import json
import sys
import traceback
import unreal

TAG = "ASH-BANDITCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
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
    calm_all()   # die Puppe würde den Spieler sonst weiter angreifen
    # Übungspuppen sind Menschen = Feinde der Banditen -> für die Banditen-Teile in die ferne Ecke des Testbodens
    for i, lbl in enumerate(("Kampf_Puppe_A", "Kampf_Puppe_B")):
        dummy(lbl).set_actor_location(unreal.Vector(-400.0 + 150.0 * i, 1450.0, 100.0), False, False)


# ---------- Aussehen (Task 3) ----------
def bandit(wi=0, label="Kampf_Bandit_A"):
    found = unreal.GameplayStatics.get_all_actors_with_tag(worlds()[wi], "AshKampfBandit")
    if wi > 0:   # Mitspieler-Fenster: Beschriftungen gibt es dort nicht -> nächster am Ort von A
        a = [x for x in unreal.GameplayStatics.get_all_actors_with_tag(worlds()[0], "AshKampfBandit") if x.get_actor_label() == label][0]
        return min(found, key=lambda x: (x.get_actor_location() - a.get_actor_location()).length())
    return [x for x in found if x.get_actor_label() == label][0]


def look(label, wi=0):
    b = bandit(wi)
    meshes = b.get_components_by_class(unreal.SkeletalMeshComponent)
    fp = [m for m in meshes if m.component_has_tag("AshBanditMesh")]
    jess = b.get_editor_property("Mesh")
    if not fp:
        err(f"{label}: kein Fantasy-Modell (Tag AshBanditMesh)")
        return
    fp = fp[0]
    shown = [m.get_name() for m in meshes if m is not fp and m.get_skeletal_mesh_asset() and not m.get_editor_property("hidden_in_game")]
    # Hände: Fantasy- und Jess-Hand liegen nah beieinander (Waffe sitzt an der Jess-Hand). Füße/Becken/Kopf weichen wegen
    # der anderen Körpermaße ab (gemessen 03.10.: Becken 10, Fuß 20 cm – im Bild stehen die Füße am Boden), daher nur Hände.
    dist = {s: round((fp.get_socket_location(s) - jess.get_socket_location(s)).length(), 1) for s in ("hand_r", "hand_l", "foot_r", "head", "pelvis")}
    worst = max(dist["hand_r"], dist["hand_l"])
    # Haltung: Hand relativ zur Brust (spine_03) wie bei der Jess-Figur – das Becken sitzt im breiten Stand 25 cm tiefer (Grundpose des Modells ist eine A-Pose mit Händen 33 cm vom
    # Becken – ein reiner Abstandstest erkennt sie nicht; Gegenprobe 03.10. ohne Animations-Blueprint)
    spread = max(((fp.get_socket_location(h) - fp.get_socket_location("spine_03")) - (jess.get_socket_location(h) - jess.get_socket_location("spine_03"))).length()
                 for h in ("hand_r", "hand_l"))
    print(f"{TAG} Aussehen {label}: Fantasy {fp.get_skeletal_mesh_asset().get_name()} sichtbar {not fp.get_editor_property('hidden_in_game')}, "
          f"Jess-Teile sichtbar {shown}, Abstände {dist}, Hand-Haltung weicht {spread:.0f} cm ab")
    if fp.get_editor_property("hidden_in_game"):
        err(f"{label}: Fantasy-Modell unsichtbar")
    if shown:
        err(f"{label}: Jess-Teile sichtbar {shown}")
    if worst > 20.0 or spread > 25.0:
        err(f"{label}: Pose kommt nicht an (Hände {worst:.1f} cm neben den Jess-Händen, Haltung {spread:.0f} cm anders)")


def v_idle():
    look("Stand (Host)")
    look("Stand (Mitspieler-Fenster)", 1)


def v_walk_start():
    calm_all()
    hst = host()
    b = bandit()
    hst.set_actor_location(b.get_actor_location() + unreal.Vector(600.0, 0.0, 0.0), False, False)
    b.spawn_default_controller()
    hit(b, hst)


def v_walk():
    b = bandit()
    print(f"{TAG} Aussehen: Bandit läuft mit {b.get_velocity().length():.0f} cm/s")
    look("Laufen (Host)")


# ---------- Werte und Fraktion (Task 4) ----------
def w_values():
    b = bandit()
    mh = b.get_editor_property("MaxHealth")
    print(f"{TAG} Werte: Leben {b.get_editor_property('Health'):.0f}/{mh:.0f}, Ausrüstung im Behälter "
          f"{len(b.get_editor_property('EquipmentContainer').call_method('GetItems')) if b.get_editor_property('EquipmentContainer') else '?'}")
    if abs(mh - 90.0) > 0.5:
        err(f"Bandit hat {mh:.0f} Leben, erwartet 90")
    if b.get_editor_property("RandomizeEquipment") or b.get_editor_property("DropEquipmentItemsOnDeath"):
        err("Bandit würfelt Rüstung aus bzw. lässt sie fallen (unsichtbare Jess-Rüstung)")


def w_sight_start():
    calm_all()
    hst = host()
    b = bandit(0, "Kampf_Bandit_B")
    # freie Stelle ohne Übungspuppen (die sind Menschen und damit ebenfalls Feinde der Banditen): B schaut nach −Y, Spieler 4 m davor
    b.set_actor_location(unreal.Vector(2500.0, 1000.0, 100.0), False, False)
    b.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0), False)
    hst.set_actor_location(unreal.Vector(2500.0, 600.0, 100.0), False, False)
    b.spawn_default_controller()
    st["ws_t0"] = st["t"]


def w_sight_watch():
    # Sicht-Wahrnehmung meldet den Spieler nach dem Start der KI unterschiedlich schnell (04.10.: mal < 1,6 s, mal später)
    if "ws_t0" in st and "ws_seen" not in st and bandit(0, "Kampf_Bandit_B").get_editor_property("TargetActor") == host():
        st["ws_seen"] = st["t"] - st["ws_t0"]


def w_sight_check():
    b = bandit(0, "Kampf_Bandit_B")
    t = b.get_editor_property("TargetActor")
    print(f"{TAG} Fraktion: Bandit B sieht den Spieler (ohne Treffer) – Ziel {t.get_name() if t else None}, erkannt nach {st.get('ws_seen', -1):.1f} s")
    if t != host():
        c = b.get_controller()
        perc = c.get_component_by_class(unreal.AIPerceptionComponent) if c else None
        seen = [a.get_name() for a in perc.get_currently_perceived_actors(None)] if perc else None
        known = [a.get_name() for a in perc.get_known_perceived_actors(None)] if perc else None
        print(f"{TAG} Fraktion: Diagnose – Controller {c.get_name() if c else None}, KI an {b.get_editor_property('IsEnabledAI')}, "
              f"Wahrnehmung an {b.get_editor_property('IsEnabledPerception')}, sieht {seen}, kennt {known}, Bedrohung {b.get_editor_property('ThreatActor')}, "
              f"Abstand {(b.get_actor_location() - host().get_actor_location()).length():.0f}, Blick {b.get_actor_rotation().yaw:.0f}")
        err("Bandit greift den Spieler auf Sicht nicht an")
    calm_all()                 # sonst erschlägt B den Spieler (4 Treffer à 30), bevor die nächsten Teile laufen
    refill_host(host())


def w_friend_hit():
    a, b = bandit(0, "Kampf_Bandit_A"), bandit(0, "Kampf_Bandit_B")
    st["hpB"] = b.get_editor_property("Health")
    host().set_actor_location(b.get_actor_location() + unreal.Vector(3000.0, 0.0, 0.0), False, False)   # Spieler weg
    a.spawn_default_controller()
    data = bpl("MakeCommonDamageData", 20.0, MELEE_TYPE, False)
    data = data[-1] if isinstance(data, tuple) else data
    bpl("ApplyAdvancedPointDamage", b, data, a.get_actor_location(), unreal.HitResult(), a.get_controller(), a)


def w_friend_check():
    a, b = bandit(0, "Kampf_Bandit_A"), bandit(0, "Kampf_Bandit_B")
    t = b.get_editor_property("TargetActor")
    print(f"{TAG} Fraktion: B nach Treffer von A – Ziel {t.get_name() if t else None}, Leben {st['hpB']:.0f} -> {b.get_editor_property('Health'):.0f}")
    if t == a:
        err("Bandit B greift Bandit A nach einem versehentlichen Treffer an")
    if b.get_editor_property("Health") < st["hpB"] - 0.5:
        err("Bandit A macht Bandit B Schaden (kein Schaden unter Banditen erwartet)")


# ---------- Rollen (Task 4b) ----------
ROLE_CLS = {r: unreal.load_asset(f"/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_{r}") for r in ("Melee", "Archer", "Leader")}


def placed(label):
    found = [x for x in unreal.GameplayStatics.get_all_actors_with_tag(worlds()[0], "AshKampfBandit") if x.get_actor_label() == label]
    if not found:
        err(f"Testfigur {label} fehlt auf der Karte")
        st["i"] = len(STEPS) - 1
        return None
    return found[0]


def r_roles():
    for r, bp in ROLE_CLS.items():
        if not bp:
            err(f"Klasse BP_AshEnemy_Bandit_{r} fehlt")
    for label, want in (("Kampf_Bandit_A", "Melee"), ("Kampf_Bandit_Bogen", "Archer"), ("Kampf_Bandit_Chef", "Leader")):
        a = placed(label)
        if a and ROLE_CLS[want] and a.get_class() != ROLE_CLS[want].generated_class():
            err(f"{label} ist {a.get_class().get_name()}, erwartet BP_AshEnemy_Bandit_{want}")


def dmg_start(label, spot):
    def f():
        calm_all()
        b = placed(label)
        if not b:
            return
        hst = host()
        refill_host(hst)
        b.set_actor_location(spot, False, False)
        b.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0), False)
        hst.set_actor_location(spot + unreal.Vector(0.0, -250.0, 0.0), False, False)
        b.spawn_default_controller()
        hit(b, hst, 1.0)   # sicher als Ziel (Sicht hängt von der Blickrichtung ab)
        st["drops"], st["hp_last"], st["watch"] = [], hst.get_editor_property("Health"), True
        print(f"{TAG} Rollen: {label} startet – Spieler lebt {hst.get_editor_property('IsAlive')}, Leben {hst.get_editor_property('Health'):.0f}")
    return f


def chef_check():   # 02.11.: Soll aus der Tabelle (Grundschaden der Zeile + Schwert 18, Streuung ±20 %) statt fester 20–30; 01.11. gemessen 29,0 und 33,4
    zeile = next(r for r in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(unreal.load_asset("/Game/Ash/Characters/Enemies/DT_AshEnemyAttributes"))) if r["Name"] == "Ash_BanditLeader")
    grund = zeile["InitialAttributesMapped"]["Damage"]["Value"]
    print(f"{TAG} Rollen: Anführer Grundschaden laut Tabelle {grund}, Soll {grund + 18}")
    dmg_check("Kampf_Bandit_Chef", (grund + 18) * 0.8, (grund + 18) * 1.2, 180.0)()


def calm_all():
    # Testteile sauber trennen: alle KI-Figuren (Puppen, Banditen) verlieren ihren Controller und stehen still
    # ESRPG behält Ziel, Bedrohung und Feindliste in der Figur – ohne Löschen greifen Figuren im nächsten Teil alte Ziele an
    for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Pawn):
        if p.is_player_controlled():
            continue
        c = p.get_controller()
        if c:
            c.destroy_actor()
        for fn in ("ClearTargetActor", "ClearThreatActor"):
            try:
                p.call_method(fn)
            except Exception:
                pass


def refill_host(hst):
    hst.call_method("ChangeHealth", (1000.0, False, None))


def dmg_watch():
    # jedes Bild: Spieler nie sterben lassen (alle Teile brauchen ihn; Banditen treffen mit 30–40, Kombos in kurzer Folge);
    # in den Schaden-Teilen (st["watch"]) jeden Abzug vorher aufzeichnen
    hst = host()
    hp = hst.get_editor_property("Health")
    if st.get("watch") and hp < st["hp_last"] - 0.5:
        st["drops"].append(round(st["hp_last"] - hp, 1))
        st.setdefault("drop_times", []).append(st["t"])
    if hp < 75.0 and hst.get_editor_property("IsAlive"):
        refill_host(hst)
        hp = hst.get_editor_property("Health")
    st["hp_last"] = hp
    if not st.get("dead_logged") and not hst.get_editor_property("IsAlive"):
        st["dead_logged"] = True
        print(f"{TAG} Spieler gestorben bei t={st['t']:.1f} s")


def dmg_check(label, lo, hi, hp_want):
    def f():
        st["watch"] = False
        b = placed(label)
        drops = st.get("drops", [])
        t = b.get_editor_property("TargetActor")
        cm = [x for x in b.get_components_by_class(unreal.ActorComponent) if x.get_name().startswith("AshBandit")]
        if cm:
            print(f"{TAG} Rollen: {label} Zustand – Phase {cm[0].get_editor_property('ChargeState')}, flieht {cm[0].get_editor_property('Fleeing')}, "
                  f"KI an {b.get_editor_property('IsEnabledAI')}, Leben {b.get_editor_property('Health'):.0f}")
        print(f"{TAG} Rollen: {label} Treffer auf den Spieler {drops}, Leben {b.get_editor_property('MaxHealth'):.0f}, "
              f"Ziel {t.get_name() if t else None}, Abstand {(b.get_actor_location() - host().get_actor_location()).length():.0f}")
        if not drops:
            err(f"{label} trifft den Spieler nicht (6 s)")
        # zwei Treffer im selben Bild (Kombo) erscheinen als ein doppelter Abzug -> nur Einzeltreffer (< 1,5 × Obergrenze) mitteln
        single = [d for d in drops if d < 1.5 * hi]
        mean = sum(single) / len(single) if single else 0.0
        print(f"{TAG} Rollen: {label} mittlerer Einzeltreffer {mean:.1f}")
        if single and not lo <= mean <= hi:
            err(f"{label} mittlerer Schaden {mean:.1f} außerhalb {lo}–{hi}")
        if abs(b.get_editor_property("MaxHealth") - hp_want) > 0.5:
            err(f"{label} hat {b.get_editor_property('MaxHealth'):.0f} Leben, erwartet {hp_want}")
        calm_all()
        refill_host(host())
    return f


def bow_start():
    calm_all()
    b = placed("Kampf_Bandit_Bogen")
    if not b:
        return
    spot = unreal.Vector(1500.0, -200.0, 100.0)   # Bodenmitte: Platz zum Zurückweichen (am Rand fiel er vom Testboden)
    b.set_actor_location(spot, False, False)
    host().set_actor_location(spot + unreal.Vector(0.0, 600.0, 0.0), False, False)
    b.spawn_default_controller()
    hit(b, host(), 1.0)
    refill_host(host())
    st["drops"], st["hp_last"], st["watch"] = [], host().get_editor_property("Health"), True   # Pfeile: Spieler am Leben halten


def bow_check():
    st["watch"] = False
    print(f"{TAG} Rollen: Bogenschütze trifft den Spieler {st.get('drops')}, Spieler lebt {host().get_editor_property('IsAlive')}")
    if not host().get_editor_property("IsAlive"):
        err("Spieler im Bogenschützen-Teil gestorben – Abstandsmessung ungültig")
    # Pfeilschaden nur ausgeben: allein beobachtet traf der ESRPG-Bogenschütze in 10 s nicht (Zielen unsicher, Tutorial-Hinweis
    # „KI zielt auf die Füße“) und andere Figuren können mitschaden -> Handtest (Ledger 7b Task 4b)
    b = placed("Kampf_Bandit_Bogen")
    d = (b.get_actor_location() - host().get_actor_location()).length()
    print(f"{TAG} Rollen: Bogenschütze 12 s nach Kontakt aus 6 m – Abstand {d:.0f} cm")
    if d < 900.0:
        err(f"Bogenschütze bleibt zu nah ({d:.0f} cm, erwartet ≥ 900)")


# ---------- Taumeln (Task 4d) ----------
def montage_name(p):
    ai = p.get_editor_property("Mesh").get_anim_instance()
    m = ai.get_current_active_montage() if ai else None
    return m.get_name() if m else None


def s_hit1():
    calm_all()
    b = placed("Kampf_Bandit_B")
    spot = unreal.Vector(2000.0, -600.0, 100.0)
    b.set_actor_location(spot, False, False)
    host().set_actor_location(spot + unreal.Vector(0.0, -200.0, 0.0), False, False)
    hit(b, host(), 5.0)
    st["m1"] = montage_name(b)


def s_hit2():
    b = placed("Kampf_Bandit_B")
    hit(b, host(), 5.0)
    st["m2"] = montage_name(b)
    print(f"{TAG} Taumeln: Reaktion nach Treffer 1 {st['m1']}, nach Treffer 2 (0,5 s später) {st['m2']}")
    if not st["m1"]:
        err("Bandit zeigt keine Treffer-Reaktion")
    elif st["m2"] != st["m1"]:
        err("zweiter Treffer kurz danach startete eine neue Reaktion (Dauer-Taumeln)")


def s_hit3():
    b = placed("Kampf_Bandit_B")
    hit(b, host(), 5.0)
    m3 = montage_name(b)
    print(f"{TAG} Taumeln: Treffer nach 3 s – Reaktion {m3}")
    if not m3 or m3 == st["m1"]:
        err("nach der Abklingzeit keine neue Treffer-Reaktion")


def p_start():
    calm_all()
    b = placed("Kampf_Bandit_B")
    b.spawn_default_controller()
    hst = host()
    refill_host(hst)


def p_parry():
    b, hst = placed("Kampf_Bandit_B"), host()
    # wie check_combat: zum Angreifer schauen, frisch blocken (Parier-Fenster 0,2 s), dann trifft der Bandit
    rot = unreal.MathLibrary.make_rot_from_x(b.get_actor_location() - hst.get_actor_location())
    rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=rot.yaw)
    hst.get_controller().set_control_rotation(rot)
    hst.set_actor_rotation(rot, False)
    hst.call_method("SetBlockingMode", (True,))
    data = bpl("MakeCommonDamageData", 30.0, MELEE_TYPE, False)
    data = data[-1] if isinstance(data, tuple) else data
    h0 = hst.get_editor_property("Health")
    bpl("ApplyAdvancedPointDamage", hst, data, b.get_actor_location(), unreal.HitResult(), b.get_controller(), b)
    print(f"{TAG} Taumeln: Parieren – Spieler-Leben {h0:.0f} -> {hst.get_editor_property('Health'):.0f}")


def p_during():
    b = placed("Kampf_Bandit_B")
    print(f"{TAG} Taumeln: 0,7 s nach dem Parieren – KI an {b.get_editor_property('IsEnabledAI')}")
    if b.get_editor_property("IsEnabledAI"):
        err("parierter Bandit handelt weiter (erwartet 1,5 s ohne KI)")
    host().call_method("SetBlockingMode", (False,))


def p_after():
    b = placed("Kampf_Bandit_B")
    cm = [x for x in b.get_components_by_class(unreal.ActorComponent) if x.get_name().startswith("AshBandit")][0]
    repo = cm.get_editor_property("Repositioning")   # Umsetzen zum Ring-Platz (KI kurz aus) zählt als „kämpft wieder“
    print(f"{TAG} Taumeln: 2,2 s nach dem Parieren – KI an {b.get_editor_property('IsEnabledAI')}, setzt um {repo}")
    if not b.get_editor_property("IsEnabledAI") and not repo:
        err("parierter Bandit bleibt nach 1,5 s stehen (KI kommt nicht zurück)")
    calm_all()


# ---------- Flucht (Task 5) ----------
def f_start():
    calm_all()
    b, hst = placed("Kampf_Bandit_B"), host()
    spot = unreal.Vector(1500.0, 300.0, 100.0)
    b.set_actor_location(spot, False, False)
    hst.set_actor_location(spot + unreal.Vector(0.0, -200.0, 0.0), False, False)
    refill_host(hst)
    b.call_method("ChangeHealth", (1000.0, False, None))
    b.spawn_default_controller()
    hit(b, hst, 1.0)


def f_wound():
    b, hst = placed("Kampf_Bandit_B"), host()
    hit(b, hst, b.get_editor_property("Health") - 20.0)   # auf 20 von 90 (< 25 %)
    refill_host(hst)
    st["f_hp"] = hst.get_editor_property("Health")
    st["drops"], st["hp_last"], st["watch"] = [], st["f_hp"], True
    st["f_d0"] = (b.get_actor_location() - hst.get_actor_location()).length()
    print(f"{TAG} Flucht: Bandit verwundet – Leben {b.get_editor_property('Health'):.0f}/{b.get_editor_property('MaxHealth'):.0f}, Abstand {st['f_d0']:.0f}")


def f_check():
    b, hst = placed("Kampf_Bandit_B"), host()
    d = (b.get_actor_location() - hst.get_actor_location()).length()
    comp = [c for c in b.get_components_by_class(unreal.ActorComponent) if c.get_name().startswith("AshBandit")]
    if comp:
        ff = comp[0].get_editor_property("FleeFrom")
        print(f"{TAG} Flucht: Zustand – Fleeing {comp[0].get_editor_property('Fleeing')}, FleeFrom {ff.get_name() if ff else None}, "
              f"KI an {b.get_editor_property('IsEnabledAI')}, Tempo {b.get_velocity().length():.0f}")
    print(f"{TAG} Flucht: Abzüge beim Spieler seit der Verwundung {st.get('drops')}")
    print(f"{TAG} Flucht: 8 s später Abstand {d:.0f} cm, Angriff {b.get_editor_property('IsAttacking')}, "
          f"Spieler-Leben {st['f_hp']:.0f} -> {hst.get_editor_property('Health'):.0f}")
    if d - st["f_d0"] < 300.0:
        err(f"verwundeter Bandit flieht nicht (Abstand {st['f_d0']:.0f} -> {d:.0f})")
    # Handtest 06.10. (ng7b/g7): er lief rückwärts weg, Gesicht zum Spieler – beim Fliehen muss der Blick in die Laufrichtung
    v = b.get_velocity()
    if v.length() > 100.0:
        facing = b.get_actor_forward_vector().dot(v / v.length())
        print(f"{TAG} Flucht: Blick zur Laufrichtung {facing:.2f} (1 = vorwärts, -1 = rückwärts)")
        if facing < 0.5:
            err(f"fliehender Bandit läuft nicht vorwärts (Blick·Laufrichtung {facing:.2f})")
    if hst.get_editor_property("Health") < st["f_hp"] - 0.5:
        err("fliehender Bandit greift weiter an")
    hit(b, hst, 500.0)


def f_dead():
    b = placed("Kampf_Bandit_B")
    print(f"{TAG} Flucht: nach tödlichem Treffer lebt {b.get_editor_property('IsAlive')}")
    if b.get_editor_property("IsAlive"):
        err("fliehender Bandit stirbt nicht")


# ---------- Lager (Task 6) ----------
def a_start():
    calm_all()
    a, b, hst = placed("Kampf_Bandit_A"), placed("Kampf_Bandit_Bogen"), host()   # B ist nach dem Flucht-Teil tot
    a.set_actor_location(unreal.Vector(1000.0, 1000.0, 100.0), False, False)
    b.set_actor_location(unreal.Vector(2000.0, 1000.0, 100.0), False, False)
    b.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), False)   # schaut vom Geschehen weg (sieht nichts)
    hst.set_actor_location(unreal.Vector(1000.0, 800.0, 100.0), False, False)
    a.spawn_default_controller()
    b.spawn_default_controller()


def a_hit():
    hit(placed("Kampf_Bandit_A"), host(), 5.0)


def a_check():
    b = placed("Kampf_Bandit_Bogen")
    t = b.get_editor_property("TargetActor")
    print(f"{TAG} Lager: Bogenschütze (10 m weiter, schaut weg) nach Treffer auf A – Ziel {t.get_name() if t else None}")
    if t != host():
        err("Lager-Alarm erreicht den Bogenschützen in 10 m nicht")
    calm_all()


def c_start():
    calm_all()
    c, hst = placed("Kampf_Bandit_Chef"), host()
    spot = unreal.Vector(500.0, 0.0, 100.0)
    c.set_actor_location(spot, False, False)
    c.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), False)
    hst.set_actor_location(spot + unreal.Vector(900.0, 0.0, 0.0), False, False)
    refill_host(hst)
    c.spawn_default_controller()
    hit(c, hst, 1.0)
    st["c_vmax"], st["c_watch"], st["c_states"] = 0.0, True, set()
    st["c_last0"] = [x for x in c.get_components_by_class(unreal.ActorComponent) if x.get_name().startswith("AshBandit")][0].get_editor_property("LastCharge")
    st["drops"], st["hp_last"], st["watch"] = [], hst.get_editor_property("Health"), True


def c_watch():
    if st.get("c_watch"):
        c = placed("Kampf_Bandit_Chef")
        st["c_vmax"] = max(st["c_vmax"], c.get_velocity().length())
        st["c_states"].add([x for x in c.get_components_by_class(unreal.ActorComponent) if x.get_name().startswith("AshBandit")][0].get_editor_property("ChargeState"))
        # Abstand und Ziel je Sekunde mitschreiben (Diagnose, falls kein Ansturm)
        sec = int(st["t"])
        if st.get("c_sec") != sec:
            st["c_sec"] = sec
            t = c.get_editor_property("TargetActor")
            st.setdefault("c_path", []).append((sec, round((c.get_actor_location() - host().get_actor_location()).length()), bool(t),
                                                c.get_editor_property("IsEnabledAI")))


def c_check():
    st["c_watch"], st["watch"] = False, False
    drops = st.get("drops", [])
    c = placed("Kampf_Bandit_Chef")
    comp = [x for x in c.get_components_by_class(unreal.ActorComponent) if x.get_name().startswith("AshBandit")][0]
    t = c.get_editor_property("TargetActor")
    print(f"{TAG} Lager: Anführer-Zustand – Phase {comp.get_editor_property('ChargeState')}, KI an {c.get_editor_property('IsEnabledAI')}, "
          f"Ziel {t.get_name() if t else None}, Controller {c.get_controller().get_class().get_name() if c.get_controller() else None}, "
          f"darf stürmen {c.get_editor_property('AshCanCharge')}, flieht {comp.get_editor_property('Fleeing')}, "
          f"Leben {c.get_editor_property('Health'):.0f}/{c.get_editor_property('MaxHealth'):.0f}, Abstand {(c.get_actor_location() - host().get_actor_location()).length():.0f}")
    print(f"{TAG} Lager: Anführer-Ansturm aus 9 m – höchstes Tempo {st['c_vmax']:.0f} cm/s, Treffer {drops}")
    # Review 06.10.: 600 cm/s erreicht auch normales Rennen und jeder Schwerthieb zählt als Treffer -> Ansturm selbst nachweisen:
    # LastCharge neu gesetzt, Phasen Ausholen (1) und Sturm (2) durchlaufen, Sturmtempo über 900 cm/s
    print(f"{TAG} Lager: Ansturm-Phasen {sorted(st['c_states'])}, LastCharge {st['c_last0']:.1f} -> {comp.get_editor_property('LastCharge'):.1f}")
    if not ({1, 2} <= st["c_states"]) or comp.get_editor_property("LastCharge") <= st["c_last0"]:
        err(f"Anführer stürmt nicht (Phasen {sorted(st['c_states'])}, LastCharge unverändert)")
    if st["c_vmax"] < 900.0:
        err(f"Anführer stürmt nicht (höchstes Tempo {st['c_vmax']:.0f} cm/s, erwartet > 900)")
        print(f"{TAG} Lager: Diagnose – LastCharge {comp.get_editor_property('LastCharge'):.1f}, Umsetzen {comp.get_editor_property('Repositioning')}, "
              f"Zeit {st['t']:.1f}, Weg {st.get('c_path')}")
    if not drops:
        err("Anführer-Ansturm trifft nicht")
    calm_all()


# ---------- Verteilen (Task 4c) ----------
SPREAD = ("Kampf_Bandit_A", "Kampf_Bandit_B", "Kampf_Bandit_C")   # drei einfache Nahkämpfer (der Anführer stürmt aus 6–12 m statt sich einzureihen)


def sp_start():
    calm_all()
    hst = host()
    center = unreal.Vector(1200.0, -1100.0, 100.0)   # 10.10.: Kampf-Raum, frei + Laufwege (alter Punkt: Testwand 015 im Weg)
    hst.set_actor_location(center, False, False)
    for i, lbl in enumerate(SPREAD):
        b = placed(lbl)
        b.set_actor_location(center + unreal.Vector(500.0, -150.0 + 150.0 * i, 0.0), False, False)   # alle von +X
        b.spawn_default_controller()
    st["drops"], st["hp_last"], st["watch"] = [], hst.get_editor_property("Health"), True
    st["sp_att"], st["sp_spans"] = {}, []


def sp_aggro():
    # erst 0,5 s nach dem neuen Controller reizen (Nacht 06.10.: der ESRPG-Controller startet den Baum 0,1 s nach BeginPlay
    # neu – ein Ziel von davor landete bei B und C nie im Blackboard, sie standen dann ohne Angriff im Ring)
    for lbl in SPREAD:
        hit(placed(lbl), host(), 1.0)


def sp_att_watch():
    # Kombo-Messung (Nacht 06.10.): wie lange bleibt IsAttacking je Bandit ununterbrochen an? Ein Schlag ca. 2,9 s
    if "sp_att" not in st or st.get("sp_done"):
        return
    for l in SPREAD:
        on = bool(placed(l).get_editor_property("IsAttacking"))
        since = st["sp_att"].get(l)
        if on and since is None:
            st["sp_att"][l] = st["t"]
            ai = placed(l).get_components_by_class(unreal.SkeletalMeshComponent)[0].get_anim_instance()
            m = ai.get_current_active_montage() if ai else None
            try:
                seq = m.get_editor_property("slot_anim_tracks")[0].get_editor_property("anim_track").get_editor_property("anim_segments")[0].get_editor_property("anim_reference").get_name() if m else None
            except Exception as e:
                seq = f"? {e}"
            print(f"{TAG} Verteilen: t={st['t']:.2f} {l[-1]} greift an, Montage {m.get_name() if m else None} ({seq}), "
                  f"Tempo {ai.montage_get_play_rate(m) if m else '-'}, Abstand {(placed(l).get_actor_location() - host().get_actor_location()).length():.0f}, {brain_info(placed(l))}")
        elif not on and since is not None:
            ai = placed(l).get_components_by_class(unreal.SkeletalMeshComponent)[0].get_anim_instance()
            m = ai.get_current_active_montage() if ai else None
            print(f"{TAG} Verteilen: t={st['t']:.2f} {l[-1]} Angriff aus, Montage noch {m.get_name() if m else None} "
                  f"Position {ai.montage_get_position(m) if m else '-'}, {brain_info(placed(l))}")
            st["sp_spans"].append(round(st["t"] - since, 2))
            st["sp_att"][l] = None


def facing_off(b, tgt):
    # Winkel zwischen Blickrichtung des Banditen und der Richtung zum Ziel (ESRPG-Angriffsdienst: nur bis 15°)
    want = unreal.MathLibrary.make_rot_from_x(tgt.get_actor_location() - b.get_actor_location()).yaw
    return abs((b.get_actor_rotation().yaw - want + 180.0) % 360.0 - 180.0)


def brain_info(b):
    try:
        ctl = b.get_controller()
        br = ctl.get_editor_property("brain_component") if ctl else None
        bb = ctl.get_editor_property("blackboard") if ctl else None
        asc = [x for x in b.get_components_by_class(unreal.ActorComponent) if "AbilitySystem" in x.get_class().get_name()]
        cds = dict(asc[0].get_editor_property("AbilityCooldowns")) if asc else "?"
        keys = {}
        if bb:
            for k in ("DistanceToTarget", "AcceptanceRange"):
                keys[k] = round(bb.get_value_as_float(k), 0)
            keys["RotationToTarget"] = round(bb.get_value_as_rotator("RotationToTarget").yaw, 0)
            keys["Ziel"] = bb.get_value_as_object("TargetActor").get_name() if bb.get_value_as_object("TargetActor") else None
        run = (br.is_running(), br.is_paused()) if br else None
        return f"läuft/pausiert {run}, Abklingzeiten {cds}, Blackboard {keys}, Blick {round(b.get_actor_rotation().yaw)}"
    except Exception as e:
        return f"? {e}"


def sp_peek():
    hst = host()
    w = worlds()[0]
    print(f"{TAG} Uhr: Prüf-Zeit {st['t']:.2f}, Spielzeit {unreal.GameplayStatics.get_time_seconds(w):.2f}, Echtzeit {unreal.GameplayStatics.get_real_time_seconds(w):.2f}, "
          f"Zeitlupe {unreal.GameplayStatics.get_global_time_dilation(w)}, Bild-Delta {unreal.GameplayStatics.get_world_delta_seconds(w):.3f}")
    others = [x.get_actor_label() for x in unreal.GameplayStatics.get_all_actors_with_tag(worlds()[0], "AshKampfBandit") + unreal.GameplayStatics.get_all_actors_with_tag(worlds()[0], "AshKampfecke") + unreal.GameplayStatics.get_all_actors_with_tag(worlds()[0], "AshUebung") if x.get_editor_property("TargetActor") == hst]
    print(f"{TAG} Verteilen: bei t={st['t']:.1f} Ziel Spieler haben: {others}")
    for l in SPREAD:
        b = placed(l)
        cm = [x for x in b.get_components_by_class(unreal.ActorComponent) if x.get_name().startswith("AshBandit")][0]
        i, n = cm.get_editor_property("SlotIndex"), max(cm.get_editor_property("SlotCount"), 1)
        slot = hst.get_actor_location() + unreal.MathLibrary.rotate_angle_axis(unreal.Vector(130.0, 0.0, 0.0), 360.0 * i / n, unreal.Vector(0.0, 0.0, 1.0))
        print(f"{TAG}   {l[-1]}: Platz {i}/{n}, umsetzen {cm.get_editor_property('Repositioning')}, Abstand zum Platz {(b.get_actor_location() - slot).length():.0f}, "
              f"zum Spieler {(b.get_actor_location() - hst.get_actor_location()).length():.0f}, Tempo {b.get_velocity().length():.0f}, KI {b.get_editor_property('IsEnabledAI')}, greift an {b.get_editor_property('IsAttacking')}, "
              f"Blick neben Spieler {facing_off(b, hst):.0f}°, MeleeDistance {b.get_editor_property('MeleeDistance')}")
        print(f"{TAG}     {l[-1]} Baum: {brain_info(b)}")
    c = host().get_actor_location()
    angs = sorted(unreal.MathLibrary.make_rot_from_x(placed(l).get_actor_location() - c).yaw % 360.0 for l in SPREAD)
    gaps = [((angs[(i + 1) % 3] - angs[i]) % 360.0) for i in range(3)]
    print(f"{TAG} Verteilen: bei t={st['t']:.1f} kleinster Winkelabstand {min(gaps):.0f}°, Treffer bisher {len(st['drops'])}")


def sp_check():
    st["watch"] = False
    hst = host()
    c = hst.get_actor_location()
    angs, dists = [], []
    for lbl in SPREAD:
        d = placed(lbl).get_actor_location() - c
        angs.append(unreal.MathLibrary.make_rot_from_x(d).yaw % 360.0)
        dists.append(round(d.length()))
    for lbl in SPREAD:
        b = placed(lbl)
        cm = [x for x in b.get_components_by_class(unreal.ActorComponent) if x.get_name().startswith("AshBandit")][0]
        t = b.get_editor_property("TargetActor")
        print(f"{TAG} Verteilen: {lbl} Ziel {t.get_name() if t else None}, KI {b.get_editor_property('IsEnabledAI')}, "
              f"Platz {cm.get_editor_property('SlotIndex')}/{cm.get_editor_property('SlotCount')}, Ring {b.get_editor_property('AshSpread')}, "
              f"MeleeDistance {b.get_editor_property('MeleeDistance')}, Tempo {b.get_velocity().length():.0f}")
    a = sorted(angs)
    gaps = [((a[(i + 1) % 3] - a[i]) % 360.0) for i in range(3)]
    print(f"{TAG} Verteilen: Winkel um den Spieler {[round(x) for x in angs]}, Abstände {dists}, kleinster Winkelabstand {min(gaps):.0f}°")
    if min(gaps) < 45.0:   # vorher 1–8° (gebündelt); verteilt 56–104° (03.10., Ruling im Ledger)
        err(f"Nahkämpfer stehen gebündelt (kleinster Winkelabstand {min(gaps):.0f}°, erwartet ≥ 45°)")
    if max(dists) > 300:
        err(f"ein Nahkämpfer kommt nicht heran (Abstände {dists})")
    print(f"{TAG} Verteilen: Treffer auf den Spieler in 12 s: {len(st['drops'])}, Angriffsdauern {st.get('sp_spans')}")
    st["sp_done"] = True
    if any(x > 4.5 for x in st.get("sp_spans", [])):   # ein langsamer Schlag dauert ca. 2,9 s; länger = Kombo
        err(f"ein Bandit schlägt Kombos (Angriff ununterbrochen {max(st['sp_spans'])} s)")
    if len(st["drops"]) < 2:   # Handtest 04.10.: je Bandit ein Schlag alle 3 s (vorher Kombos, ≥ 3 in 9 s)
        err(f"verteilte Banditen schlagen kaum zu ({len(st['drops'])} Treffer in 12 s)")
    calm_all()


# ---------- Fluss (Bewegung) ----------
def fl_start():
    sp_start()
    st["fl"] = {l: [] for l in SPREAD}
    st["fl_t0"] = st["t"] + 1.0   # erste Sekunde nach dem Versetzen nicht werten


def fl_watch():
    if "fl_t0" not in st or st.get("fl_done") or st["t"] < st["fl_t0"]:
        return
    for l in SPREAD:
        b = placed(l)
        cm = [x for x in b.get_components_by_class(unreal.ActorComponent) if x.get_name().startswith("AshBandit")][0]
        st["fl"][l].append((st["t"], b.get_actor_rotation().yaw, b.get_velocity().length(),
                            cm.get_editor_property("Repositioning"), b.get_editor_property("IsAttacking"),
                            b.get_editor_property("IsEnabledAI")))


def fl_move():
    # Spieler weicht seitlich aus -> Banditen müssen nachsetzen (Verfolgen mit Richtungswechsel)
    host().set_actor_location(host().get_actor_location() + unreal.Vector(0.0, 500.0, 0.0), False, False)
    st["fl_skip"] = (st["t"], st["t"] + 0.5)   # Versetzen des Spielers: halbe Sekunde nicht werten


def fl_check():
    st["fl_done"] = True
    skip = st.get("fl_skip", (0.0, 0.0))
    snaps, worst_turn, worst_acc = [], 0.0, 0.0
    for l, rows in st["fl"].items():
        rows = [r for r in rows if not skip[0] <= r[0] <= skip[1]]
        for a, b in zip(rows, rows[1:]):
            dt = max(b[0] - a[0], 1e-3)
            rate = abs((b[1] - a[1] + 180.0) % 360.0 - 180.0) / dt
            worst_turn = max(worst_turn, rate)
            if rate > 800.0:
                snaps.append((l[-4:], round(b[0], 2), round(rate), f"umsetzen {int(b[3])} angriff {int(b[4])} KI {int(b[5])}"))
        k = 3   # Beschleunigung über ~0,1 s gemittelt
        for a, b in zip(rows, rows[k:]):
            worst_acc = max(worst_acc, abs(b[2] - a[2]) / max(b[0] - a[0], 1e-3))
    st["fl_result"] = (worst_turn, worst_acc, len(snaps))
    print(f"{TAG} Fluss: höchstes Drehtempo {worst_turn:.0f} °/s, ruckartige Drehungen (> 800 °/s) {len(snaps)}, "
          f"höchste Beschleunigung/Bremsung {worst_acc:.0f} cm/s²")
    for x in snaps[:8]:
        print(f"{TAG} Fluss: Ruck {x}")
    # vorher (03.10.): bis 7611 °/s, 4–9 Rucke, 16 000 cm/s²; nachher ca. 280 °/s, 0 Rucke, ca. 5 000 cm/s² (Rest: Anrempeln)
    # weiche ESRPG-Drehung (RInterpTo 5) erreicht kurz knapp 700 °/s; die Rucke vorher lagen bei 735–7611 °/s
    if snaps:
        err(f"Banditen drehen ruckartig ({worst_turn:.0f} °/s, {len(snaps)} Rucke über 800 °/s)")
    if worst_acc > 8000.0:
        err(f"Banditen fahren/bremsen ruckartig ({worst_acc:.0f} cm/s², erwartet ≤ 8000)")
    calm_all()


# ---------- Ausholen (Handtest 04.10.: „Ausweichen kaum möglich, Animation kommt zu schnell“) ----------
# Vorher: ESRPG-Schwertschlag in voller Geschwindigkeit, Treffer 0,28 s nach Schlagbeginn, Kombos ohne Pause.
def at_start():
    dmg_start("Kampf_Bandit_A", unreal.Vector(2000.0, 1000.0, 100.0))()
    st["at_edges"], st["at_was"], st["drop_times"] = [], False, []


def at_watch():
    if "at_edges" not in st or st.get("at_done"):
        return
    now = bool(placed("Kampf_Bandit_A").get_editor_property("IsAttacking"))
    if now and not st["at_was"]:
        st["at_edges"].append(st["t"])
    st["at_was"] = now


def at_check():
    st["at_done"], st["watch"] = True, False
    edges, hits = st["at_edges"], st.get("drop_times", [])
    winds = [round(h - max(e for e in edges if e <= h), 2) for h in hits if any(e <= h for e in edges)]
    gaps = [round(b - a, 2) for a, b in zip(hits, hits[1:])]
    # vorher (04.10.): Ausholzeit 0,25 s, Kombo-Treffer im Abstand 0,5 s (IsAttacking bleibt über die ganze Kombo an)
    print(f"{TAG} Ausholen: Schlagbeginne {[round(e, 2) for e in edges]}, Treffer {[round(h, 2) for h in hits]}, "
          f"Zeit Schlagbeginn -> Treffer {winds}, Abstand der Treffer {gaps}")
    if len(hits) < 2:
        b = placed("Kampf_Bandit_A")
        t = b.get_editor_property("TargetActor")
        print(f"{TAG} DIAG Ziel {t and t.get_name()}, Bedrohung {b.get_editor_property('ThreatActor')}, Spieler lebt {host().get_editor_property('IsAlive')} "
              f"Leben {host().get_editor_property('Health')}, Abstand {(b.get_actor_location() - host().get_actor_location()).length():.0f}")
        err(f"Ausholen: zu wenig Treffer gemessen ({len(edges)} Schläge, {len(hits)} Treffer in 10 s)")
    if winds and min(winds) < 0.45:
        err(f"Ausholen: Treffer schon {min(winds):.2f} s nach Schlagbeginn (erwartet ≥ 0,45 s zum Ausweichen)")
    if gaps and min(gaps) < 2.0:
        err(f"Ausholen: Treffer folgen im Abstand {min(gaps):.2f} s (erwartet ≥ 2 s, keine Dauer-Kombo)")
    calm_all()
    refill_host(host())


# ---------- Füße (Handtest 04.10.: „stehen etwas im Boden“, „Bewegung passt nicht zur Schrittweite“) ----------
# Die Jess-Figur (unsichtbar) läuft mit passenden Schritten auf dem Boden; das Fantasy-Modell übernimmt ihre Pose. Gemessen
# beim Laufen: Ballen (ball_l/_r) des Fantasy-Modells gegen die Jess-Ballen – Höhe (im Boden = tiefer) und waagrechter Abstand
# (andere Schrittweite = Rutschen, weil die Figur mit dem Jess-Tempo läuft).
FEET = ("ball_l", "ball_r")
ANKLES = ("foot_l", "foot_r")


def ft_start(label="Kampf_Bandit_A", dist=1800.0):
    # Spieler 18 m vor dem Banditen, Bandit läuft ca. 3 s heran (Bogenschütze: 25 m, er kommt bis RangeDistance 20 m heran)
    def f():
        ft_begin(label, dist)
    return f


def ft_begin(label, dist):
    calm_all()
    st["ft_label"] = label
    hst, b = host(), bandit(0, label)
    # freie Strecke mitten auf dem Testboden (Navigationsnetz; vom Platz des Banditen aus lag das Ziel außerhalb)
    b.set_actor_location(unreal.Vector(500.0, 1000.0, 100.0), False, False)
    b.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), False)
    hst.set_actor_location(unreal.Vector(500.0 + dist, 1000.0, 100.0), False, False)
    b.spawn_default_controller()
    hit(b, hst)
    st["ft"] = []


def ft_watch():
    if "ft" not in st or st.get("ft_done"):
        return
    b = bandit(0, st.get("ft_label", "Kampf_Bandit_A"))
    fp = [m for m in b.get_components_by_class(unreal.SkeletalMeshComponent) if m.component_has_tag("AshBanditMesh")][0]
    jess = b.get_editor_property("Mesh")
    ground = b.get_actor_location().z - b.get_editor_property("CapsuleComponent").get_scaled_capsule_half_height()
    st["ft"].append((st["t"], b.get_velocity().length(), [(fp.get_socket_location(s), jess.get_socket_location(s)) for s in FEET], ground,
                     [(fp.get_socket_location(s), jess.get_socket_location(s)) for s in ANKLES]))


def ft_check():
    # Höhe: Fantasy-Ballen gegen Jess-Ballen (Jess steht auf dem Boden). Rutschen: in Bildern, in denen ein Jess-Fuß fest
    # steht (Ballen bewegt sich < 20 cm/s), wie schnell bewegt sich der Fantasy-Ballen waagrecht? Ein fester seitlicher
    # Abstand (breiterer Stand) ist kein Rutschen.
    st["ft_done"] = True
    rows = [r for r in st["ft"] if r[1] > 150.0]   # nur beim Laufen
    print(f"{TAG} Füße: Tempo-Verlauf {[(round(r[0], 1), round(r[1])) for r in st['ft'][::6]]}")
    walk = st["ft"]
    if len(rows) < 10:
        err(f"Füße: zu wenig Bilder beim Laufen gemessen ({len(rows)} von {len(walk)})")
        calm_all()
        return
    dz = [a.z - j.z for _, _, feet, _g, _a in rows for a, j in feet]
    hfp = [a.z - g for _, _, feet, g, _a in rows for a, j in feet]
    hj = [j.z - g for _, _, feet, g, _a in rows for a, j in feet]
    print(f"{TAG} Füße: Ballen über dem Boden – Fantasy tiefster {min(hfp):+.1f} / mittel {sum(hfp) / len(hfp):+.1f} cm, Jess tiefster {min(hj):+.1f} / mittel {sum(hj) / len(hj):+.1f} cm")
    slide_fp, slide_j = [], []
    for (t0, v0, _b0, _g0, f0), (t1, v1, _b1, _g1, f1) in zip(walk, walk[1:]):   # Fußgelenke
        if v1 < 150.0 or t1 - t0 <= 1e-3:
            continue
        for (a0, j0), (a1, j1) in zip(f0, f1):
            vj = ((j1.x - j0.x) ** 2 + (j1.y - j0.y) ** 2) ** 0.5 / (t1 - t0)
            # Fußtempo Fantasy gegen Jess in jedem Bild: Jess-Schritte passen zum Lauftempo (keine rutschenden Füße), eine andere
            # Schrittweite des Fantasy-Modells zeigt sich als Tempo-Unterschied der Füße
            slide_j.append(vj)
            slide_fp.append(abs(((a1.x - a0.x) ** 2 + (a1.y - a0.y) ** 2) ** 0.5 / (t1 - t0) - vj))
    mean_slide = sum(slide_fp) / len(slide_fp) if slide_fp else -1.0
    ad = [((a.x - j.x) ** 2 + (a.y - j.y) ** 2) ** 0.5 for _, _, _b, _g, ank in rows for a, j in ank]
    az = [a.z - j.z for _, _, _b, _g, ank in rows for a, j in ank]
    print(f"{TAG} Füße: Fußgelenk Fantasy gegen Jess – waagrecht mittel {sum(ad) / len(ad):.1f} cm (min {min(ad):.1f}, max {max(ad):.1f}), Höhe mittel {sum(az) / len(az):+.1f} cm")
    print(f"{TAG} Füße: {len(rows)} Bilder beim Laufen (von {len(walk)}) – Ballen Fantasy gegen Jess: Höhe mittel {sum(dz) / len(dz):+.1f} cm, "
          f"tiefster {min(dz):+.1f} cm; Fußtempo weicht vom Jess-Fuß ab: im Mittel {mean_slide:.0f} cm/s ({len(slide_fp)} Messungen)")
    # Stand (Bandit steht vor dem Loslaufen): Fantasy-Ballen so hoch wie die Jess-Ballen (vorher 04.10.: Becken 20 cm zu tief,
    # Knöchel -6 cm, Ballen -12 cm). Laufen: die längere Fußspitze des Fantasy-Modells (20 statt 13 cm) taucht beim Abdrücken
    # kurz ein – höchstens 10 cm (vorher 14).
    idle = [r for r in st["ft"] if r[1] < 10.0]
    if len(idle) < 5:
        err(f"Füße: zu wenig Bilder im Stand ({len(idle)})")
    else:
        fi = sum(a.z - g for _, _, feet, g, _a in idle for a, j in feet) / (2 * len(idle))
        ji = sum(j.z - g for _, _, feet, g, _a in idle for a, j in feet) / (2 * len(idle))
        print(f"{TAG} Füße: im Stand Ballen Fantasy {fi:+.1f} cm, Jess {ji:+.1f} cm über dem Boden")
        if abs(fi - ji) > 3.0:
            err(f"Füße im Stand {fi - ji:+.1f} cm gegen die Jess-Füße (Boden: Fantasy {fi:+.1f}, Jess {ji:+.1f} cm)")
    if min(hfp) < -10.0:
        err(f"Füße tauchen beim Laufen in den Boden (Fantasy-Ballen bis {min(hfp):+.1f} cm, Jess {min(hj):+.1f} cm)")
    if not slide_fp:
        err("Füße: kein Fußtempo gemessen")
    elif mean_slide > 30.0:
        err(f"Schritte passen nicht zum Lauftempo (Fantasy-Fuß im Mittel {mean_slide:.0f} cm/s schneller/langsamer als der Jess-Fuß)")
    calm_all()


def ms_check():
    # Diagnose: Körpermaße Fantasy gegen Jess im Stand (Beinlänge, Beckenhöhe über dem Boden)
    b = bandit()
    fp = [m for m in b.get_components_by_class(unreal.SkeletalMeshComponent) if m.component_has_tag("AshBanditMesh")][0]
    jess = b.get_editor_property("Mesh")
    g = b.get_actor_location().z - b.get_editor_property("CapsuleComponent").get_scaled_capsule_half_height()
    for name, m in (("Fantasy", fp), ("Jess", jess)):
        L = lambda a, c: (m.get_socket_location(a) - m.get_socket_location(c)).length()
        print(f"{TAG} Maße {name}: Becken {m.get_socket_location('pelvis').z - g:.1f} cm über Boden, Oberschenkel {L('thigh_l', 'calf_l'):.1f}, "
              f"Unterschenkel {L('calf_l', 'foot_l'):.1f}, Fuß {L('foot_l', 'ball_l'):.1f}, Knöchel {m.get_socket_location('foot_l').z - g:.1f} cm über Boden, "
              f"Ballen {m.get_socket_location('ball_l').z - g:.1f} / Zehe {m.get_socket_location('ball_l').z - m.get_socket_location('foot_l').z:+.1f} zum Knöchel, Kopf {m.get_socket_location('head').z - g:.1f}")


# ---------- Pfeile (Nacht 06.10., Handtest g8: „Bogenschütze trifft selten“) ----------
# Bogenschütze 12 m vor dem stehenden Spieler (außerhalb ThreatDistance 9 m, innerhalb RangeDistance 20 m: steht und schießt).
# Jeder Pfeil: Abschussrichtung (Neigung), tiefster Punkt / Ende seiner Bahn gegen den Spieler.
def pf_start():
    calm_all()
    b = placed("Kampf_Bandit_Bogen")
    # 10.10.: Stelle im Kampf-Raum des Testgeländes mit freier Sicht und Laufwegen (alter Punkt lag hinter Testwand 053)
    # 01.11.: freie Fläche auf L_AshTests_V2, an der alten Stelle stehen jetzt Kiste und Schild direkt vor dem Schützen
    spot = unreal.Vector(6500.0, 1500.0, 100.0)
    b.set_actor_location(spot, False, False)
    b.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0), False)
    host().set_actor_location(spot + unreal.Vector(0.0, 1200.0, 0.0), False, False)
    b.spawn_default_controller()
    hit(b, host(), 1.0)
    refill_host(host())
    st["pf"], st["drops"], st["hp_last"], st["watch"] = {}, [], host().get_editor_property("Health"), True


def pf_diag():
    # Messwerte Bogenschütze (10.10., Befund: schießt nicht): Ziel/Fokus, Waffe in der Hand, laufende Montage, Abstand
    b = placed("Kampf_Bandit_Bogen")
    c = b.get_controller()
    att = [a.get_class().get_name() for a in b.get_attached_actors()]
    mesh = b.get_editor_property("mesh")
    ai = mesh.get_anim_instance() if mesh else None
    mont = ai.get_current_active_montage() if ai else None
    focus = c.get_focus_actor() if c else None
    keys = brain_info(b)
    import os
    # neue Actor-Klassen seit dem Start (Geschoss unter anderem Namen?)
    counts = {}
    for x in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor):
        n = x.get_class().get_name()
        counts[n] = counts.get(n, 0) + 1
    if "pf_cls0" not in st:
        st["pf_cls0"] = counts
    new = {k: v - st["pf_cls0"].get(k, 0) for k, v in counts.items() if v != st["pf_cls0"].get(k, 0)}
    print(f"{TAG} Bogen-Diagnose neue Actor-Klassen: {new}")
    bl = b.get_actor_location()
    for x in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor):
        n = x.get_class().get_name()
        if n in ("BP_Item_C", "BP_Ability_Launch_C") and x.get_name() not in st.setdefault("pf_seen", set()):
            st["pf_seen"].add(x.get_name())
            p = x.get_actor_location() - bl
            row = ""
            try:
                row = str(x.get_editor_property("ItemHandle").get_editor_property("row_name"))
            except Exception:
                pass
            own = x.get_owner().get_name() if x.get_owner() else None
            print(f"{TAG} Bogen-Diagnose neu: {n} {x.get_name()} Zeile {row} relativ zum Schützen ({p.x:.0f}, {p.y:.0f}, {p.z:.0f}), Besitzer {own}")
    d = (b.get_actor_location() - host().get_actor_location()).length()
    print(f"{TAG} Bogen-Diagnose t={st['t']:.0f}: Controller {c.get_class().get_name() if c else None}, Fokus {focus.get_name() if focus else None}, "
          f"Abstand {d:.0f}, angehängt {att}, Montage {mont.get_name() if mont else None}, Tafel {keys}")


def pf_watch():
    if "pf" not in st or st.get("pf_done"):
        return
    for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Actor):
        cn = a.get_class().get_name()
        if "Projectile" in cn or "Arrow" in cn:
            k = a.get_name()
            if k not in st["pf"]:
                bw = placed("Kampf_Bandit_Bogen")
                c = bw.get_controller()
                st["pf"][k] = {"cls": cn, "pts": [], "by": bw.get_actor_rotation().yaw, "cy": c.get_control_rotation().yaw if c else None,
                             "cp": c.get_control_rotation().pitch if c else None, "focus": (c.get_focus_actor().get_name() if c and c.get_focus_actor() else None),
                             "aim": bw.get_editor_property("AshAimArrows"), "cdir": unreal.MathLibrary.make_rot_from_x(host().get_actor_location() - bw.get_actor_location()).yaw, "tg": (bw.get_editor_property("TargetActor").get_name() if bw.get_editor_property("TargetActor") else None), "tgt": unreal.MathLibrary.make_rot_from_x(host().get_actor_location() - a.get_actor_location()).yaw}
            rec = st["pf"][k]
            rec["pts"].append((round(st["t"], 2), a.get_actor_location(), a.get_velocity()))


def pf_check():
    st["pf_done"], st["watch"] = True, False
    h = host().get_actor_location()
    print(f"{TAG} Pfeile: {len(st['pf'])} Geschosse, Treffer auf den Spieler {st['drops']}, Spieler bei z {h.z:.0f}")
    for k, r in list(st["pf"].items())[:8]:
        p0, v0 = r["pts"][0][1], r["pts"][0][2]
        pitch = unreal.MathLibrary.make_rot_from_x(v0).pitch if v0.length() > 1 else 0.0
        last = r["pts"][-1][1]
        horiz = ((last.x - p0.x) ** 2 + (last.y - p0.y) ** 2) ** 0.5
        print(f"{TAG} Pfeil {r['cls']}: Start z {p0.z - h.z:+.0f} cm (zur Spielermitte), Tempo {v0.length():.0f}, Neigung {pitch:+.1f}°, "
              f"Flug {horiz:.0f} cm, Ende z {last.z - h.z:+.0f}, Ende seitlich {abs(last.x - h.x):.0f} cm, Punkte {len(r['pts'])}")
        print(f"{TAG}   Richtung Pfeil {unreal.MathLibrary.make_rot_from_x(v0).yaw:.0f}°, zum Spieler {r['tgt']:.0f}°, Bogenschütze blickt {r['by']:.0f}°, "
              f"Controller {r['cy']}° Neigung {r['cp']}, Fokus {r.get('focus')}, zielen {r.get('aim')}, Ziel {r.get('tg')}")
    # Grenze: ESRPG streut jeden KI-Schuss absichtlich um bis zu ±5° (BP_AIController_*.GetAccuracyVariables_BPI 5/5), dazu
    # Abstand Bogen–Körpermitte -> höchstens 6°. Vorher (ohne Ziel-Blick, Pfeil folgt der weich drehenden Figur): 4–17°, erster
    # Pfeil 158° daneben (Figur noch nicht zum Ziel gedreht)
    # Fix-Prüfung: Controller-Blick liegt auf dem Spieler (Fokus) und der Pfeil weicht davon höchstens um die ESRPG-Streuung ab
    offs = [abs((unreal.MathLibrary.make_rot_from_x(r["pts"][0][2]).yaw - r["cy"] + 180.0) % 360.0 - 180.0) for r in st["pf"].values() if r["pts"][0][2].length() > 1 and r["cy"] is not None]
    unfocused = [r.get("focus") for r in st["pf"].values() if r.get("focus") != host().get_name()]
    print(f"{TAG} Pfeile: Abweichung vom Controller-Ziel {[round(o, 1) for o in offs]}°, ohne Fokus auf dem Spieler: {unfocused}")
    # 10.10.: ein fliegender Pfeil genügt – an der Stelle im Kampf-Raum hält der Schütze erst Abstand und schießt in 18 s ein- bis
    # viermal; geprüft wird das Zielen, nicht die Schussrate. Kein Pfeil = Fehler (so fiel der Bogen-Fehler vom 07.10. auf)
    if len(offs) < 1:
        err(f"Pfeile: kein fliegender Pfeil in 18 s")
    elif max(offs) > 5.5:
        err(f"Pfeile weichen vom Ziel-Blick ab ({max(offs):.1f}°, erwartet ≤ 5,5°: ESRPG-Streuung 5°)")
    if unfocused:
        err(f"Bogenschütze schießt ohne Blick aufs Ziel (Fokus {unfocused})")
    # Nachlauf des Blicks: Controller-Richtung gegen Richtung Schütze -> Spieler beim Schuss (vorher bis 17°: weiche ESRPG-Drehung)
    lag = [abs((r["cy"] - r["cdir"] + 180.0) % 360.0 - 180.0) for r in st["pf"].values() if r.get("cdir") is not None and r["cy"] is not None]
    print(f"{TAG} Pfeile: Blick-Nachlauf beim Schuss {[round(x, 1) for x in lag]}°")
    if lag and max(lag) > 1.5:
        err(f"Bogenschütze blickt beim Schuss nicht aufs Ziel (Nachlauf bis {max(lag):.1f}°, erwartet ≤ 1,5°)")
    calm_all()


# ---------- Ansturm abbrechen (Review 06.10.: Flucht/Parieren mitten im Ansturm) ----------
def cx_comp():
    return [x for x in placed("Kampf_Bandit_Chef").get_components_by_class(unreal.ActorComponent) if x.get_name().startswith("AshBandit")][0]


def cx_wait_charge(label):
    def f():
        st["cx_state"] = cx_comp().get_editor_property("ChargeState")
        print(f"{TAG} {label}: Ansturm-Phase vor dem Eingriff {st['cx_state']}")
        if st["cx_state"] == 0:
            err(f"{label}: Anführer stürmt nicht (Voraussetzung)")
    return f


def cxf_wound():
    c = placed("Kampf_Bandit_Chef")
    hit(c, host(), c.get_editor_property("Health") - 30.0)   # unter 25 % von 180 -> Flucht


def cxf_check():
    c, comp = placed("Kampf_Bandit_Chef"), cx_comp()
    ctrl = c.get_controller()
    foc = ctrl.get_focus_actor() if ctrl else None
    acc = c.get_editor_property("CharacterMovement").get_editor_property("max_acceleration")
    print(f"{TAG} Ansturm+Flucht: flieht {comp.get_editor_property('Fleeing')}, Phase {comp.get_editor_property('ChargeState')}, "
          f"Beschleunigung {acc:.0f}, Fokus {foc.get_name() if foc else None}")
    if comp.get_editor_property("ChargeState") != 0 or acc > 1500.0 or foc is not None:
        err("Flucht im Ansturm: Sturm nicht beendet (Phase/Beschleunigung/Blick hängen)")
    calm_all()


def cxp_parry():
    cx_comp().call_method("Stagger", (1.5,))
    st["cxp_t"] = st["t"]


def cxp_check():
    c, comp = placed("Kampf_Bandit_Chef"), cx_comp()
    print(f"{TAG} Ansturm pariert: Phase {comp.get_editor_property('ChargeState')}, KI an {c.get_editor_property('IsEnabledAI')}, "
          f"{st['t'] - st['cxp_t']:.1f} s nach dem Parieren")
    if comp.get_editor_property("ChargeState") != 0:
        err("Parieren im Ansturm bricht ihn nicht ab")
    if c.get_editor_property("IsEnabledAI"):
        err("Parieren im Ansturm: KI läuft während des Taumelns (1,5 s) weiter")
    calm_all()


# Teile laufen je in einer eigenen frischen Play-Sitzung (Banditen alarmieren sich im 30-m-Umkreis gegenseitig und ESRPG
# behält Ziele/Feindlisten – in einer gemeinsamen Sitzung verfälschten sich die Teile, 03.10.). Zeiten relativ zum Start (4 s).
# Aufruf eines Teils: Tools/run_check.sh "Tools/check_bandits.py rollen_nah" ASH-BANDITCHECK; alle: Tools/check_bandits_all.sh
PARTS = {
    "ki": [(0.0, k_start), (0.5, k_hit), (3.5, k_check)],
    "aussehen": [(0.0, v_idle), (0.5, v_walk_start), (1.6, v_walk)],
    "werte": [(0.0, w_values), (0.2, w_sight_start), (4.2, w_sight_check), (4.5, w_friend_hit), (5.7, w_friend_check)],
    "rollen_nah": [(0.0, r_roles), (0.2, dmg_start("Kampf_Bandit_A", unreal.Vector(2000.0, 1000.0, 100.0))),
                   (6.2, dmg_check("Kampf_Bandit_A", 14.0, 22.0, 90.0))],
    "rollen_chef": [(0.0, dmg_start("Kampf_Bandit_Chef", unreal.Vector(1000.0, 1000.0, 100.0))),
                    (6.0, chef_check)],
    "ausholen": [(0.0, at_start), (10.0, at_check)],
    "fuesse": [(0.0, ft_start()), (4.0, ft_check)],
    "fuesse_chef": [(0.0, ft_start("Kampf_Bandit_Chef")), (4.0, ft_check)],
    "fuesse_bogen": [(0.0, ft_start("Kampf_Bandit_Bogen", 2600.0)), (5.0, ft_check)],
    "masse": [(0.5, ms_check)],
    "pfeile": [(0.0, pf_start), (0.2, pf_diag), (0.5, pf_diag), (3.0, pf_diag), (5.0, pf_diag), (7.0, pf_diag), (9.0, pf_diag), (11.0, pf_diag), (18.0, pf_check)],   # 10.10.: 18 s – an der Stelle im Kampf-Raum weicht er erst zurück,
    "bogen": [(0.0, bow_start), (12.2, bow_check)],
    "taumeln": [(0.0, s_hit1), (0.5, s_hit2), (3.5, s_hit3), (4.0, p_start), (5.1, p_parry), (5.8, p_during), (7.3, p_after)],
    "flucht": [(0.0, f_start), (1.2, f_wound), (9.2, f_check), (9.7, f_dead)],   # 01.11.: erst 4 s betäubt + 0,85 s Aufstehen, dann Flucht
    "alarm": [(0.0, a_start), (1.0, a_hit), (2.5, a_check)],
    "ansturm": [(0.0, c_start), (6.0, c_check)],
    "ansturm_flucht": [(0.0, c_start), (0.6, cx_wait_charge("Ansturm+Flucht")), (0.65, cxf_wound), (1.5, cxf_check)],
    "ansturm_pariert": [(0.0, c_start), (0.9, cx_wait_charge("Ansturm pariert")), (1.0, cxp_parry), (1.8, cxp_check)],
    "verteilen": [(0.0, sp_start), (0.5, sp_aggro), (3.0, sp_peek), (5.0, sp_peek), (7.0, sp_peek), (9.0, sp_peek), (11.0, sp_peek), (12.0, sp_check)],   # Umlaufen zum Ring-Platz dauert bis ca. 8 s, danach je Bandit ein Schlag alle 3 s
    "fluss": [(0.0, fl_start), (0.5, sp_aggro), (5.0, fl_move), (11.0, fl_check)],
}
WANT = [a for a in sys.argv[1:] if a in PARTS] or list(PARTS)
STEPS, t0 = [], 4.0
for name in WANT:
    STEPS += [(t0 + dt, fn) for dt, fn in PARTS[name]]
    t0 = STEPS[-1][0] + 0.5
STEPS.append((t0, None))
print(f"{TAG} Teile {WANT}")


def tick(dt):
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: lief der Editor im Hintergrund mit ca. 3 Bildern/s, zählte die
    # Slate-Zeit 4 s, während im Spiel 10,7 s vergingen – Schläge wirkten 2,7-mal so schnell, „verteilen“ war Glückssache)
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        gt = unreal.GameplayStatics.get_time_seconds(worlds()[0])
        if "gt0" not in st:
            st["gt0"] = gt - st["t"]
        st["t"] = gt - st["gt0"]
    else:
        st["t"] += dt
    if les.is_in_play_in_editor() and st["t"] > 3.0:
        try:
            dmg_watch()
            c_watch()
            fl_watch()
            at_watch()
            sp_att_watch()
            w_sight_watch()
            ft_watch()
            pf_watch()
        except Exception as e:
            err(f"Schaden-Messung: {e}")
            st["watch"] = False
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
        err(f"Ausnahme: {e} in {fn.__name__ if fn else 'Ende'} – " + " / ".join(l.strip() for l in traceback.format_exc().splitlines()[-4:-1]))
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
