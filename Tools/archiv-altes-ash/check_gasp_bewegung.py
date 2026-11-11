# GASP-Bewegung als Mischform (Plan 2026-10-11-gasp-bewegung-mischform), entstanden aus check_gasp_spike.py (Zweig spike-gasp).
# Teil "grundlage" = Probe-Teil "laufen" mit BP_AshSpike_GASPChar (Task 1/2).
# Teil "laufen" (1 Spieler): 3 s vorwärts gehen, stehen, Schwerthieb (UpperBody), Trinken (UpperBody), Rolle (AC_AshDodge).
# Gemessen: Puppe (GASP, versteckt) bewegt sich, MetaHuman-Körper folgt ihr (Fußhöhe schwingt mit), Hieb/Trinken/Rolle
# laufen über die Bewegung (Hand weicht von der Puppe ab), Bilder/s. Vergleich "normal": dieselbe Runde mit der normalen Figur.
# Aufruf: Tools/run_check.sh "Tools/check_gasp_bewegung.py grundlage" ASH-GASPBEW   (Editor offen, kein Play, L_AshTests_V2 geladen)
# Die Figurenwahl wird nur für den Lauf an BP_AshGameInstance umgestellt und sofort nach dem Start zurückgesetzt.
import json
import sys
import unreal

TAG = "ASH-GASPBEW"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
PART = sys.argv[1] if len(sys.argv) > 1 else "grundlage"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen")
    les.load_level(MAP)
_spike = unreal.load_asset("/Game/Ash/Dev/Spike/GASP/BP_AshSpike_GASPChar")   # Probe-Figur am 14.10. gelöscht (Git-Verlauf); nur alte Teile brauchten sie
SPIKE = _spike.generated_class() if _spike else None
NORMAL = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
# Teile *_bew (Plan 2026-10-12-eigene-bewegung): echte Figur ohne GASP-Puppe, Bewegung aus ABP_AshBewegung (Linked Anim Graph)
BEW = PART.endswith("_bew")
WANT = NORMAL if PART in ("normal", "lenken_normal", "wasser_normal", "haltung_normal", "kampf_normal", "wasser_neu_normal") or PART.endswith("_figur") or BEW else SPIKE
if PART in ("animtest_bew", "animtest_bild_bew", "animtest_diag_bew", "animtest_alle_bew", "animtest_stand_bild_bew"):   # 24.10. Test-Figur für Schwert-Animationssätze (Tools/anim_testsaetze.py, add_animtest.mjs)
    WANT = unreal.load_asset("/Game/Ash/Dev/AnimTest/BP_AshAnimTestFigur").generated_class()
# 20.10.: Teile mit der Spike-Figur (grundlage, laufen …) sind veraltet – die Figur ist seit 14.10. gelöscht
if WANT == SPIKE and _spike is None:
    raise SystemExit(f"{PART}: veraltet – die Spike-Figur ist seit 14.10. gelöscht; es laufen nur die Teile *_normal, *_figur und *_bew (z. B. normal)")
# Teile *_figur (Task 4+): echte Spielfigur mit Mischform -> dieselben GASP-Erwartungen wie bei der Probe-Figur
GASP_FIG = WANT == SPIKE or PART.endswith("_figur")
# Task 3: Probe-Figur, Körper aber mit der echten Kopie ABP_AshPlayer_MH (Klasse nur für den Lauf am Bauteil gesetzt)
NEW_ABP_PARTS = ("haltung", "kampf", "wasser_neu")
NEW_ABP = unreal.load_asset("/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH").generated_class()
# Testwerte auf Klassen-Standardwerten ohne Benachrichtigung: sonst markiert schon das Setzen das Paket als ungespeichert (Weitergabe an abgeleitete Klassen läuft trotzdem)
NIE = unreal.PropertyAccessChangeNotifyMode.NEVER
GI = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance").generated_class())
OLD_CLASS = GI.get_editor_property("PlayerCharacterClass")
DODGE = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshDodge").generated_class()
RET = "/Game/Ash/Characters/Animations/Retargeted"
SPOT = unreal.Vector(600.0, -1300.0, 120.0)
st = {"t": 0.0, "i": 0, "errs": [], "walk": False, "trace": [], "dts": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def world():
    # Wirt zuerst (hat den Spielmodus) – bei 2 Spielern ist die Reihenfolge der Play-Welten sonst zufällig
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def pawn():
    return unreal.GameplayStatics.get_player_controller(world(), 0).get_controlled_pawn()


def schicht_ai(mesh):
    # Teilprojekt A: Haltung/Schwimmen/ESRPG-Zustände liegen in der Jess-Schicht (Linked Anim Graph, Tag AshJessSchicht)
    ai = mesh.get_anim_instance()
    li = ai.get_linked_anim_graph_instance_by_tag("AshJessSchicht") if ai else None
    return li or ai

def zieh_montage(ai):
    # Halterungen (13.10.): Zieh-/Wegsteck-Animation läuft als Montage (AC_AshHolster) -> Name der Paket-Animation oder None
    m = ai.get_current_active_montage() if ai else None
    if not m:
        return None
    try:
        a = m.get_editor_property("slot_anim_tracks")[0].get_editor_property("anim_track").get_editor_property("anim_segments")[0].get_editor_property("anim_reference")
    except Exception:
        return None
    # Bogen (13.10.): Zieh-Animationen Bow_*_TakeUp/HideUp statt AS_Equip_* (Bogen-Kapitel 17.10.: Prüfung war seit 13.10. alt-rot)
    return a.get_name() if a and ("quip" in a.get_name() or "TakeUp" in a.get_name() or "HideUp" in a.get_name()) else None


def zieh_aktiv(ai):
    # Zieh-Animation aktiv: Montage der Halterung oder (früher) Zustand mit Prüf-Marke AshZiehen
    return bool(zieh_montage(ai)) or ai.was_anim_notify_state_active_in_any_state(unreal.AnimNotifyState_TimedParticleEffect)



def puppet(p):
    c = p.get_components_by_tag(unreal.SkeletalMeshComponent, "GASPPuppet")
    return c[0] if c else None


def setup():
    GI.set_editor_property("PlayerCharacterClass", OLD_CLASS, NIE)   # sofort zurück, die Figur ist schon erzeugt
    p = pawn()
    print(f"{TAG} Figur {p.get_class().get_name()}, Körper-ABP {p.get_editor_property('mesh').get_anim_instance().get_class().get_name()}")
    if p.get_class() != WANT:
        err(f"falsche Figur {p.get_class().get_name()}")
    pp = puppet(p)
    if GASP_FIG:
        if not pp or not pp.get_anim_instance():
            err("Puppe ohne Animation")
        else:
            bai = p.get_editor_property("mesh").get_anim_instance()
            try:
                print(f"{TAG} Körper-ABP findet Puppe: {bai.get_editor_property('Puppet')}")
            except Exception as e:
                print(f"{TAG} Körper-ABP Puppe nicht lesbar: {e}")
            print(f"{TAG} Puppe {pp.get_skinned_asset().get_name()} ABP {pp.get_anim_instance().get_class().get_name()} sichtbar {pp.is_visible()} versteckt {pp.get_editor_property('hidden_in_game')}")
    if BEW:
        if pp:
            err("GASP-Puppe noch an der Figur")
        bai = p.get_editor_property("mesh").get_anim_instance()
        linked = bai.get_linked_anim_graph_instance_by_tag("AshJessSchicht")
        print(f"{TAG} Figur-ABP {bai.get_class().get_name()}, Jess-Schicht {linked.get_class().get_name() if linked else None}, "
              f"Haltung {schicht_ai(p.get_editor_property('mesh')).get_editor_property('AshHaltung')}, Paket einhändig {bai.get_editor_property('Is One Handed') if 'Figur' in bai.get_class().get_name() else '-'}")
        if "ABP_AshFigur" not in bai.get_class().get_name() or not linked or "ABP_AshJessSchicht" not in linked.get_class().get_name():
            err("Figur läuft nicht mit ABP_AshFigur + Jess-Schicht")
    if PART in NEW_ABP_PARTS:
        p.get_editor_property("mesh").set_anim_instance_class(NEW_ABP)
        print(f"{TAG} Körper-ABP für den Lauf: {p.get_editor_property('mesh').get_anim_instance().get_class().get_name()}")
    if PART == "lenken_reihe" and pp:   # Versuch: Puppe rechnet vor dem Körper (sonst nimmt der Körper die Pose vom letzten Bild)
        p.get_editor_property("mesh").add_tick_prerequisite_component(pp)
        print(f"{TAG} Reihenfolge: Körper wartet auf die Puppe")
    p.set_actor_location(SPOT, False, True)
    # Kamera schaut nach +X, gelaufen wird nach +Y: GASP-Art dreht die Figur in Laufrichtung (Gier ~90), ESRPG zur Kamera (~0)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    p.call_method("ChangeEnergy", (1000.0, False))


def pose():
    # im Stand: Höhe von Becken und Fußballen über dem Boden (Kapsel-Unterkante), Fußneigung (Zehe tiefer als Knöchel = abgeknickt)
    p = pawn()
    body = p.get_editor_property("mesh")
    cap = p.get_editor_property("capsule_component")
    ground = p.get_actor_location().z - cap.get_scaled_capsule_half_height()
    pel = body.get_socket_location("pelvis").z - ground
    ball = min(body.get_socket_location("ball_l").z, body.get_socket_location("ball_r").z) - ground
    tilt = body.get_socket_location("foot_l").z - body.get_socket_location("ball_l").z
    print(f"{TAG} Stand: Becken {pel:.1f} cm, Fußballen {ball:.1f} cm über dem Boden, Knöchel {tilt:.1f} cm über dem Ballen")
    root = body.get_socket_location("root").z - ground
    print(f"{TAG} Stand: Wurzel {root:.1f} cm, Knie l {body.get_socket_location('calf_l').z - ground:.1f}, Fuß l {body.get_socket_location('foot_l').z - ground:.1f}, "
          f"Ballen l/r {body.get_socket_location('ball_l').z - ground:.1f}/{body.get_socket_location('ball_r').z - ground:.1f}")
    if BEW:
        h = schicht_ai(body).get_editor_property("AshHaltung")
        seq = unreal.load_asset(f"/Game/Ash/Characters/Animations/Bewegung/MH/AS_{ {1: '1H', 2: '2H'}.get(h, 'BH') }_Idle_Seq_MH")
        li = body.get_anim_instance()   # Teilprojekt A: das Paket-ABP ist der Körper selbst
        vals = {}
        for v in ("GroundSpeed(Length)", "Is In Air", "Should Move", "Is Locomotion", "Current Weapon", "AshIsCrouching", "Velocity"):
            try:
                vals[v] = li.get_editor_property(v)
            except Exception as e:
                vals[v] = f"? {e}"[:60]
        print(f"{TAG} Bewegungs-ABP Werte {vals}, Schwimmen {schicht_ai(body).get_editor_property('IsSwimming')}")
        print(f"{TAG} Haltung {h}, Stance {schicht_ai(body).get_editor_property('Stance')}, Vergleich mit {seq.get_name()}")
        def cz(bone):
            xf = unreal.Transform()
            for n in reversed(list(unreal.AnimationLibrary.find_bone_path_to_root(seq, bone))):
                xf = unreal.MathLibrary.compose_transforms(unreal.AnimationLibrary.get_bone_pose_for_time(seq, n, 0.0, False), xf)
            return xf.translation.z
        comp = {b: body.get_socket_transform(b, unreal.RelativeTransformSpace.RTS_COMPONENT).translation.z for b in ("pelvis", "thigh_l", "calf_l", "foot_l", "ball_l")}
        print(f"{TAG} Vergleich Komponente/Animation: " + ", ".join(f"{b} {comp[b]:.1f}/{cz(b):.1f}" for b in comp) +
              f"; Körper-Mesh z {body.get_editor_property('relative_location').z:.1f}, Maßstab {body.get_editor_property('relative_scale3d').z:.2f}")
    st["pose"] = (pel, ball, tilt)
    if ball < -2.0:
        err(f"Fuß steckt {-ball:.1f} cm im Boden")


def duck():
    pawn().crouch(False)


def duck_end():
    p = pawn()
    body = p.get_editor_property("mesh")
    pel = body.get_socket_location("pelvis").z - (p.get_actor_location().z - p.get_editor_property("capsule_component").get_scaled_capsule_half_height())
    print(f"{TAG} Ducken: Kapsel geduckt {p.get_editor_property('CharacterMovement').is_crouching()}, Becken {pel:.1f} cm (stehend {st['pose'][0]:.1f})")
    ai = schicht_ai(body)
    try:
        print(f"{TAG} Ducken: Haltung {ai.get_editor_property('Stance')}, ESRPG-Haltungsschicht {ai.get_editor_property('AshUseStanceLayer')}, "
              f"Montage {ai.get_editor_property('IsMontagePlaying')}")
    except Exception:
        pass
    pp = puppet(p)
    if pp:
        g = p.get_actor_location().z - p.get_editor_property("capsule_component").get_scaled_capsule_half_height()
        print(f"{TAG} Ducken: Puppe Becken {pp.get_socket_location('pelvis').z - g:.1f} cm, Fuß Körper-Puppe "
              f"{(body.get_socket_location('foot_l') - pp.get_socket_location('foot_l')).length():.1f} cm")
    p.un_crouch(False)
    if st["pose"][0] - pel < 15.0:
        err(f"Ducken wirkt nicht auf den Körper (Becken nur {st['pose'][0] - pel:.1f} cm tiefer)")


def walk_on():
    st["walk"] = True
    st["start"] = pawn().get_actor_location()
    st["trace"] = []
    st["dts"] = []


def walk_off():
    st["walk"] = False
    p = pawn()
    d = (p.get_actor_location() - st["start"]).length()
    fps = len(st["dts"]) / max(sum(st["dts"]), 1e-3)
    tr = st["trace"]
    bz = [x[0] for x in tr]
    pz = [x[1] for x in tr if x[1] is not None]
    gap = [x[2] for x in tr if x[2] is not None]
    amp_b = (max(bz) - min(bz)) if bz else 0.0
    amp_p = (max(pz) - min(pz)) if pz else 0.0
    print(f"{TAG} gehen: {d:.0f} cm in 3 s, {fps:.0f} Bilder/s; Fußhöhe Körper schwingt {amp_b:.1f} cm, Puppe {amp_p:.1f} cm; "
          f"Abstand Fuß Körper-Puppe Mittel {sum(gap) / len(gap) if gap else 0:.1f} cm, max {max(gap) if gap else 0:.1f} cm")
    st["walk_fps"] = fps
    yaw = p.get_actor_rotation().yaw
    print(f"{TAG} Blickrichtung Figur nach dem Gehen: {yaw:.0f}° (Kamera 0°, Laufrichtung 90°)")
    if (GASP_FIG or BEW) and abs(yaw - 90.0) > 20.0:
        err(f"Probe-Figur dreht nicht in Laufrichtung ({yaw:.0f}°)")
    if d < st.get("walk_min", 300):
        err(f"nur {d:.0f} cm gegangen")
    if amp_b < st.get("swing_min", 5.0):
        err(f"Körper-Fuß hebt sich kaum ({amp_b:.1f} cm) – Beine bewegen sich nicht")
    if GASP_FIG and gap and max(gap) > 25.0:
        err(f"Körper-Fuß bis {max(gap):.0f} cm neben dem Puppen-Fuß – Umrechnung stimmt nicht")


def montage(anim, slot):
    def fn():
        p = pawn()
        ai = p.get_editor_property("mesh").get_anim_instance()
        a = unreal.load_asset(f"{RET}/{anim}")
        st["mont"] = ai.play_slot_animation_as_dynamic_montage(a, slot, 0.15, 0.15, 1.0, 1, -1.0, 0.0)
        st["mont_name"] = f"{anim} in {slot}"
        st["hand"] = []
    return fn


def montage_end():
    m = st.pop("mont", None)
    h = st.pop("hand", [])
    moved = (max(h) - min(h)) if h else 0.0
    print(f"{TAG} {st['mont_name']}: Montage gestartet {m is not None}, rechte Hand bewegt sich {moved:.0f} cm (im Körper-Raum)")
    if m is None or moved < 15.0:
        err(f"{st['mont_name']} wirkt nicht (Hand {moved:.0f} cm)")


def roll():
    # wie check_dodge_release: Richtungstaste (rechts) halten, dann rollen
    pawn().get_component_by_class(DODGE).call_method("QueueDodge", (unreal.Vector2D(1.0, 0.0),))


def roll_end():
    st["hold_right"] = False
    d = (pawn().get_actor_location() - st.pop("roll0")).length()
    print(f"{TAG} Rolle: {d:.0f} cm")
    if d < st.get("roll_min", 350):   # Handtest 12.10.: Rolle weiter (vorher 250; gehalten ohne Rolle ~110 cm in 1,5 s)
        err(f"Rolle nur {d:.0f} cm")


def watch(dt):
    p = pawn()
    if not p:
        return
    body = p.get_editor_property("mesh")
    if st["walk"]:
        p.add_movement_input(unreal.Vector(0.0, 1.0, 0.0), 1.0, False)
        st["dts"].append(dt)
        base = p.get_actor_location().z
        bf = body.get_socket_location("foot_l")
        pp = puppet(p)
        pf = pp.get_socket_location("foot_l") if pp else None
        st["trace"].append((bf.z - base, (pf.z - base) if pf else None, ((bf - pf).length()) if pf else None))
    if st.get("sprint"):
        p.add_movement_input(unreal.MathLibrary.get_forward_vector(unreal.Rotator(roll=0.0, pitch=0.0, yaw=p.get_control_rotation().yaw)), 1.0, False)
    if st.get("hold_right"):
        yaw = p.get_control_rotation().yaw
        p.add_movement_input(unreal.MathLibrary.get_right_vector(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)), 1.0, False)
    if "zug" in st:   # Laufen relativ zur Kamera (Grad, 90 = rechts) – Pivot-Prüfung
        p.add_movement_input(unreal.MathLibrary.get_forward_vector(unreal.Rotator(roll=0.0, pitch=0.0, yaw=p.get_control_rotation().yaw + st["zug"])), 1.0, False)
    if "lenk" in st:
        lenk_watch(p, body, dt)
    hand_watch(body)
    run_watch(p, body)
    steps_watch()
    koop_watch()
    if st.get("runter"):   # wie ESRPG CheckSwimming bei gehaltener Tauch-Taste (Strg): AddMovementInput (0, 0, -1)
        p.add_movement_input(unreal.Vector(0.0, 0.0, -1.0), 1.0, False)
    if "raus" in st:
        p.add_movement_input(unreal.Vector(st["raus"], 0.0, 0.0), 1.0, False)
        cap = p.get_editor_property("capsule_component")
        hit = unreal.SystemLibrary.line_trace_single(world(), p.get_actor_location(), p.get_actor_location() - unreal.Vector(0, 0, 600),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [p], unreal.DrawDebugTrace.NONE, True)
        above = p.get_actor_location().z - cap.get_scaled_capsule_half_height() - (hit.to_tuple()[4].z if hit else 0.0)
        st["raus_log"].append((st["t"], str(p.get_movement_component().get_editor_property("movement_mode")).split(".")[-1][:12], p.get_actor_location().x, above))
    if "hand" in st:
        # Hand relativ zum Becken: unabhängig vom Ort der Figur
        st["hand"].append((body.get_socket_location("hand_r") - body.get_socket_location("pelvis")).length())


def hold_right():
    st["roll0"] = pawn().get_actor_location()
    st["hold_right"] = True


# ---- Teil "lenken" (Handtest 2, S7even 11.10.): W halten + mit der Kamera lenken, dann W + schnell A/D wechseln.
# Je Bild: Gier Figur / Laufrichtung / Kamera, Dreh-Schalter der Figur, Fuß-Abstand Körper-Puppe -> wer dreht zur Kamera zurück?
def lenk_on(mode):
    def fn():
        st["lenk"], st["lenk_t0"], st["lenk_log"], st["flags_seen"] = mode, st["t"], [], set()
    return fn


def lenk_off():
    mode, rows = st.pop("lenk"), st.pop("lenk_log")
    moving = [r for r in rows if r["speed"] > 150.0]
    skew = [r["skew"] for r in moving]
    gap = [r["gap"] for r in rows if r["gap"] is not None]
    back = sum(1 for s in skew if s > 100.0)
    print(f"{TAG} {mode}: {len(moving)} Bilder in Bewegung, Schiefe sichtbare Figur/Laufrichtung Mittel {sum(skew) / max(len(skew), 1):.0f}°, "
          f"max {max(skew, default=0):.0f}°, rückwärts (>100°) {back} Bilder; Fuß Körper-Puppe Mittel {sum(gap) / max(len(gap), 1):.1f}, max {max(gap, default=0):.0f} cm")
    print(f"{TAG} {mode}: Dreh-Schalter gesehen (zur Laufrichtung, Controller-Wunsch, Pawn-Gier, Drehrate): {sorted(st.pop('flags_seen'))}")
    for r in sorted(moving, key=lambda r: -r["skew"])[:5]:
        print(f"{TAG} {mode} schief t={r['t']:.2f}: Figur {r['ay']:.0f}° Lauf {r['vy']:.0f}° Kamera {r['cy']:.0f}° Schiefe {r['skew']:.0f}° Wurzel Puppe {r['pry']:.0f}° Körper {r['bry']:.0f}°")
    for r in sorted([r for r in rows if r["gap"] is not None], key=lambda r: -r["gap"])[:4]:
        print(f"{TAG} {mode} Fuß-Abstand t={r['t']:.2f}: {r['gap']:.0f} cm, Figur {r['ay']:.0f}° Wurzel Puppe {r['pry']:.0f}° Körper {r['bry']:.0f}° Tempo {r['speed']:.0f}")
    # Kamera-Lenken 90°/s: Laufrichtung hinkt bei GASPs Beschleunigung 800 nach (Probe 37°, Handtest 3 von S7even „ok“) -> 45°
    if skew and sum(skew) / len(skew) > (45.0 if mode == "kamera" else 25.0):
        err(f"{mode}: Figur läuft im Mittel {sum(skew) / len(skew):.0f}° schief zur Laufrichtung")
    if back:
        err(f"{mode}: {back} Bilder rückwärts")
    if gap and max(gap) > 25.0:
        err(f"{mode}: Körper-Fuß bis {max(gap):.0f} cm neben dem Puppen-Fuß (verzerrt)")


def lenk_watch(p, body, dt):
    t = st["t"] - st["lenk_t0"]
    ctrl = p.get_controller()
    cy = ctrl.get_control_rotation().yaw
    if st["lenk"] == "kamera":   # W halten, Kamera dreht 90°/s
        cy += 90.0 * dt
        ctrl.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=cy))
        side = 0.0
    else:                        # W halten, alle 0,25 s zwischen A und D wechseln
        side = 1.0 if int(t / 0.25) % 2 == 0 else -1.0
    cr = unreal.Rotator(roll=0.0, pitch=0.0, yaw=cy)
    p.add_movement_input(unreal.MathLibrary.get_forward_vector(cr), 1.0, False)
    if side:
        p.add_movement_input(unreal.MathLibrary.get_right_vector(cr), side, False)
    cmc = p.get_editor_property("CharacterMovement")
    flags = (cmc.get_editor_property("orient_rotation_to_movement"), cmc.get_editor_property("use_controller_desired_rotation"),
             p.get_editor_property("use_controller_rotation_yaw"), round(cmc.get_editor_property("rotation_rate").yaw))
    st["flags_seen"].add(flags)
    v = p.get_velocity()
    ay = p.get_actor_rotation().yaw
    vy = unreal.MathLibrary.deg_atan2(v.y, v.x)
    pp = puppet(p)
    gap = (body.get_socket_location("foot_l") - pp.get_socket_location("foot_l")).length() if pp else None
    pry = pp.get_socket_rotation("root").yaw if pp else 0.0   # Wurzel der Puppe (GASP dreht sie weich nach)
    bry = body.get_socket_rotation("root").yaw
    # sichtbare Blickrichtung = Körper-Wurzel (+90°, MetaHuman-Modell liegt um -90° gedreht); die Kapsel dreht GASP-Art sofort
    skew = abs((bry + 90.0 - vy + 180.0) % 360.0 - 180.0)
    st["lenk_log"].append({"t": t, "speed": (v.x ** 2 + v.y ** 2) ** 0.5, "ay": ay, "vy": vy, "cy": cy % 360.0, "skew": skew, "gap": gap,
                           "flags": flags, "pry": pry, "bry": bry})


STEPS = [(6.0, setup), (6.8, pose), (7.0, walk_on), (10.0, walk_off), (11.0, hold_right), (11.2, roll), (12.7, roll_end),
         (13.5, montage("A_Jess_Combat_OH_A1_MH", "UpperBody")), (15.0, montage_end),
         (15.5, montage("A_Jess_Drink_MH", "UpperBody")), (18.0, montage_end), (18.6, duck), (20.0, duck_end), (20.5, None)]

# ---- Teil "wasser" (Handtest 3, S7even 11.10.: „aus dem Wasser ans Land … ich stand erhöht“): Stand an Land messen,
# im tiefen Teil des Testbeckens schwimmen, zurück an Land, wieder messen (Becken/Fuß über dem Boden, Körper gegen Puppe, Modell-Versatz)
def deep_spot():
    w = world()
    m = unreal.GameplayStatics.get_all_actors_with_tag(w, "AshWaterTestCenter")[0].get_actor_location()
    water = unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume").generated_class()
    skip = list(unreal.GameplayStatics.get_all_actors_of_class(w, water)) + list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Character))
    deep = []
    for i in range(60):
        x = m.x - 1500.0 + 50.0 * i
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, m.y, m.z + 100.0), unreal.Vector(x, m.y, m.z - 1000.0),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, skip, unreal.DrawDebugTrace.NONE, True)
        if hit and m.z - hit.to_tuple()[4].z >= 250.0:
            deep.append(x)
    return unreal.Vector(deep[len(deep) // 2], m.y, m.z + 150.0) if deep else None


def stand_report(label):
    p = pawn()
    body = p.get_editor_property("mesh")
    cap = p.get_editor_property("capsule_component")
    ground = p.get_actor_location().z - cap.get_scaled_capsule_half_height()
    pp = puppet(p)
    pel = body.get_socket_location("pelvis").z - ground
    ball = min(body.get_socket_location("ball_l").z, body.get_socket_location("ball_r").z) - ground
    pball = min(pp.get_socket_location("ball_l").z, pp.get_socket_location("ball_r").z) - ground if pp else 0.0
    hit = unreal.SystemLibrary.line_trace_single(world(), p.get_actor_location(), p.get_actor_location() - unreal.Vector(0, 0, 400),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [p], unreal.DrawDebugTrace.NONE, True)
    floor = (hit.to_tuple()[4].z if hit else ground)
    print(f"{TAG} {label}: Modus {str(p.get_movement_component().get_editor_property('movement_mode'))[-12:]}, Kapsel halb "
          f"{cap.get_scaled_capsule_half_height():.0f}, Kapsel-Unterkante über Boden {ground - floor:.1f} cm, Becken {pel:.1f}, Fußballen Körper {ball:.1f} / "
          f"Puppe {pball:.1f} cm, Modell-Versatz z {body.get_editor_property('relative_location').z:.1f}, Puppe-Versatz z "
          f"{pp.get_editor_property('relative_location').z if pp else 0:.1f}")
    st.setdefault("stand", {})[label] = (pel, ball, ground - floor)


def into_water():
    s = deep_spot()
    if not s:
        err("kein tiefer Teil im Testbecken gefunden")
        return
    pawn().set_actor_location(s, False, True)


def back_to_land():
    pawn().set_actor_location(SPOT, False, True)


def wasser_end():
    a, b = st["stand"].get("vorher"), st["stand"].get("nachher")
    if a and b:
        print(f"{TAG} Unterschied nach dem Wasser: Becken {b[0] - a[0]:+.1f} cm, Fußballen {b[1] - a[1]:+.1f} cm, Kapsel {b[2] - a[2]:+.1f} cm")
        if abs(b[1] - a[1]) > 4.0 or abs(b[2] - a[2]) > 4.0:
            err("Figur steht nach dem Wasser anders als vorher")


def swim_out(sign):
    def fn():
        st["raus"], st["raus_log"] = sign, []
    return fn


def swim_out_end():
    sign, rows = st.pop("raus"), st.pop("raus_log")
    changes = [r for i, r in enumerate(rows) if i == 0 or r[1] != rows[i - 1][1]]
    print(f"{TAG} rausschwimmen Richtung {'+' if sign > 0 else '-'}X: Moduswechsel " +
          ", ".join(f"t={r[0]:.1f} {r[1]} (x {r[2]:.0f}, Kapsel über Boden {r[3]:.0f})" for r in changes))
    stand_report("am Rand")


# ---- Task 3: Teile "haltung" (Fackel tragen beim Gehen), "kampf" (Schwerthieb über Slot Shooting, Block), "wasser_neu"
# Vergleichswerte der alten Figur (Teile *_normal) liegen in Saved/gasp_vergleich.json
import re
CMP = unreal.Paths.project_saved_dir() + "gasp_vergleich.json"


def pcm():
    pc = pawn().get_controller()
    return pc, [c for c in pc.get_components_by_class(unreal.ActorComponent) if "PlayerManager" in c.get_class().get_name()][0]


def slot_rows(c, n):
    out = []
    for k in range(n):
        try:
            m = re.search(r'RowName="([^"]*)"', c.call_method("GetItem", (k,)).export_text())
        except Exception:
            break
        out.append(m.group(1) if m and m.group(1) != "None" else "")
    return out


def equip(item):
    def fn():
        # Muster check_weapons.py: geben, in die Schnellleiste legen, Platz wählen
        p = pawn()
        next(c for c in p.get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater").call_method("DebugGiveItem", (item, 1))
        pc, man = pcm()
        inv, hb = pc.call_method("GetInventoryContainer_BPI"), man.get_editor_property("PlayerHotbar")
        if item not in slot_rows(hb, 12) and item in slot_rows(inv, 40):
            hb.call_method("TryAddItemFromContainer", (inv, slot_rows(inv, 40).index(item), True))
        hr = slot_rows(hb, 12)
        if item not in hr:
            err(f"{item} nicht in der Schnellleiste ({hr})")
            return
        st["slot"] = hr.index(item)
        man.call_method("TryToSelectHotbarSlot_Server", (st["slot"],))
    return fn


def hand_on():
    st["handrel"] = []


def hand_watch(body):
    # Hand relativ zum Becken in Figur-Richtung (vorne/seitlich/oben), damit auch eine andere Armhaltung bei gleichem Abstand auffällt
    if "handrel" in st:
        d = body.get_socket_location("hand_r") - body.get_socket_location("pelvis")
        yaw = unreal.MathLibrary.degrees_to_radians(body.get_owner().get_actor_rotation().yaw)
        c, s_ = unreal.MathLibrary.cos(yaw), unreal.MathLibrary.sin(yaw)
        st["handrel"].append((d.x * c + d.y * s_, -d.x * s_ + d.y * c, d.z))


def hand_off(label):
    def fn():
        h = st.pop("handrel")
        n = max(len(h), 1)
        mean = [sum(v[i] for v in h) / n for i in range(3)]
        print(f"{TAG} {label}: Hand–Becken Mittel vorne {mean[0]:.1f} / seitlich {mean[1]:.1f} / oben {mean[2]:.1f} cm")
        cmp = {}
        try:
            cmp = json.load(open(CMP))
        except Exception:
            pass
        key = label
        if BEW:
            ai = schicht_ai(pawn().get_editor_property("mesh"))
            h, has = ai.get_editor_property("AshHaltung"), ai.get_editor_property("AshHasItem")
            print(f"{TAG} {label}: Haltung {h}, ESRPG-Arme {has}")
            if h != 3 or not has:
                err(f"{label}: erwartet Haltung 3 mit ESRPG-Armen")
            return
        if PART.endswith("_normal"):
            cmp[key] = mean
            json.dump(cmp, open(CMP, "w"))
        elif key in cmp:
            dist = sum((mean[i] - cmp[key][i]) ** 2 for i in range(3)) ** 0.5
            print(f"{TAG} {label}: alte Figur {[round(x, 1) for x in cmp[key]]}, Abstand {dist:.1f} cm")
            if dist > 10.0:
                err(f"{label}: Hand {dist:.0f} cm anders als bei der alten Figur")
        else:
            err(f"{label}: kein Vergleichswert – erst Teil {PART}_normal laufen lassen")
    return fn


def swing():
    p = pawn()
    _, man = pcm()
    st["hand"] = []
    p.call_method("ItemMainInteraction", (False, man.get_editor_property("PlayerHotbar"), st["slot"]))


def swing_release():
    _, man = pcm()
    pawn().call_method("ItemMainInteraction", (True, man.get_editor_property("PlayerHotbar"), st["slot"]))


def swing_end():
    h = st.pop("hand", [])
    moved = (max(h) - min(h)) if h else 0.0
    print(f"{TAG} Schwerthieb (Spielweg): rechte Hand bewegt sich {moved:.0f} cm")
    if moved < 15.0:
        err(f"Schwerthieb wirkt nicht (Hand {moved:.0f} cm)")


def block_on():
    pawn().call_method("SetBlockingMode", (True,))


def block_check():
    p = pawn()
    b = p.get_editor_property("IsBlocking")
    print(f"{TAG} Block: ShouldBlocking {p.get_editor_property('ShouldBlocking')}, IsBlocking {b} (setzt erst die Block-Schleife)")
    if not b:
        err("Block-Animation läuft nicht (IsBlocking bleibt aus)")
    p.call_method("SetBlockingMode", (False,))


def lean_report(label):
    # Schwimm-Pose liegt: Winkel Becken→Kopf zur Senkrechten
    body = pawn().get_editor_property("mesh")
    v = body.get_socket_location("head") - body.get_socket_location("pelvis")
    ang = unreal.MathLibrary.radians_to_degrees(unreal.MathLibrary.acos(max(-1.0, min(1.0, v.z / max(v.length(), 1e-3)))))
    print(f"{TAG} {label}: Oberkörper {ang:.0f}° aus der Senkrechten")
    return ang


def swim_pose():
    # stillstehend tritt auch die alte Figur aufrecht Wasser -> Vergleich mit der alten Figur (Teil wasser_neu_normal) + ABP-Schalter
    ang = lean_report("im Wasser")
    ai = schicht_ai(pawn().get_editor_property("mesh"))
    sw = ai.get_editor_property("IsSwimming")
    fai = pawn().get_editor_property("mesh").get_anim_instance()
    print(f"{TAG} im Wasser: ABP IsSwimming {sw}, GASP aktiv {fai.get_editor_property('AshGASP')}, Paket direkt {ai.get_editor_property('AshPaketDirekt')}, "
          f"ESRPG-Arme {ai.get_editor_property('AshHasItem')}")
    if not sw:
        err("ABP meldet im Wasser kein Schwimmen")
    cmp = {}
    try:
        cmp = json.load(open(CMP))
    except Exception:
        pass
    if PART.endswith("_normal"):
        cmp["schwimmen"] = ang
        json.dump(cmp, open(CMP, "w"))
    elif "schwimmen" in cmp:
        print(f"{TAG} im Wasser: alte Figur {cmp['schwimmen']:.0f}°")
        if abs(ang - cmp["schwimmen"]) > 15.0:   # 12.10.: Mischform 11°, alte Figur 1° (Handtest S7even)
            err(f"Schwimm-Haltung {abs(ang - cmp['schwimmen']):.0f}° anders als bei der alten Figur")
    else:
        err("kein Vergleichswert – erst Teil wasser_neu_normal")


# ---- Bewegungs-Runde B Punkt 7 (15.10.): Teil "schwimmen_bew" – neue Easy-Swim-Weiche in ABP_AshFigur (bewegung_abp.mjs schwimmen).
# Treiben (an, nicht tief, langsam) -> 2 s vorwärts (Tempo > 100, Richtung vorn) -> 3,3 m tiefer setzen (tief) -> Land (aus, Stand wie vorher).
def schwimm_werte(label):
    fai = pawn().get_editor_property("mesh").get_anim_instance()
    w = {k: fai.get_editor_property(f"AshSchwimm{k}") for k in ("An", "Tief", "Senkrecht", "Tempo", "Richtung", "Winkel")}
    # Kopf unter der Wasserfläche in cm (Strahl von oben auf Kanal WaterTrace = TraceTypeQuery3), negativ = über Wasser
    kopf = pawn().get_editor_property("mesh").get_socket_location("head")
    hit = unreal.SystemLibrary.line_trace_single(world(), kopf + unreal.Vector(0, 0, 500), kopf - unreal.Vector(0, 0, 500),
                                                 unreal.TraceTypeQuery.ECC_WATER_TRACE, False, [], unreal.DrawDebugTrace.NONE, True)
    w["KopfUnter"] = (hit.to_tuple()[4].z - kopf.z) if hit else -999.0
    # Kapsel-Unterkante über dem Boden (Strahl nach unten, Sicht-Kanal, Wasser/Figuren ausgenommen); vz = Steiggeschwindigkeit
    p_ = pawn()
    loc = p_.get_actor_location()
    halb = p_.get_editor_property("capsule_component").get_scaled_capsule_half_height()
    water = unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume").generated_class()
    skip = list(unreal.GameplayStatics.get_all_actors_of_class(world(), water)) + list(unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Character))
    bh = unreal.SystemLibrary.line_trace_single(world(), loc, loc - unreal.Vector(0, 0, 2000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, skip,
                                                unreal.DrawDebugTrace.NONE, True)
    w["Boden"] = (loc.z - halb - bh.to_tuple()[4].z) if bh else -1.0
    w["vz"] = p_.get_velocity().z
    cm = p_.get_editor_property("character_movement")
    pv = cm.get_physics_volume()
    print(f"{TAG}   {label}: Boden {w['Boden']:.0f} cm, vz {w['vz']:.0f}, MaxSwim {cm.get_editor_property('max_swim_speed'):.0f}, "
          f"Beschl {cm.get_current_acceleration()}, Volumen {pv.get_actor_label() if pv else None}, Modus {cm.movement_mode}")
    print(f"{TAG} {label}: " + ", ".join(f"{k} {v:.0f}" if isinstance(v, float) else f"{k} {v}" for k, v in w.items()))
    return w


def schwimm_treiben():
    w = schwimm_werte("Treiben")
    if not w["An"] or w["Tief"]:
        err("Treiben: Schwimm-Weiche nicht an der Oberfläche")


def schwimm_vor():
    st["raus"], st["raus_log"] = 1.0, []


def schwimm_vor_check():
    w = schwimm_werte("vorwärts")
    st.pop("raus", None), st.pop("raus_log", None)
    if not w["An"] or w["Tief"] or w["Tempo"] < 100.0 or abs(w["Richtung"]) > 45.0:
        err("vorwärts: Oberflächen-Schwimmen nicht erkannt")


def schwimm_tauchen():
    s = deep_spot()
    pawn().set_actor_location(s - unreal.Vector(0.0, 0.0, 330.0), False, True)


def schwimm_tief_check():
    w = schwimm_werte("unter Wasser")
    if not w["An"] or not w["Tief"]:
        err("unter Wasser: Tauch-Zustand nicht erkannt")


def schwimm_runter(an):
    def fn():
        st["runter"] = an
    return fn


def schwimm_land_check():
    if schwimm_werte("an Land")["An"]:
        err("an Land: Schwimm-Weiche noch an")


# ---- Task 4: Teil "souls" (BP_AshPlayerCharacter mit Mischform): je Fall 1,5 s seitlich gehen (D), Kamera fest.
# Frei -> Figur dreht in Laufrichtung (Gier ~90° neben der Kamera); Ich-Sicht, Zielen, Anvisieren -> Figur schaut zur Kamera.
CAMMODE = unreal.load_asset("/Game/Ash/Systems/Camera/AC_AshCameraMode").generated_class()
LOCKON = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshLockOn").generated_class()


def side_on():
    p = pawn()
    if not st.get("souls_keep_cam"):
        p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    st["roll0"] = p.get_actor_location()
    st["hold_right"] = True


def side_check(label, strafe):
    def fn():
        st["hold_right"] = False
        p = pawn()
        d = abs((p.get_actor_rotation().yaw - p.get_controller().get_control_rotation().yaw + 180.0) % 360.0 - 180.0)
        print(f"{TAG} souls {label}: Figur {d:.0f}° neben der Kamera ({'soll zur Kamera' if strafe else 'soll in Laufrichtung'}), "
              f"Drehart {p.get_editor_property('AshGASPRotationMode')}")
        if strafe and d > 15.0:
            err(f"souls {label}: Figur schaut nicht zur Kamera ({d:.0f}°)")
        if not strafe and d < 60.0:
            err(f"souls {label}: Figur dreht nicht in Laufrichtung ({d:.0f}°)")
    return fn


def aim(on):
    def fn():
        pawn().call_method("SetAimingMode", (on,))
    return fn


def fp(on):
    def fn():
        pawn().get_component_by_class(CAMMODE).call_method("SetFirstPerson", (on, False))
    return fn


def lock(on):
    def fn():
        p = pawn()
        lo = p.get_component_by_class(LOCKON)
        if on:
            target = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Character) if a.get_actor_label() == "Kampf_Puppe_A"), None)
            if not target:
                err("Kampf_Puppe_A fehlt auf der Testkarte")
                return
            tl = target.get_actor_location()
            p.set_actor_location(unreal.Vector(tl.x - 400.0, tl.y, p.get_actor_location().z), False, True)
            p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
            st["souls_keep_cam"] = True
        lo.call_method("ToggleLockOn")
        print(f"{TAG} souls Anvisieren {'an' if on else 'aus'}: Ziel {lo.get_editor_property('LockedTarget')}")
        if not on:
            st["souls_keep_cam"] = False
    return fn


# ---- Task 5: Teil "schritte_figur": ESRPG-Fußschritte beim Gehen. Ein gelungener Schritt (BP_FootstepComponent.TryToPlayFootstep)
# setzt je nach Untergrund einen Abdruck (SpawnDecalAtLocation) oder Partikel (SpawnEmitterAtLocation) -> neue Decal-/Partikel-
# Bauteile in der Play-Welt zählen (OnFootstepPlayed lässt sich aus Python nicht abhören, LocalLocation ist funktions-lokal).
def fx_now():
    # aktive Abdrücke/Partikel dieser Welt mit Ort (Partikel kommen aus einem Pool -> gleiche Namen, neuer Ort je Schritt)
    w = world()
    out = {}
    for cls in (unreal.DecalComponent, unreal.ParticleSystemComponent):
        for c in unreal.ObjectIterator(cls):
            try:
                # nur frei gesetzte Effekte (SpawnEmitter/DecalAtLocation hängen an nichts) – nicht die Fackelflamme an der Hand
                if c.get_world() == w and c.is_active() and c.get_attach_parent() is None:
                    out[c.get_path_name()] = c.get_world_location()
            except Exception:
                pass
    return out


def steps_on():
    st["fx_last"], st["fx_hits"] = fx_now(), []
    walk_on()


def steps_watch():
    if "fx_hits" not in st:
        return
    st["fx_n"] = st.get("fx_n", 0) + 1
    if st["fx_n"] % 3:
        return   # jedes 3. Bild reicht (Schritte ~0,3 s auseinander); ObjectIterator je Bild drückt die Bildrate
    now = fx_now()
    for k, loc in now.items():
        old = st["fx_last"].get(k)
        if old is None or (loc - old).length() > 5.0:
            st["fx_hits"].append(loc)
    st["fx_last"] = now


def steps_off():
    walk_off()
    hits = st.pop("fx_hits")
    st.pop("fx_last")
    print(f"{TAG} Schritte in 3 s: {len(hits)} neue Abdrücke/Partikel")
    # Beweis, dass die Brücke feuert (ohne Brücke 0); einzelne Schritte lassen sich aus Python nicht zählen (Effekte kommen aus
    # einem Pool, OnFootstepPlayed nicht abhörbar) -> Hören links/rechts im Handtest
    if len(hits) < 1:
        err("keine Fußschritte (kein Schritt-Effekt)")


# ---- Task 6: Teil "tod_figur": tödlicher Schaden (Weg wie check_tod_grab), nach 2,5 s Becken über dem Boden
def die():
    pawn().call_method("ChangeHealth", (-100000.0, False, None))


def dead_check():
    p = pawn()
    body = p.get_editor_property("mesh")
    hit = unreal.SystemLibrary.line_trace_single(world(), body.get_socket_location("pelvis") + unreal.Vector(0, 0, 50),
                                                 body.get_socket_location("pelvis") - unreal.Vector(0, 0, 300),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [p], unreal.DrawDebugTrace.NONE, True)
    pel = body.get_socket_location("pelvis").z - (hit.to_tuple()[4].z if hit else 0.0)
    ai = schicht_ai(body)
    print(f"{TAG} Tod: Becken {pel:.0f} cm über dem Boden, ABP IsAlive {ai.get_editor_property('IsAlive')}, Figur {p.get_class().get_name()}")
    if pel > 40.0:
        err(f"nach dem Tod liegt die Figur nicht (Becken {pel:.0f} cm)")
    g = hit.to_tuple()[4].z if hit else 0.0
    head, hand = body.get_socket_location("head").z - g, body.get_socket_location("hand_r").z - g
    print(f"{TAG} Tod: Kopf {head:.0f} cm, rechte Hand {hand:.0f} cm über dem Boden, Haltung {ai.get_editor_property('AshHaltung')}")
    if head > 45.0 or hand > 60.0:   # Review 12.10.: mit Haltung 3 darf ESRPGs Oberkörper-Schicht nicht über der liegenden Pose stehen
        err(f"Oberkörper steht nach dem Tod auf (Kopf {head:.0f} cm, Hand {hand:.0f} cm)")


# ---- Task 6: Teil "koop_figur" (2 Spieler, Listen-Server; nur mit Bildschirm an): der Wirt geht 3 s seitwärts und lenkt dann;
# im Fenster des Gastes wird die Figur des Wirts gemessen (Mitspieler-Kopie: Beschleunigung kommt dort nicht an).
def guest_world():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    return ws[1] if len(ws) > 1 else None


def host_copy():
    gw = guest_world()
    if not gw:
        return None
    me = unreal.GameplayStatics.get_player_controller(gw, 0).get_controlled_pawn()
    return next((c for c in unreal.GameplayStatics.get_all_actors_of_class(gw, NORMAL) if c != me), None)


def koop_on():
    st["koop"], st["koop_last"] = [], None
    st["hold_right"] = True


def koop_watch():
    if "koop" not in st:
        return
    c = host_copy()
    if not c:
        return
    body = c.get_editor_property("mesh")
    pp = puppet(c)
    base = c.get_actor_location().z
    loc = c.get_actor_location()
    jump = (loc - st["koop_last"]).length() if st["koop_last"] is not None else 0.0
    st["koop_last"] = loc
    st["koop"].append((body.get_socket_location("foot_l").z - base,
                       (body.get_socket_location("foot_l") - pp.get_socket_location("foot_l")).length() if pp else None, jump))


def koop_off():
    st["hold_right"] = False
    rows = st.pop("koop")
    if not rows:
        err("Mitspieler-Kopie des Wirts im Gast-Fenster nicht gefunden")
        return
    fz = [r[0] for r in rows]
    gap = [r[1] for r in rows if r[1] is not None]
    jumps = [r[2] for r in rows]
    print(f"{TAG} koop: Gast sieht den Wirt {len(rows)} Bilder, Fuß schwingt {max(fz) - min(fz):.1f} cm, Fuß Körper-Puppe max "
          f"{max(gap, default=0):.0f} cm, größter Sprung je Bild {max(jumps):.0f} cm")
    if max(fz) - min(fz) < 5.0:
        err("koop: Beine des Mitspielers bewegen sich nicht (gleitet)")
    if gap and max(gap) > 25.0:
        err(f"koop: Mitspieler-Körper bis {max(gap):.0f} cm neben seiner Puppe")
    if max(jumps) > 50.0:
        err(f"koop: Mitspieler springt {max(jumps):.0f} cm in einem Bild")


if PART in ("koop_figur", "koop_bew"):
    STEPS = [(6.0, setup), (7.0, koop_on), (10.0, koop_off), (10.5, lenk_on("a_d")), (13.5, lenk_off), (14.0, None)]
# ---- Teil "rennen_figur" (Handtest 12.10.: „zu viel Schwung, zu weit vorgelehnt, Arme übertrieben“): 3 s rennen (ESRPG-Lauftempo),
# je Bild Vorlage des Oberkörpers (Becken -> Hals, Grad aus der Senkrechten in Laufrichtung) und Armschwung (Hand vor/zurück zum Becken)
# für MetaHuman-Körper und GASP-Puppe -> verstärkt die Umrechnung GASPs Stil?
def run_on():
    st["runm"] = []
    walk_on()


def run_watch(p, body):
    if "runm" not in st or not st.get("walk"):
        return
    pp = puppet(p)
    if not pp:
        return
    fwd = p.get_velocity()
    fl = (fwd.x ** 2 + fwd.y ** 2) ** 0.5
    if fl < 100:
        return
    fx, fy = fwd.x / fl, fwd.y / fl

    def m(c, neck, hand, pel):
        v = c.get_socket_location(neck) - c.get_socket_location(pel)
        lean = unreal.MathLibrary.radians_to_degrees(unreal.MathLibrary.atan2(v.x * fx + v.y * fy, v.z))
        h = c.get_socket_location(hand) - c.get_socket_location(pel)
        return lean, h.x * fx + h.y * fy, c.get_socket_location(neck).z - c.get_socket_location(pel).z
    st["runm"].append((m(body, "neck_01", "hand_r", "pelvis"), m(pp, "neck_01", "hand_r", "pelvis"), (fl)))


def run_off():
    walk_off()
    r = st.pop("runm")
    if not r:
        err("rennen: keine Messwerte")
        return
    def stats(i):
        lean = [x[i][0] for x in r]
        arm = [x[i][1] for x in r]
        tor = [x[i][2] for x in r]
        return sum(lean) / len(lean), max(arm) - min(arm), sum(tor) / len(tor)
    b, g = stats(0), stats(1)
    sp = sum(x[2] for x in r) / len(r)
    print(f"{TAG} rennen ({sp:.0f} cm/s): Vorlage Körper {b[0]:.1f}° / Puppe {g[0]:.1f}°, Armschwung Körper {b[1]:.0f} cm / Puppe {g[1]:.0f} cm "
          f"(Oberkörperlänge Körper {b[2]:.0f} / Puppe {g[2]:.0f} cm)")


if PART in ("rennen_figur", "rennen_bew"):
    STEPS = [(6.0, setup), (6.5, run_on), (9.5, run_off), (10.0, None)]
if PART == "tod_bogen_bew":   # Review 12.10.: Tod mit Bogen (Haltung 3)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, die), (10.5, dead_check), (11.0, None)]
if PART in ("tod_figur", "tod_bew"):
    STEPS = [(6.0, setup), (7.0, die), (9.5, dead_check), (10.0, None)]
if PART in ("schritte_figur", "schritte_bew"):
    STEPS = [(6.0, setup), (6.8, steps_on), (9.8, steps_off), (10.2, None)]
def lock_rot(on):
    # ESRPG sperrt die Drehung über ShouldUpdateCharacterRotation (z. B. Sitzen/Schlafen) – dann darf sich die Figur nicht drehen
    def fn():
        p = pawn()
        if on:
            st["yaw_locked"] = p.get_actor_rotation().yaw
        p.set_editor_property("ShouldUpdateCharacterRotation", not on)
    return fn


def lock_check():
    st["hold_right"] = False
    p = pawn()
    d = abs((p.get_actor_rotation().yaw - st.pop("yaw_locked") + 180.0) % 360.0 - 180.0)
    print(f"{TAG} souls gesperrt: Figur hat sich {d:.0f}° gedreht (soll 0)")
    if d > 5.0:
        err(f"souls gesperrt: Figur dreht trotz Sperre ({d:.0f}°)")


if PART in ("souls_figur", "souls_bew"):
    STEPS = [(6.0, setup), (6.2, lock_rot(True)), (6.3, side_on), (7.3, lock_check), (7.4, lock_rot(False)),
             (7.6, side_on), (9.1, side_check("frei", False)),
             (9.6, aim(True)), (10.1, side_on), (11.6, side_check("zielen", True)), (11.7, aim(False)),
             (12.1, fp(True)), (12.6, side_on), (14.1, side_check("ich-sicht", True)), (14.2, fp(False)),
             (14.6, lock(True)), (15.1, side_on), (16.6, side_check("anvisieren", True)), (16.7, lock(False)), (17.1, None)]
if PART in ("haltung", "haltung_normal", "haltung_figur"):
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Torch")), (8.0, hand_on), (8.5, walk_on), (11.5, walk_off), (11.6, hand_off("Fackel gehen")), (12.0, None)]
if PART in ("kampf", "kampf_normal", "kampf_figur", "kampf_bew"):
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, swing), (8.15, swing_release), (9.8, swing_end),
             (10.5, block_on), (12.0, block_check), (12.5, None)]
if PART in ("wasser_neu", "wasser_neu_normal", "wasser_neu_figur", "wasser_neu_bew"):
    STEPS = [(6.0, setup), (7.5, lambda: stand_report("vorher")), (8.0, into_water), (11.0, swim_pose), (11.5, back_to_land),
             (14.0, lambda: stand_report("nachher")), (14.1, wasser_end), (14.5, None)]
if PART == "tauchen_bew":   # 15.10. „taucht nicht mehr richtig“: 2,5 s Strg halten ab der Oberfläche, dann loslassen
    STEPS = [(6.0, setup), (8.0, into_water), (11.0, schwimm_runter(True))] +             [(11.5 + 0.5 * i, (lambda i=i: schwimm_werte(f"Strg {0.5 + 0.5 * i:.1f} s"))) for i in range(5)] +             [(13.6, schwimm_runter(False))] +             [(14.0 + 0.5 * i, (lambda i=i: schwimm_werte(f"los {0.5 + 0.5 * i:.1f} s"))) for i in range(5)] + [(16.5, back_to_land), (17.0, None)]
if PART == "schwimmen_bew":
    # 15.10. Auftrieb 1,1: nach dem Einsetzen (1,5 m über dem Wasser) braucht die Figur länger bis zur Oberfläche -> Werte je 0,5 s mitschreiben
    STEPS = [(6.0, setup), (7.5, lambda: stand_report("vorher")), (8.0, into_water)] +             [(8.5 + 0.5 * i, (lambda i=i: schwimm_werte(f"nach {0.5 + 0.5 * i:.1f} s"))) for i in range(9)] +             [(13.0, schwimm_treiben), (13.1, schwimm_vor),
             (15.1, schwimm_vor_check), (16.0, schwimm_tauchen), (16.3, schwimm_tief_check)] +             [(16.8 + 0.5 * i, (lambda i=i: schwimm_werte(f"Auftauchen {0.5 + 0.5 * i:.1f} s"))) for i in range(5)] +             [(19.5, back_to_land), (22.0, lambda: stand_report("nachher")), (22.1, schwimm_land_check), (22.2, wasser_end), (22.5, None)]
if PART in ("wasser", "wasser_normal"):
    d = 1.0 if len(sys.argv) < 3 else float(sys.argv[2])
    STEPS = [(6.0, setup), (7.5, lambda: stand_report("vorher")), (8.0, into_water), (11.0, lambda: stand_report("im Wasser")),
             (11.2, swim_out(d)), (17.0, swim_out_end), (17.5, back_to_land), (19.5, lambda: stand_report("nachher")), (19.6, wasser_end),
             (20.0, None)]
def unequip():
    # leere Hände: einen leeren Schnellleisten-Platz wählen
    pc, man = pcm()
    hr = slot_rows(man.get_editor_property("PlayerHotbar"), 12)
    free = next((i for i, r in enumerate(hr) if not r or r == "None"), None)
    print(f"{TAG} Schnellleiste {hr}, leerer Platz {free}")
    if free is not None:
        man.call_method("TryToSelectHotbarSlot_Server", (free,))


if PART == "stehen_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (8.0, pose), (8.5, None)]


# ---- Grundbewegung GASP Task 2 (Plan 2026-10-13-grundbewegung-gasp): Stehen mit Unterbrechungen
def g_ai():
    return pawn().get_editor_property("mesh").get_anim_instance()


def g_val(v):
    return g_ai().get_editor_property(v)


def g_sample():
    v = g_val("AshGASPPause")
    gp = st.setdefault("gp", [])
    if v == 0 and any(gp) and not st.get("zweite"):   # erste Unterbrechung vorbei -> zweite sofort erzwingen
        g_erzwingen()
        st["zweite"] = True
    gp.append(v)


def g_start():
    if not g_val("AshGASP"):
        err("GASP-Zweig nicht aktiv (Haltung 0, Stand)")
    if g_val("AshGASPPause") != 0:
        err("Unterbrechung schon beim Start")


def g_pausen_check():
    seq = [v for i, v in enumerate(st.get("gp", [])) if v and (i == 0 or st["gp"][i - 1] != v)]
    print(f"{TAG} Unterbrechungen in 21 s: {seq}")
    if not seq:
        err("keine Unterbrechung nach 21 s Stillstand")
    runs = [v for i, v in enumerate(st.get("gp", [])) if i > 0 and v and st["gp"][i - 1] == 0]
    if len(runs) < 2:
        err(f"nur {len(runs)} Unterbrechung(en) – Wiederholungs-Prüfung wäre leer")
    if any(a == b for a, b in zip(runs, runs[1:])):
        err(f"gleiche Unterbrechung zweimal hintereinander {runs}")


def g_erzwingen():
    g_ai().set_editor_property("AshGASPRuhe", 100.0)   # Wartezeit überspringen


def g_soll(name, want):
    def fn():
        v = g_val(name)
        print(f"{TAG} {name} = {v}")
        if (v > 0 if want == ">0" else v == want) is False:
            err(f"{name} = {v}, erwartet {want}")
    return fn


def g_probe():
    # schritt_probe + Kapsel-Unterkante (Boden unter der Figur; das Testgelände ist nicht eben -> kein globales Minimum)
    schritt_probe()
    p = pawn()
    st.setdefault("gb", []).append(p.get_actor_location().z - p.get_editor_property("capsule_component").get_scaled_capsule_half_height())


def g_tempo_end(name, want):
    # Tempo ±5 %, GASP-Zweig aktiv, Standfuß-Rutschen < 25 % – nur Proben mit Fuß am Boden (≤ 3 cm über dem tiefsten Punkt),
    # sonst zählt beim Rennen/Sprinten die Flugphase mit (1. Lauf 14.10.: 45 % beim Sprinten)
    def fn():
        sp, gb = st.pop("sp", []), st.pop("gb", [])
        tempo = sum(x[3] for x in sp) / max(len(sp), 1)
        hoch = [x[2].z - g for x, g in zip(sp, gb)]   # Fußhöhe über der Kapsel-Unterkante
        unten = min(hoch, default=0.0) + 3.0
        r = [((b_ - a) * unreal.Vector(1, 1, 0)).length() / (t1 - t0) for (t0, s0, a, _), (t1, s1, b_, _), h0, h1 in zip(sp, sp[1:], hoch, hoch[1:])
             if s0 == s1 and t1 > t0 and h0 < unten and h1 < unten]
        print(f"{TAG} {name}: in der Luft {pawn().get_movement_component().is_falling()}, Haltung {schicht_ai(pawn().get_editor_property('mesh')).get_editor_property('AshHaltung')}")
        mittel = sum(r) / max(len(r), 1)
        print(f"{TAG} {name}: GASP-Zweig {g_val('AshGASP')}, Tempo {tempo:.0f} (soll {want}), Standfuß rutscht {mittel:.0f} cm/s "
              f"({mittel / max(tempo, 1) * 100:.0f} %, {len(r)} Bodenproben)")
        if abs(tempo - want) > want * 0.05:
            err(f"{name}: Tempo {tempo:.0f} statt {want}")
        if not g_val("AshGASP"):
            err(f"{name}: GASP-Zweig nicht aktiv")
        if len(r) < 5 or mittel > tempo * 0.25:
            err(f"{name}: Standfuß rutscht {mittel:.0f} cm/s bei {tempo:.0f} ({len(r)} Bodenproben)")
    return fn


if PART == "glaufen_bew":   # Task 3: Rennen 515 / Sprinten 721 mit GASP, Standfuß < 25 %, Hieb im Lauf sichtbar, Rolle
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, lambda: frei_on())] +             [(8.0 + i / 30.0, lambda: g_probe()) for i in range(45)] + [(9.6, g_tempo_end("Rennen", 515)),
             (9.7, lambda: pawn().call_method("SetShouldSprint_BPI", (True,)))] +             [(10.3 + i / 60.0, lambda: g_probe()) for i in range(45)] + [(11.1, g_tempo_end("Sprinten", 721)),
             (11.2, lambda: pawn().call_method("SetShouldSprint_BPI", (False,))), (11.3, lambda: st.update(sprint=False)), (12.0, None)]


def g_oben(name, want):
    def fn():
        v = g_val("AshGASPOben")
        print(f"{TAG} {name}: GASP-Zweig {g_val('AshGASP')}, Oberkörper aus Waffen-Haltung {v}")
        soll_gasp = "soll Paket" not in name
        if g_val("AshGASP") != soll_gasp or abs(v - want) > 0.01:
            err(f"{name}: GASP-Beine/Oberkörper falsch (AshGASP {g_val('AshGASP')}, Oben {v})")
    return fn


if PART == "gbeine_bew":   # Task 4: mit Schwert (1) und Speer (2) GASP-Beine, Oberkörper aus der Paket-Haltung, Standfuß < 25 %
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.5, g_oben("Schwert Stand", 1.0)), (8.6, lambda: frei_on())] +             [(9.6 + i / 30.0, lambda: g_probe()) for i in range(45)] + [(11.2, g_tempo_end("Schwert Rennen", 515)), (11.3, g_oben("Schwert Lauf", 1.0)),
             (11.4, lambda: st.update(sprint=False)), (12.0, unequip), (13.0, g_oben("ohne Waffe", 0.0)), (13.5, None)]


if PART == "gschleich_bew":   # Task 5: GASP-Schleichen 232, geduckt + Sprint 325, Standfuß < 25 %
    STEPS = [(6.0, setup), (6.5, unequip), (6.8, pose), (7.0, duck), (7.5, lambda: frei_on())] + [(8.3 + i / 30.0, lambda: g_probe()) for i in range(45)] +             [(9.9, g_tempo_end("Schleichen", 232)), (10.0, lambda: pawn().call_method("SetShouldSprint_BPI", (True,)))] +             [(10.8 + i / 30.0, lambda: g_probe()) for i in range(45)] + [(12.4, g_tempo_end("schnell Schleichen", 325)),
             (12.5, lambda: pawn().call_method("SetShouldSprint_BPI", (False,))), (12.6, lambda: st.update(sprint=False)), (12.8, duck_end), (13.5, None)]
    st["walk_min"] = 50


def g_los():
    st["stopp0"] = pawn().get_actor_location()
    st["stopp_an"] = False
    st.update(sprint=False)   # Eingabe loslassen


def g_stopp_probe():
    st["stopp_an"] = st.get("stopp_an") or bool(g_val("AshGASPStopp"))


def g_stopp_end(name, lo, hi):
    def fn():
        d = ((pawn().get_actor_location() - st.pop("stopp0")) * unreal.Vector(1, 1, 0)).length()
        print(f"{TAG} {name}: Stopp-Animation lief {st['stopp_an']}, Bremsweg {d:.0f} cm (soll {lo}-{hi}), jetzt Stopp {g_val('AshGASPStopp')} Steht {g_val('AshGASPSteht')}")
        if not st["stopp_an"]:
            err(f"{name}: keine Stopp-Animation")
        if not lo <= d <= hi:
            err(f"{name}: Bremsweg {d:.0f} cm")
        if g_val("AshGASPStopp") or not g_val("AshGASPSteht"):
            err(f"{name}: steht danach nicht ruhig")
    return fn


if PART == "gstopp_bew":   # Task 8a: aus dem Rennen loslassen -> Stopp-Animation, Bremsweg ~100 cm, danach Stehen
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, lambda: frei_on()), (9.0, g_los)] + [(9.0 + i / 30.0, g_stopp_probe) for i in range(1, 30)] + \
            [(11.0, g_stopp_end("Rennen", 45, 100)), (11.5, None)]


def g_start_dreh(grad):
    # loslaufen in die freie Richtung, Figur aber um grad verdreht (Rücken = 180) -> Herumdreh-Start erwartet
    def fn():
        frei_on()
        p = pawn()
        p.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=p.get_controller().get_control_rotation().yaw + grad), False)
        st["start_wahl"] = set()
    return fn


def g_start_probe():
    if g_val("AshGASPStart"):
        st["start_wahl"].add(g_val("AshGASPStartWahl"))


def g_s_bleibt():
    w = g_val("AshGASPStartWahl")
    v = g_val(f"AshGASPS{w}") if 1 <= w <= 10 else False
    print(f"{TAG} Start vorbei: Kette noch auf Wahl {w}: {v}")
    if not v:
        err("Start-Kette fällt nach dem Start auf den Rückfall (Run_Start) zurück")


def g_start_end(name, erlaubt):
    def fn():
        p = pawn()
        v = p.get_velocity()
        fehl = abs(unreal.MathLibrary.normalize_axis(p.get_actor_rotation().yaw - unreal.MathLibrary.make_rot_from_x(v).yaw)) if v.length() > 50 else 999
        print(f"{TAG} {name}: Start-Animationen {sorted(st['start_wahl'])} (erlaubt {erlaubt}), Blick weicht von Laufrichtung {fehl:.0f}° ab, Start jetzt {g_val('AshGASPStart')}")
        if not st["start_wahl"] or not st["start_wahl"] <= set(erlaubt):
            err(f"{name}: falsche/keine Start-Animation {sorted(st['start_wahl'])}")
        if fehl > 20 or g_val("AshGASPStart"):
            err(f"{name}: dreht nicht fertig in Laufrichtung ({fehl:.0f}°)")
    return fn


if PART == "gstart_bew":   # Task 8b (14.10.: Start-Animationen nur noch beim Gehen/Y) -> Gehen mit Rücken zur Laufrichtung -> Reface 180 (Wahl 9/10)
    STEPS = [(6.0, setup), (6.5, unequip), (6.8, lambda: g_y()), (7.5, g_start_dreh(180.0))] + [(7.5 + i / 30.0, g_start_probe) for i in range(1, 30)] +             [(9.0, g_start_end("Gehen 180°", [9, 10])), (9.05, g_s_bleibt), (9.1, lambda: st.update(sprint=False)), (9.3, lambda: g_y()), (10.0, None)]


def g_y():
    pawn().call_method("AshGehenTaste")   # wie Taste Y


if PART == "ggeh_bew":   # Geh-Taste Y (S7even 14.10.): umschalten -> Gehen 206, nochmal -> Joggen 515
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, g_y), (7.3, lambda: frei_on())] + [(8.3 + i / 30.0, lambda: g_probe()) for i in range(30)] + \
            [(9.4, g_tempo_end("Gehen (Y)", 206)), (9.5, g_y)] + [(10.6 + i / 30.0, lambda: g_probe()) for i in range(30)] + \
            [(11.7, g_tempo_end("Joggen (Y aus)", 515)), (11.8, lambda: st.update(sprint=False)), (12.3, None)]


def g_lenk(grad_s):
    # Kamera (= Laufrichtung) je Aufruf um grad_s/30 drehen (Aufrufe alle 1/30 s) und Neigung mitschreiben
    def fn():
        c = pawn().get_controller()
        r = c.get_control_rotation()
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=r.pitch, yaw=r.yaw + grad_s / 30.0))
        st.setdefault("neig", []).append((grad_s, g_val("AshGASPNeigung")))
    return fn


def g_neig_end():
    n = st.pop("neig", [])
    gerade = [v for g, v in n if g == 0]
    rechts = [v for g, v in n if g > 0]
    links = [v for g, v in n if g < 0]
    print(f"{TAG} Neigung: gerade max {max(map(abs, gerade), default=0):.2f}, Rechtskurve max {max(rechts, default=0):.2f}, Linkskurve min {min(links, default=0):.2f}")
    if max(map(abs, gerade), default=0) > 0.15:
        err("Neigung beim Geradeauslaufen")
    if max(rechts, default=0) < 0.3 or min(links, default=0) > -0.3:
        err("keine deutliche Neigung in die Kurve")


if PART == "gkurve_bew":   # Stufe 3: Joggen, Rechtskurve 150°/s, Linkskurve 150°/s -> Neigung > 0,3 zur Innenseite, geradeaus ~0
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, lambda: frei_on())] + [(7.6 + i / 30.0, g_lenk(0)) for i in range(12)] + \
            [(8.0 + i / 30.0, g_lenk(150)) for i in range(30)] + [(9.1 + i / 30.0, g_lenk(-150)) for i in range(30)] + \
            [(10.2, g_neig_end), (10.3, lambda: st.update(sprint=False)), (11.0, None)]


def g_umkehr():
    # Laufrichtung (= Kamera) schlagartig um 180° drehen, Herumdreh-Animation erwartet
    c = pawn().get_controller()
    r = c.get_control_rotation()
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=r.pitch, yaw=r.yaw + 180.0))
    st["start_wahl"] = set()


if PART == "gwende_bew":   # Stufe 3 Wenden: im Joggen Eingabe um 180° umkehren -> Run-Reface 180 (Wahl 4/5), danach Blick = Laufrichtung
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, lambda: frei_on()), (8.5, g_umkehr)] + [(8.5 + i / 30.0, g_start_probe) for i in range(1, 30)] + \
            [(10.0, g_start_end("Wende im Joggen", [4, 5])), (10.1, lambda: st.update(sprint=False)), (10.8, None)]


def g_pivot_probe():
    if st.setdefault("piv_n", 0) < 8:   # Werte vor und direkt nach der Umkehr
        st["piv_n"] += 1
        print(f"{TAG} Pivot-Werte: Tempo {g_val('GroundSpeed(Length)'):.0f}, Richtung {g_val('Direction(Degree)'):.0f}, Eingabe {g_val('AshGASPAccWinkel'):.0f}, "
              f"Drehart {pawn().get_editor_property('AshGASPRotationMode')}, bewegt {g_val('Should Move')}, GASP {g_val('AshGASP')}, "
              f"vorher Richtung {g_val('AshGASPAltRichtung'):.0f} Tempo {g_val('AshGASPAltTempo'):.0f}, Pivot {g_val('AshGASPPivot')} Wahl {g_val('AshGASPPivotWahl')} Zeit {g_val('AshGASPPivotZeit'):.2f}")
    if g_val("AshGASPPivot"):
        st.setdefault("piv", set()).add(g_val("AshGASPPivotWahl"))


def g_pivot_end(erlaubt):
    def fn():
        w = st.pop("piv", set())
        print(f"{TAG} Pivot: Animationen {sorted(w)} (erlaubt {erlaubt}), jetzt {g_val('AshGASPPivot')}")
        if (not erlaubt and w) or (erlaubt and (not w or not w <= set(erlaubt))):   # erlaubt [] = Pivots aus (14.10.)
            err(f"Pivot falsch/fehlt {sorted(w)}")
        if g_val("AshGASPPivot"):
            err("Pivot endet nicht")
    return fn


def g_frei_rechts():
    # freie Richtung suchen (frei_on), Kamera 90° nach links drehen -> die freie Richtung liegt rechts; nicht vorwärts laufen
    frei_on()
    st["sprint"] = False
    c = pawn().get_controller()
    r = c.get_control_rotation()
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=r.pitch, yaw=r.yaw - 90.0))


if PART == "gpivot_bew":   # Stufe 3 Pivots: Seitwärts-Laufen (Ich-Sicht = Drehart wie Blocken) rechts -> links: Run_Pivot_RR_LR (Wahl 4)
    STEPS = [(6.0, setup), (6.5, unequip), (6.8, fp(True)), (7.0, g_frei_rechts), (7.2, lambda: st.update(zug=90.0)), (8.7, lambda: st.update(zug=-90.0))] + \
            [(8.4, g_pivot_probe), (8.6, g_pivot_probe)] + [(8.7 + i / 60.0, g_pivot_probe) for i in range(1, 60)] + [(9.8, g_pivot_end([])), (9.9, lambda: st.pop("zug", None)), (10.0, fp(False)), (10.6, None)]


if PART == "gseit_bew":   # 14.10.: mit Schwert blocken + seitwärts -> Paket-Bewegung (kein GASP, sonst verdreht die Hüfte den Oberkörper)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.5, g_frei_rechts), (8.7, block_on), (8.9, lambda: st.update(zug=90.0)),
             (10.0, g_oben("Schwert blocken seitwärts (soll Paket)", 1.0)), (10.1, lambda: st.pop("zug", None)),
             (10.2, lambda: pawn().call_method("SetBlockingMode", (False,))), (10.8, g_oben("Schwert ohne Blocken", 1.0)), (11.2, None)]


def g_frei_hinten():
    # freie Richtung liegt hinter der Figur (Kamera 180° gedreht); nicht vorwärts laufen
    frei_on()
    st["sprint"] = False
    c = pawn().get_controller()
    r = c.get_control_rotation()
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=r.pitch, yaw=r.yaw + 180.0))


def g_nie(var):
    def fn():
        st["nie_" + var] = st.get("nie_" + var, False) or bool(g_val(var))
        st["vmax"] = max(st.get("vmax", 0.0), pawn().get_velocity().length())
    return fn


def g_nie_end(var, name, vmin):
    def fn():
        war, vmax = st.pop("nie_" + var, False), st.pop("vmax", 0.0)
        print(f"{TAG} {name}: {var} je aktiv {war}, höchstes Tempo {vmax:.0f}")
        if vmax < vmin:
            err(f"{name}: Figur lief nicht (Tempo {vmax:.0f}) – Prüfung wäre leer")
        if war:
            err(f"{name}: {var} löste aus")
    return fn


if PART == "gseitstart_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (6.8, fp(True)), (7.0, g_frei_hinten), (7.2, lambda: g_y()), (7.6, lambda: st.update(zug=180.0))] + \
            [(7.6 + i / 30.0, g_nie("AshGASPStart")) for i in range(1, 30)] + [(8.7, g_nie_end("AshGASPStart", "Rückwärts gehen (Ich-Sicht)", 100.0)),
             (8.8, lambda: st.pop("zug", None))] + [(8.8 + i / 30.0, g_nie("AshGASPStopp")) for i in range(1, 30)] + \
            [(9.9, g_nie_end("AshGASPStopp", "Loslassen nach Rückwärts (Ich-Sicht)", 0.0)), (10.0, lambda: g_y()), (10.1, fp(False)), (10.6, None)]


# ---- Unbewaffneter Kampf Task 2 (Plan 2026-10-14-unbewaffneter-kampf): AC_AshKampf
def k_bt():
    cls = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshKampf").generated_class()
    return pawn().get_component_by_class(cls)


K_ROLLEN = ["None", "L1", "L2", "L3", "L4", "H0", "H1", "H2", "H3", "Lauf", "Konter",   # AC_AshKampf.Schlag 0..10
            "B1", "B2", "B3", "B4", "B5", "S1", "S2", "S3",   # 11..18 Bogen
            "W1", "W2", "W3", "W4", "WH", "WLauf", "WKonter",   # 19..25 Schwert (Schwert Teil 2, 23.10.)
            "WH2", "WH3",   # 26..27 schwere Schwert-Kombo (Teil 3, 23.10. abends)
            "WH4"]   # 28 vierter schwerer Hieb PS_Combo_C4 (Teil 4, 25.10.)


def k_schlag():
    return K_ROLLEN[k_bt().get_editor_property("Schlag")]


def k_ruf(fn):
    def f():
        if "tempo" in fn:
            pw = pawn()
            print(f"{TAG} Tempo beim Klick {pw.get_velocity().length():.0f}, IsSprinting {pw.get_editor_property('IsSprinting')}, "
                  f"Höchsttempo {pw.get_editor_property('character_movement').get_editor_property('max_walk_speed'):.0f}, Ausdauer {pw.get_editor_property('Energy')}")
        k_bt().call_method(fn.split()[0])
    return f


def k_probe():
    s_ = k_schlag()
    seq = st.setdefault("ks", [])
    if not seq or seq[-1] != s_:
        seq.append(s_)


def k_soll(name, folge):
    # folge = erwartete Schlag-Folge ab dem letzten Zurücksetzen (None-Einträge ignoriert); danach wieder frei
    def fn():
        seq = [x for x in st.pop("ks", []) if x != "None"]
        jetzt = k_schlag()
        print(f"{TAG} {name}: Folge {seq}, jetzt {jetzt}")
        if seq != folge:
            err(f"{name}: Folge {seq} statt {folge}")
        if jetzt != "None" and folge:
            err(f"{name}: Kombo endet nicht ({jetzt})")
    return fn


def k_proben(t0, t1):
    return [(t0 + i / 30.0, k_probe) for i in range(int((t1 - t0) * 30))]


def k_ausdauer(wert):
    def fn():
        p = pawn()
        p.call_method("ChangeEnergy", (-10000.0, False))
        p.call_method("ChangeEnergy", (float(wert), False))
    return fn


def k_abbruch_start():
    st["kab"] = None
    st["kab0"] = st["t"]


def k_abbruch_probe():
    if st.get("kab") is None and st["t"] > st["kab0"] + 0.05 and k_schlag() == "None":
        st["kab"] = st["t"] - st["kab0"]


def k_abbruch_end():
    # Rolle 0,1 s nach L1: L1 endet erst am Abbruch-Punkt (60 % der Spieldauer: 0,73 s / Tempo 0,8 = 0,91 s -> 0,55 s), nicht sofort, nicht am Ende
    t = st.pop("kab")
    soll = k_bt().get_editor_property("Abbruch")[1]
    print(f"{TAG} Rolle in L1: Schlag endet nach {t} (Abbruch-Punkt {soll:.2f} s)")
    if t is None or not soll - 0.06 <= t <= soll + 0.16:
        err(f"Abbruch-Punkt: Schlag endet nach {t} statt ~{soll:.2f} s")


def k_strg():
    keys = [str(m.get_editor_property("key").get_editor_property("key_name")) for m in unreal.InputSettings.get_input_settings().get_editor_property("action_mappings") if str(m.get_editor_property("action_name")) == "Crouch"]
    print(f"{TAG} Ducken-Tasten {keys}")
    if "LeftControl" in keys or "C" not in keys:
        err(f"Ducken-Tasten falsch: {keys}")


# ---- Kampf Task 3: schwere Schläge (Rechtsklick) – über den echten Server-Weg der Schnellleiste (leeres Fach)
def k_klick(rechts):
    def fn():
        _, man = pcm()
        f = "TryHotbarSlotSubInteraction_Server" if rechts else "TryHotbarSlotMainInteraction_Server"
        frei = next(i for i, r in enumerate(slot_rows(man.get_editor_property("PlayerHotbar"), 12)) if not r or r == "None")
        man.call_method(f, (False, frei))
        man.call_method(f, (True, frei))
    return fn


def k_energie_merken():
    st["e0"] = pawn().get_editor_property("Energy")


def k_energie_soll(kosten):
    def fn():
        d = st.pop("e0") - pawn().get_editor_property("Energy")
        print(f"{TAG} Ausdauer-Verbrauch {d:.1f}")
        if abs(d - kosten) > 1.5:
            err(f"Ausdauer sank um {d:.1f} statt {kosten}")
    return fn


def k_schaden_mittel(key):
    # GetBaseDamage ist absichtlich zufällig (0,8–1,2, Kritische) -> Mittel aus vielen Würfen im selben Bild
    def fn():
        p = pawn()
        w = [p.call_method("GetBaseDamage") for _ in range(400)]
        st[key] = sum(x[0] if isinstance(x, tuple) else x for x in w) / 400.0
        if key == "s_0":
            print(f"{TAG} GetBaseDamage liefert z. B. {w[0]}")
    return fn


def k_schaden_soll(faktor):
    def fn():
        q = st.pop("s_h") / st.pop("s_0")
        print(f"{TAG} Grundschaden im schweren Schlag / ohne Schlag = {q:.2f} (Faktor jetzt {k_bt().get_editor_property('AshSchadenFaktor'):.2f})")
        if abs(q - faktor) > 0.2:
            err(f"Schadens-Faktor wirkt nicht ({q:.2f} statt ~{faktor})")
    return fn


if PART == "faust_schwer_bew":   # Kampf Task 3: H0 aus dem Stand, L L H -> L1 L2 H2, L H L -> L1 H1 L1, Sprint + H -> H0, Ausdauer 15, Schaden x Faktor
    STEPS = [(6.0, setup), (6.5, unequip), (6.8, k_schaden_mittel("s_0")), (7.0, k_energie_merken), (7.0, k_klick(True)), (7.05, k_schaden_mittel("s_h")),
             (7.1, k_energie_soll(15.0)), (7.15, k_schaden_soll(1.8))]
    STEPS += k_proben(7.0, 8.6) + [(8.7, k_soll("Schwer aus dem Stand", ["H0"]))]
    STEPS += [(9.0, k_klick(False)), (9.35, k_klick(False)), (9.7, k_klick(True))] + k_proben(9.0, 12.0) + [(12.1, k_soll("L L Schwer", ["L1", "L2", "H2"]))]
    STEPS += [(12.3, k_klick(False)), (12.65, k_klick(True)), (13.0, k_klick(False))] + k_proben(12.3, 15.0) + [(15.1, k_soll("L Schwer L", ["L1", "H1", "L1"]))]
    STEPS += [(15.2, lambda: frei_on()), (15.3, lambda: pawn().call_method("SetShouldSprint_BPI", (True,))), (17.0, k_klick(True))]
    STEPS += k_proben(17.0, 18.6) + [(18.7, k_soll("Sprint + Schwer", ["H0"])), (18.8, lambda: pawn().call_method("SetShouldSprint_BPI", (False,))),
                                     (18.9, lambda: st.update(sprint=False)), (19.5, None)]
    STEPS.sort(key=lambda x: x[0])


def k_rechts_schwert(release):
    def fn():
        _, man = pcm()
        man.call_method("TryHotbarSlotSubInteraction_Server", (release, st["slot"]))
    return fn


def k_blockt(soll):
    def fn():
        b = pawn().get_editor_property("ShouldBlocking")
        print(f"{TAG} Schwert + Rechtsklick (Server-Weg): ShouldBlocking {b}, Faust-Schlag {k_schlag()}")
        if b != soll or k_schlag() != "None":
            err(f"Schwert-Rechtsklick: ShouldBlocking {b} statt {soll} (Schlag {k_schlag()})")
    return fn


def k_kein_esrpg_block():
    def fn():
        b = pawn().get_editor_property("ShouldBlocking")
        print(f"{TAG} Schwert + Rechtsklick losgelassen: ShouldBlocking {b}, Schlag {k_schlag()}")
        if b:
            err("Schwert-Rechtsklick blockt noch über ESRPG")
    return fn



# ---- Kampf Task 4: Blocken mit Strg (ohne Waffe), Parieren -> Konter (Treffer wie check_combat.py: Schadens-Bibliothek, Testpuppe als Angreifer)
K_DMG_LIB = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_DamageSystemLibrary").generated_class()
K_MELEE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee").generated_class()


def k_puppe():
    return [a for a in unreal.GameplayStatics.get_all_actors_with_tag(world(), "AshKampfPuppe") if a.get_actor_label() == "Kampf_Puppe_A"][0]


def k_bpl(name, *args):
    lib = unreal.get_default_object(K_DMG_LIB)
    try:
        return lib.call_method(name, args + (world(),))
    except TypeError:
        return lib.call_method(name, (world(),) + args)


def k_vor_puppe():
    # vor die Testpuppe stellen und sie ansehen (wie check_combat.py b_setup)
    p, a = pawn(), k_puppe()
    p.set_actor_location(unreal.Vector(600.0, -1300.0, 100.0), False, True)
    d = a.get_actor_location() - p.get_actor_location()
    rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=unreal.MathLibrary.make_rot_from_x(d).yaw)
    p.get_controller().set_control_rotation(rot)
    p.set_actor_rotation(rot, False)
    p.call_method("ChangeHealth", (1000.0, False, None))
    p.call_method("ChangeEnergy", (1000.0, False))


def k_block(an):
    return lambda: k_bt().call_method("BlockTaste", (an,))


def k_treffer():
    p, a = pawn(), k_puppe()
    st["kh"] = (p.get_editor_property("Health"), p.get_editor_property("Energy"))
    data = k_bpl("MakeCommonDamageData", 30.0, K_MELEE, False)
    data = data[-1] if isinstance(data, tuple) else data
    k_bpl("ApplyAdvancedPointDamage", p, data, a.get_actor_location(), unreal.HitResult(), None, a)


def k_treffer_soll(name, leben_weg, ausdauer_weg, konter):
    def fn():
        p, bt = pawn(), k_bt()
        h0, e0 = st.pop("kh")
        dh, de = h0 - p.get_editor_property("Health"), e0 - p.get_editor_property("Energy")
        jetzt = unreal.GameplayStatics.get_time_seconds(world())
        kb = bt.get_editor_property("KonterBis")
        print(f"{TAG} {name}: Leben -{dh:.0f}, Ausdauer -{de:.1f}, Konter-Fenster noch {kb - jetzt:.2f} s, Blockt {bt.get_editor_property('Blockt')}")
        if (dh > 0.5) != leben_weg:
            err(f"{name}: Leben -{dh:.0f} (erwartet {'Treffer' if leben_weg else 'abgefangen'})")
        if abs(de - ausdauer_weg) > 1.0:
            err(f"{name}: Ausdauer -{de:.1f} statt -{ausdauer_weg}")
        if (kb > jetzt) != konter:
            err(f"{name}: Konter-Fenster {'fehlt' if konter else 'offen'}")
    return fn


def k_blockt_soll(soll):
    def fn():
        b, spielt = k_bt().get_editor_property("Blockt"), k_bt().get_editor_property("OptikSpielt") == 1
        arme = schicht_ai(pawn().get_editor_property("mesh")).get_editor_property("AshHasItem")
        print(f"{TAG} Blockt {b}, ShouldBlocking {pawn().get_editor_property('ShouldBlocking')}, Block-Schleife {spielt}, ESRPG-Arme {arme}")
        if b != soll or spielt != soll:
            err(f"Blockt {b} / Block-Schleife {spielt} statt {soll}")
        if arme:
            err("Faust-Block zeigt ESRPG-Arme (AshHasItem)")
    return fn


def k_schlag_soll(name, rolle, faktor=None):
    def fn():
        r, f = k_schlag(), k_bt().get_editor_property("AshSchadenFaktor")
        print(f"{TAG} {name}: Schlag {r}, Schadens-Faktor {f:.1f}")
        if r != rolle or (faktor is not None and abs(f - faktor) > 0.01):
            err(f"{name}: Schlag {r} (Faktor {f:.1f}) statt {rolle}")
    return fn


if PART == "faust_block_bew":   # Kampf Task 4: Block hält (10 Ausdauer), Parieren öffnet Konter (Faktor 2), Block sperrt Schläge, im Wasser kein Block
    STEPS = [(6.0, setup), (6.5, unequip), (6.8, k_vor_puppe), (7.1, k_block(True)), (7.4, k_blockt_soll(True)),
             (7.8, k_treffer), (7.85, k_treffer_soll("Block", False, 10.0, False)), (8.2, k_block(False)), (8.4, k_blockt_soll(False)),
             (9.6, k_vor_puppe), (9.7, k_block(True)), (9.76, k_treffer), (9.8, k_treffer_soll("Parieren", False, 0.0, True)),
             (9.9, k_ruf("Leicht")), (9.95, k_schlag_soll("Konter", "Konter", 2.0)), (10.9, k_block(False)),
             (11.5, k_block(True)), (11.8, k_ruf("Leicht")), (11.85, k_schlag_soll("Klick im Block", "None")), (12.0, k_block(False)),
             (12.5, into_water), (14.0, k_block(True)), (14.3, k_blockt_soll(False)), (14.4, k_block(False)), (14.6, back_to_land), (15.0, None)]


def k_schwert_blockt_soll(soll):
    # wie k_blockt_soll, aber mit Schwert: Block-Schleife im Kanal UpperBody (OptikSchwert), ESRPG-Arme dürfen da sein
    def fn():
        b, spielt, sw = k_bt().get_editor_property("Blockt"), k_bt().get_editor_property("OptikSpielt") == 1, k_bt().get_editor_property("OptikSchwert")
        print(f"{TAG} Schwert: Blockt {b}, Block-Schleife {spielt}, Kanal UpperBody {sw}")
        if b != soll or spielt != soll or sw != soll:
            err(f"Schwert-Block: Blockt {b} / Schleife {spielt} / UpperBody {sw} statt {soll}")
    return fn


# ---- Schwert Teil 3 (23.10. abends): Rechtsklick halten = Aufladen (schwerer Hieb hält am LadePunkt, Montage-Tempo 0, Faktor steigt),
# Loslassen = weiter; dreimal Rechtsklick = schwere Kombo WH -> WH2 -> WH3
def s_laden(label, pause_soll, faktor_min=None):
    def fn():
        bt = k_bt()
        ai = pawn().get_editor_property("mesh").get_anim_instance()
        m = ai.get_current_active_montage()
        rate = ai.montage_get_play_rate(m) if m else -1.0
        w = {k: bt.get_editor_property(k) for k in ("LadePause", "LadeZeit", "SchlagZeit", "AshSchadenFaktor", "SchwerGehalten")}
        print(f"{TAG} Laden {label}: Schlag {k_schlag()}, " + ", ".join(f"{k} {round(v, 2) if isinstance(v, float) else v}" for k, v in w.items()) + f", Montage-Tempo {rate:.2f}, spielt {bool(m) and ai.montage_is_playing(m)}, Montage {m.get_name() if m else None}, irgendeine {ai.is_any_montage_playing()}, UpperBody {ai.is_slot_active('UpperBody')}, DefaultSlot {ai.is_slot_active('DefaultSlot')}, StateSlot {ai.is_slot_active('StateSlot')}, Shooting {ai.is_slot_active('Shooting')}, "
              f"Stelle {ai.montage_get_position(m) if m else -1:.2f}, Slots {[str(s.get_editor_property('slot_name')) for s in m.get_editor_property('slot_anim_tracks')] if m else None}")
        if pause_soll is None:
            return
        if w["LadePause"] != pause_soll:
            err(f"Laden {label}: LadePause {w['LadePause']} statt {pause_soll}")
        spielt = bool(m) and ai.montage_is_playing(m)
        if pause_soll and spielt:
            err(f"Laden {label}: Montage läuft weiter")
        if not pause_soll and m and not spielt:
            err(f"Laden {label}: Montage steht noch")
        if faktor_min is not None and w["AshSchadenFaktor"] < faktor_min:
            err(f"Laden {label}: Schadens-Faktor {w['AshSchadenFaktor']:.2f} < {faktor_min}")
    return fn


if PART == "schwert_laden2_bew":   # Diagnose 23.10.: kurz halten, Montage nach dem Loslassen engmaschig verfolgen
    STEPS = [(6.0, setup), (6.2, lambda: s_gegner_weg()), (6.5, equip("Weapon_Sword")), (9.6, k_ruf("Schwer")), (10.4, k_ruf("SchwerLos"))] +             [(10.3 + 0.1 * i, s_laden(f"t+{0.1 * i:.1f}", None)) for i in range(12)] + [(11.6, None)]
    STEPS.sort(key=lambda x: x[0])
if PART == "schwert_laden_bew":
    STEPS = [(6.0, setup), (6.2, lambda: s_gegner_weg()), (6.5, equip("Weapon_Sword")),
             # 24.10. (S7even: Aufladen wieder weg, schwert_kampf.py LADE_AN = False): Halten darf den Hieb nicht anhalten
             (9.6, k_ruf("Schwer")), (10.3, k_schlag_soll("Rechtsklick gehalten", "WH")), (10.32, s_laden("gehalten 0,7 s", False)),
             (11.5, k_ruf("SchwerLos")),
             (13.5, k_ruf("Schwer")), (13.52, k_ruf("SchwerLos")), (13.6, k_schlag_soll("Kombo 1", "WH")),
             (14.0, k_ruf("Schwer")), (14.02, k_ruf("SchwerLos")), (14.7, k_schlag_soll("Kombo 2", "WH2")),
             (15.0, k_ruf("Schwer")), (15.02, k_ruf("SchwerLos")),
             (15.4, k_schlag_soll("Kombo 3", "WH3")), (16.2, None)]   # 25.10.: PS C3 dauert 0,72 s (BCD B03 länger) -> früher prüfen
    STEPS.sort(key=lambda x: x[0])
if PART == "schwert_rechts_bew":   # Schwert Teil 2 (23.10.): Rechtsklick mit Schwert = schwerer Schlag WH (Faktor 2), Loslassen blockt nicht
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, k_rechts_schwert(False)), (8.1, k_schlag_soll("Schwert Rechtsklick", "WH", 2.0)),
             (8.2, k_rechts_schwert(True)), (8.4, k_kein_esrpg_block()), (11.0, None)]

if PART == "schwert_kampf_bew":   # Schwert Teil 2: Kombo W1 -> W2 (Puffer), Strg-Block mit Schwert, Parieren -> Schwert-Konter WKonter (Faktor 1,5)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, k_vor_puppe), (8.2, k_ruf("Leicht")), (8.25, k_schlag_soll("Schwert 1", "W1", 1.0)),
             (8.5, k_ruf("Leicht")), (9.6, k_schlag_soll("Schwert 2 (Puffer)", "W2")), (12.0, k_vor_puppe),
             (12.1, k_block(True)), (12.4, k_schwert_blockt_soll(True)), (12.5, k_block(False)), (12.8, k_schwert_blockt_soll(False)),
             (13.2, k_vor_puppe), (13.3, k_block(True)), (13.36, k_treffer), (13.4, k_treffer_soll("Schwert-Parade", False, 0.0, True)),
             (13.5, k_ruf("Leicht")), (13.55, k_schlag_soll("Schwert-Konter", "WKonter", 1.5)), (14.5, k_block(False)), (16.0, None)]


# ---- Test-Figur für Schwert-Animationssätze (S7even 24.10., Plan docs/superpowers/plans/2026-10-24-anim-testfigur.md): Bild auf / Bild ab
# wechselt den Satz; die Figur kopiert ihn in die eigenen Bauteile (AshKampf, AshHolster), die Animations-Logik und die Griff-Korrektur
def at_wechsel(schritt):
    return lambda: pawn().call_method("SatzWechsel", (schritt,))


def at_soll(kurz, bs, block, zieh):
    def fn():
        p, k = pawn(), k_bt()
        z = str(k.get_editor_property("Zeilen")[19].row_name)
        b = k.get_editor_property("BlockAnimSchwert").get_name()
        abp = p.get_editor_property("mesh").get_anim_instance()
        bsn = abp.get_editor_property("AshSchwertBS").get_name()
        za = p.get_editor_property("AshHolster").get_editor_property("ZiehAnims")[12].get_name()
        print(f"{TAG} Satz {p.get_editor_property('Satz')}: Zeile {z}, Block {b}, Bewegungsraum {bsn}, Ziehen {za}")
        if z != f"{kurz}_W1" or bsn != bs or b != block or za != zieh:
            err(f"Satz {kurz}: Zeile {z} / Bewegungsraum {bsn} / Block {b} / Ziehen {za}")
    return fn


def at_montage(soll):
    def fn():
        m = pawn().get_editor_property("mesh").get_anim_instance().get_current_active_montage()
        n = m.get_editor_property("slot_anim_tracks")[0].get_editor_property("anim_track").get_editor_property("anim_segments")[0].get_editor_property("anim_reference").get_name() if m else None
        print(f"{TAG} Montage spielt {n}")
        if n != soll:
            err(f"Montage {n} statt {soll}")
    return fn


def at_griff(versetzt):
    def fn():
        w = [a for a in pawn().get_attached_actors() if str(a.get_attach_parent_socket_name()).startswith("AshGrip_Sword")]
        d = w[0].get_editor_property("root_component").get_editor_property("relative_location").length() if w else -1.0
        print(f"{TAG} Schwert in der Hand: {len(w)}, Griff-Versatz {d:.1f} cm")
        if not w or (d > 0.5) != versetzt:
            err(f"Griff-Korrektur {'fehlt' if versetzt else 'unerwartet'} ({d:.1f} cm)")
    return fn


if PART == "animtest_bew":   # Kubold (Satz 4) -> Hieb aus dem Kubold-Satz, 9CG (Satz 6) -> Griff versetzt, zurück auf Satz 1 = heutiger Spiel-Satz
    STEPS = [(6.0, setup), (6.2, lambda: s_gegner_weg()), (6.5, equip("Weapon_Sword")),
             (9.0, at_wechsel(3)), (9.2, at_soll("KUB", "BS_AnimTest_KUB", "A_AT_Sword1h_Guarding_Idle_1", "A_AT_Sword1h_Equip")),
             (9.4, k_ruf("Leicht")), (9.45, k_schlag_soll("Kubold Hieb 1", "W1")), (9.6, at_montage("A_AT_Attack_Place_fast_Rdown_1")),
             (11.5, at_wechsel(2)), (11.7, at_soll("9CG", "BS_AnimTest_9CG", "A_AT_Block_Loop_Seq", "A_AT_Idle_To_Idle_Combat_Seq")), (11.8, at_griff(True)),
             (11.9, lambda: print(f"{TAG} Diagnose Griff: Schlag {k_bt().get_editor_property('Schlag')}, Blockt {k_bt().get_editor_property('Blockt')}, Sprint {pawn().get_editor_property('IsSprinting')}")),
             (12.5, at_wechsel(-5)), (12.7, at_soll("BCD3", "BS_AnimTest_BCD3", "A_Ash_Sword_Block_Loop", "A_Ash_Sword_Sword1h_Equip")), (12.8, at_griff(False)),
             (13.0, None)]


def at_kanaele(label):
    # Diagnose (S7even 24.10.: „Beine und Oberkörper bewegen sich anders“): welche Kanäle laufen beim Laufen mit Schwert, mit welchem Clip
    def fn():
        p = pawn()
        ai = p.get_editor_property("mesh").get_anim_instance()
        aktiv = {k: ai.is_slot_active(k) for k in ("DefaultSlot", "UpperBody", "Shooting", "KampfArme", "StateSlot")}
        clips = []
        m = ai.get_current_active_montage()
        if m:
            for t in m.get_editor_property("slot_anim_tracks"):
                segs = t.get_editor_property("anim_track").get_editor_property("anim_segments")
                clips.append((str(t.get_editor_property("slot_name")), segs[0].get_editor_property("anim_reference").get_name() if segs else None))
        print(f"{TAG} Kanäle {label}: Tempo {p.get_velocity().length():.0f}, aktiv {[k for k, v in aktiv.items() if v]}, Montage {clips}, "
              f"SchwertBeine {ai.get_editor_property('AshSchwertBeine')}, BS {ai.get_editor_property('AshSchwertBS').get_name()}, "
              f"Optik {k_bt().get_editor_property('OptikSpielt')}, Haltung {k_bt().get_editor_property('HaltungAnim').get_name() if k_bt().get_editor_property('HaltungAnim') else None}")
    return fn


AT_OBEN = ["spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "head", "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l", "neck_01"]
AT_UNTEN = ["pelvis", "thigh_l", "calf_l", "foot_l", "ball_l", "thigh_r", "calf_r", "foot_r", "ball_r"]


def at_pose(label, clip):
    # Gelenkwinkel (Eltern-Raum) der Figur gegen den Clip: beste Übereinstimmung über alle Clip-Zeiten, getrennt Oberkörper/Beine.
    # Kommt der ganze Körper aus dem Clip, sind beide klein; überschreibt eine andere Schicht den Oberkörper, ist „oben“ deutlich größer.
    def fn():
        import math
        mesh = pawn().get_editor_property("mesh")
        seq = unreal.load_asset(clip)
        AL = unreal.AnimationLibrary
        live = {b: mesh.get_socket_transform(b, unreal.RelativeTransformSpace.RTS_PARENT_BONE_SPACE).rotation for b in AT_OBEN + AT_UNTEN}
        L = seq.get_play_length()
        def winkel(q1, q2):
            d = abs(q1.x * q2.x + q1.y * q2.y + q1.z * q2.z + q1.w * q2.w)
            return math.degrees(2 * math.acos(min(1.0, d)))
        best = None
        for i in range(60):
            t = L * i / 60
            w = {b: winkel(live[b], AL.get_bone_pose_for_time(seq, b, t, False).rotation) for b in AT_OBEN + AT_UNTEN}
            o, u = sum(w[b] for b in AT_OBEN) / len(AT_OBEN), sum(w[b] for b in AT_UNTEN) / len(AT_UNTEN)
            if best is None or o + u < best[0] + best[1]:
                best = (o, u, t, max(w.items(), key=lambda x: x[1]))
        print(f"{TAG} Pose {label}: Oberkörper {best[0]:.1f}°, Beine {best[1]:.1f}° Abweichung, größtes Gelenk {best[3][0]} {best[3][1]:.1f}° (Clip-Zeit {best[2]:.2f} s)")
        st.setdefault("at_pose", []).append((label, best[0], best[1], best[3][1]))
    return fn


def at_pose_satz(label, art):
    # wie at_pose, Clip aus dem aktuellen Satz der Figur: Stehen = SatzHaltung, Laufen = Probe vorwärts beim Joggen-Tempo des Satzes,
    # Sprint = schnellste Probe vorwärts. Schwellen nach dem Prüfer (24.10.): Mittel oben 2,5° / Beine 3,5°, einzelnes Gelenk 8°
    def fn():
        p = pawn()
        s_ = p.get_editor_property("Satz")
        if art == "Stehen":
            clip = p.get_editor_property("SatzHaltung")[s_]
        else:
            vorn = [x for x in p.get_editor_property("SatzBS")[s_].get_editor_property("sample_data") if abs(x.get_editor_property("sample_value").x) < 1
                    and x.get_editor_property("sample_value").y > 1]
            soll = p.get_editor_property("SatzTempoJoggen")[s_]
            x = max(vorn, key=lambda x: x.get_editor_property("sample_value").y) if art == "Sprint" else                 min(vorn, key=lambda x: abs(x.get_editor_property("sample_value").y - soll))
            clip = x.get_editor_property("animation")
        at_pose(f"Satz {s_ + 1} {label} ({clip.get_name()})", clip.get_path_name().split(".")[0])()
        o, u, m = st["at_pose"][-1][1:]
        if o > 2.5 or u > 3.5 or m > 8.0:
            err(f"Satz {s_ + 1} {label}: Oberkörper {o:.1f}° / Beine {u:.1f}° / Einzelgelenk {m:.1f}° neben dem Clip")
    return fn


def at_tempo_griff(label, tempo_feld):
    # tatsächliches Tempo gegen das Satz-Tempo (±12 %); Schwert-Versatz gegen Kurve AshGriff9CG × Korrektur des Eisenschwerts (10,7 cm, ±1 cm)
    # – AC_AshKampf.GriffKurve, seit 24.10. abends auch in der Test-Figur
    def fn():
        p = pawn()
        s_ = p.get_editor_property("Satz")
        v, soll = p.get_velocity().length(), p.get_editor_property(tempo_feld)[s_]
        w = [a for a in p.get_attached_actors() if str(a.get_attach_parent_socket_name()).startswith("AshGrip_Sword")]
        ist = w[0].get_editor_property("root_component").get_editor_property("relative_location").length() if w else -1.0
        ai = p.get_editor_property("mesh").get_anim_instance()
        k = ai.get_curve_value("AshGriff9CG")
        print(f"{TAG} Satz {s_ + 1} {label}: Tempo {v:.0f} (Satz {soll:.0f}), Richtung im ABP {ai.get_editor_property('Direction(Degree)'):.1f}°, Griff-Kurve {k:.2f}, Versatz {ist:.1f} cm")
        if abs(v - soll) > 0.12 * soll:
            err(f"Satz {s_ + 1} {label}: Tempo {v:.0f} statt {soll:.0f}")
        if ist < 0 or abs(ist - 8.4 * k) > 1.0:   # 25.10.: Eisenschwert seit dem PS-Griff 8,4 cm (vorher 10,7)
            err(f"Satz {s_ + 1} {label}: Schwert-Versatz {ist:.1f} cm passt nicht zur Kurve {k:.2f}")
    return fn


def at_lauf_satz(t, s):
    def platz():
        p = pawn()
        p.set_actor_location_and_rotation(unreal.Vector(4500, 1500, 120), unreal.Rotator(0, 0, 90), False, True)
        p.get_controller().set_control_rotation(unreal.Rotator(0, 0, 90))
        p.get_movement_component().stop_movement_immediately()   # 25.10.: mit der PS-Steuerung (Bremsen 1000) rollt der vorige Sprint sonst noch
    zyklus = 0.17   # Spielzeit zwischen den Bildern ≈ ein Viertel eines Lauf-Zyklus (Prüfer: 2 Bilder lagen fast in derselben Phase)
    gehe = lambda: pawn().call_method("SatzWechsel", (s - pawn().get_editor_property("Satz"),))   # auf Satz s (SatzWechsel rechnet relativ)
    out = [(t, gehe), (t + 0.05, platz), (t + 0.6, at_pose_satz("Stehen", "Stehen")), (t + 0.7, walk_on),
           (t + 2.0, at_pose_satz("Laufen", "Laufen")), (t + 2.02, at_tempo_griff("Laufen", "SatzTempoJoggen")), (t + 2.05, slomo_f(0.25))]
    for k in range(4):
        out += [(t + 2.1 + k * zyklus, nah_bild(f"L{s + 1:02d}_{k}", 90.0, dist=300.0, hoehe=30.0)), (t + 2.105 + k * zyklus, serie_schuss(f"L{s + 1:02d}", k))]
    out += [(t + 2.85, slomo_f(1.0)), (t + 2.9, lambda: st.update(walk=False)),
            (t + 2.95, platz), (t + 3.0, lambda: pawn().call_method("SetShouldSprint_BPI", (True,))), (t + 3.02, lambda: st.update(sprint=True)),
            (t + 4.2, at_pose_satz("Sprint", "Sprint")), (t + 4.22, at_tempo_griff("Sprint", "SatzTempoSprint")),
            (t + 4.3, lambda: pawn().call_method("SetShouldSprint_BPI", (False,))), (t + 4.32, lambda: st.update(sprint=False)), (t + 4.4, nah_zurueck)]
    return out


if PART == "animtest_diag_bew":
    STEPS = [(6.0, setup), (6.2, lambda: s_gegner_weg()), (6.5, equip("Weapon_Sword")), (9.0, at_wechsel(3)),
             (9.3, lambda: pawn().set_actor_location_and_rotation(unreal.Vector(4500, 2300, 120), unreal.Rotator(0, 0, 90), False, True)),
             (9.5, at_kanaele("Stand")), (9.55, at_pose("Kubold Stand", "/Game/Ash/Dev/AnimTest/Clips/KUB/A_AT_Sword1h_Idle")),
             (9.6, walk_on), (11.0, at_kanaele("Laufen")), (11.2, at_pose("Kubold Laufen", "/Game/Ash/Dev/AnimTest/Clips/KUB/A_AT_Sword1h_RunFwdLoop")),
             (11.5, at_pose("Kubold Laufen 2", "/Game/Ash/Dev/AnimTest/Clips/KUB/A_AT_Sword1h_RunFwdLoop")),
             (11.52, at_pose("Gegenprobe Laufen gegen Steh-Clip", "/Game/Ash/Dev/AnimTest/Clips/KUB/A_AT_Sword1h_Idle")), (11.6, lambda: st.update(walk=False)),
             (12.0, lambda: pawn().crouch(False)), (13.0, at_kanaele("geduckt (Haltung soll laufen)")), (13.2, lambda: pawn().un_crouch(False)), (14.0, None)]


def at_ins_tor():
    pawn().set_actor_location(unreal.Vector(4500, 3000, 120), False, True)


def at_ist_testfigur():
    p = pawn()
    print(f"{TAG} gesteuert: {p.get_class().get_name() if p else None}")
    if not p or p.get_class().get_name() != "BP_AshAnimTestFigur_C":
        err(f"nach dem Tor steuert der Spieler {p.get_class().get_name() if p else None}")


if PART == "animtest_tor_bew":   # normale Figur läuft ins Tor der Test-Ecke -> Spieler steuert die Test-Figur
    STEPS = [(6.0, setup), (6.5, at_ins_tor), (13.0, at_ist_testfigur), (13.5, None)]   # Tor lädt die Karte neu (~5 s)


# ---- Handtest 14.10. abends („bewegt sich beim Schlagen vor“): echter, gekürzter Schritt (Root Motion × Schritt-Faktor je Rolle)
def k_ort_merken():
    st["k_ort"] = pawn().get_actor_location()
    st["k_mesh"] = []


def k_mesh_probe():
    # Modell relativ zur Kapsel: ohne Root Motion läuft das Modell vor und springt zurück
    p = pawn()
    st.setdefault("k_mesh", []).append((p.get_editor_property("mesh").get_socket_location("pelvis") - p.get_actor_location()).length())


def k_schritt_soll(name, von, bis):
    def fn():
        p = pawn()
        d = (p.get_actor_location() - st.pop("k_ort"))
        weg = (d.x ** 2 + d.y ** 2) ** 0.5
        mesh = st.pop("k_mesh", [])
        drift = (max(mesh) - min(mesh)) if mesh else 0.0
        skala = p.get_anim_root_motion_translation_scale()
        print(f"{TAG} {name}: Figur {weg:.0f} cm vor, Modell weicht bis {drift:.0f} cm von der Kapsel ab, Skala danach {skala:.2f}")
        if not von <= weg <= bis:
            err(f"{name}: Schritt {weg:.0f} cm statt {von}–{bis}")
        if drift > 25.0:
            err(f"{name}: Modell rutscht {drift:.0f} cm aus der Kapsel (springt zurück)")
        if abs(skala - 1.0) > 0.01:
            err(f"{name}: Root-Motion-Skala bleibt {skala:.2f} (sollte nach dem Schlag 1,0 sein)")
    return fn


if PART == "faust_schritt_bew":   # L1 ~30 cm, H0 ~70 cm echter Schritt, Modell bleibt in der Kapsel, Skala danach 1,0
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, k_ort_merken), (7.0, k_ruf("Leicht"))] + [(7.0 + i / 30.0, k_mesh_probe) for i in range(1, 27)] + \
            [(8.2, k_schritt_soll("Jab (L1)", 18, 45)), (8.6, k_ort_merken), (8.6, k_ruf("Schwer"))] + [(8.6 + i / 30.0, k_mesh_probe) for i in range(1, 33)] + \
            [(10.0, k_schritt_soll("Fronttritt (H0)", 50, 95)), (10.3, None)]
    STEPS.sort(key=lambda x: x[0])


# ---- Handtest 14.10. („macht Ruckler, wenn man im Laufen schlägt“): Tempo und Becken-Weg Bild für Bild beim Joggen mit/ohne Schlag
def k_ruck_start(name):
    def fn():
        st["kr"] = {"name": name, "t": [], "v": [], "b": []}
    return fn


def k_ruck_probe():
    p = pawn()
    if "kr" not in st:
        return
    v = p.get_velocity()
    st["kr"]["t"].append(st["t"])
    st["kr"]["v"].append((v.x ** 2 + v.y ** 2) ** 0.5)
    st["kr"]["b"].append(p.get_editor_property("mesh").get_socket_location("pelvis"))


def k_ruck_end(min_tempo=None):
    return lambda: k_ruck_auswertung(min_tempo)


def k_ruck_auswertung(min_tempo):
    kr = st.pop("kr")
    t, v, b = kr["t"], kr["v"], kr["b"]
    # Becken-Geschwindigkeit (waagerecht) je Bild und ihr größter Sprung von Bild zu Bild = sichtbarer Ruck
    bv = [(((b[i + 1].x - b[i].x) ** 2 + (b[i + 1].y - b[i].y) ** 2) ** 0.5) / max(t[i + 1] - t[i], 1e-3) for i in range(len(b) - 1)]
    spr = [abs(bv[i + 1] - bv[i]) for i in range(len(bv) - 1)]
    k = max(range(len(spr)), key=lambda i: spr[i]) if spr else 0
    kurz = [round(x) for x in v[::6]]
    print(f"{TAG} Ruck {kr['name']}: Tempo alle 0,1 s {kurz}; Becken-Tempo-Sprung max {max(spr) if spr else 0:.0f} cm/s bei +{t[k] - t[0]:.2f} s, "
          f"Mittel {sum(spr) / max(len(spr), 1):.0f}")
    if min_tempo is not None and min(v) < min_tempo:
        err(f"{kr['name']}: Tempo fällt auf {min(v):.0f} (soll über {min_tempo} bleiben)")


if PART == "faust_lauf_ruck_bew":   # Joggen ohne Schlag, Joggen + Jab (Tempo bleibt über 400: nur Oberkörper), Joggen + Fronttritt (nur Messung)
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, lambda: frei_on()),
             (8.0, k_ruck_start("ohne Schlag"))] + [(8.0 + i / 60.0, k_ruck_probe) for i in range(1, 72)] + [(9.25, k_ruck_end()),
             (9.3, k_ruck_start("Jab aus dem Joggen")), (9.35, k_ruf("Leicht"))] + [(9.3 + i / 60.0, k_ruck_probe) for i in range(1, 72)] + [(10.55, k_ruck_end(400)),
             # nach ~4 s Joggen erreicht die Figur die Kante des Testgeländes -> zurück an den Start, neu anlaufen
             (10.6, lambda: st.update(sprint=False)), (10.7, back_to_land), (11.0, lambda: frei_on()),
             (12.0, k_ruck_start("Fronttritt aus dem Joggen")), (12.05, k_ruf("Schwer"))] + [(12.0 + i / 60.0, k_ruck_probe) for i in range(1, 90)] +             [(13.55, k_ruck_end()), (13.6, lambda: st.update(sprint=False)), (14.0, None)]
    # wurden die Schläge wirklich gespielt? (Rolle mitschreiben)
    STEPS += k_proben(9.35, 10.5) + [(10.52, k_soll("Jab aus dem Joggen", ["L1"]))] + k_proben(12.05, 13.5) + [(13.52, k_soll("Fronttritt aus dem Joggen", ["H0"]))]
    STEPS.sort(key=lambda x: x[0])


# ---- Kampf Task 5: Kampfhaltung (R antippen ohne Waffe; automatisch bei Schlag/Block; Ende nach HaltungDauer ohne Kampf oder mit Waffe)
def k_r_tippen():
    pawn().call_method("AshRTippen")


def k_haende_leer():
    h = schicht_ai(pawn().get_editor_property("mesh")).get_editor_property("AshHaltung")
    print(f"{TAG} Voraussetzung leere Hände: Haltung {h}")
    if h != 0:
        err(f"Testvoraussetzung: Hände noch nicht leer (Haltung {h})")


def k_haltung_soll(name, soll, optik=None):
    def fn():
        bt = k_bt()
        h, o = bt.get_editor_property("Haltung"), bt.get_editor_property("OptikSpielt")
        ganz = pawn().get_editor_property("mesh").get_anim_instance().get_editor_property("AshFaustHaltung")
        print(f"{TAG} {name}: Kampfhaltung {h}, Ganzkörper-Haltung im ABP {ganz}, Arm-Schicht spielt {['nichts', 'Block', 'Haltung'][o] if 0 <= o <= 2 else o}, Schlag {k_schlag()}")
        if h != soll:
            err(f"{name}: Kampfhaltung {h} statt {soll}")
        if ganz != soll:
            err(f"{name}: Ganzkörper-Haltung im ABP {ganz} statt {soll}")
        if optik is not None and o != optik:
            err(f"{name}: Arm-Schicht {o} statt {optik}")
    return fn


if PART == "faust_haltung_bew":   # R an/aus, Schlag startet sie, hält bis 8 s nach dem letzten Schlag, Block startet sie, Waffe beendet Haltung + Kombo
    # Fackel ist zu Beginn in der Hand: Wegstecken braucht ~1 s -> erst bei 7,6 s antippen (vorher wackelte die Prüfung)
    STEPS = [(6.0, setup), (6.5, unequip), (7.5, k_haende_leer), (7.6, k_r_tippen), (7.9, k_haltung_soll("R antippen", True, 0)),
             (8.1, k_r_tippen), (8.4, k_haltung_soll("R nochmal", False, 0)),
             (8.6, k_ruf("Leicht")), (8.7, k_haltung_soll("Schlag startet sie", True)),
             (16.6, k_haltung_soll("7 s nach dem Schlag", True, 0)), (17.9, k_haltung_soll("8,5 s nach dem Schlag", False, 0)),
             (18.1, k_block(True)), (18.4, k_haltung_soll("Block startet sie", True, 1)), (18.6, k_block(False)),
             # L1 liefe ohne Waffe bis 19,73 s -> kurz nach dem Wählen des Schwerts muss der Schlag schon beendet sein
             (19.0, k_ruf("Leicht")), (19.2, k_schlag_soll("vor dem Ziehen läuft der Schlag", "L1")), (19.25, equip("Weapon_Sword")),
             (19.6, k_schlag_soll("Waffe gewählt: Schlag sofort zu Ende", "None")),
             (20.8, k_haltung_soll("Waffe gezogen mitten in der Kombo", False, 0)), (20.9, k_schlag_soll("Kombo endet mit Waffe", "None")), (21.2, None)]
    STEPS.sort(key=lambda x: x[0])


def k_blick_soll(name):
    # in der Kampfhaltung schaut die Figur zur Kamera (seitwärts/rückwärts gehen), wie beim Blocken
    def fn():
        p = pawn()
        d = (p.get_actor_rotation().yaw - p.get_control_rotation().yaw + 540.0) % 360.0 - 180.0
        print(f"{TAG} {name}: Figur weicht {d:.0f}° von der Kamera ab")
        if abs(d) > 20.0:
            err(f"{name}: Figur schaut {d:.0f}° neben die Kamera (soll zur Kamera)")
    return fn


if PART == "faust_haltung_lauf_bew":   # Ganzkörper-Kampfhaltung: seitwärts joggen (Tempo 515, Füße, Blick zur Kamera), Sprint beendet sie
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, g_frei_rechts), (7.1, k_r_tippen), (7.3, lambda: st.update(zug=90.0))] + \
            [(8.0 + i / 30.0, lambda: g_probe()) for i in range(30)] + [(9.05, g_tempo_end("Kampfhaltung seitwärts", 515)), (9.1, k_blick_soll("seitwärts")),
             (9.15, k_haltung_soll("beim Seitwärts-Laufen", True)), (9.2, lambda: st.pop("zug", None)),
             (9.6, lambda: frei_on()), (9.7, lambda: pawn().call_method("SetShouldSprint_BPI", (True,))), (10.6, k_haltung_soll("Sprint beendet sie", False)),
             (10.7, lambda: pawn().call_method("SetShouldSprint_BPI", (False,))), (10.8, lambda: st.update(sprint=False)), (11.2, None)]
    STEPS.sort(key=lambda x: x[0])


# ---- Drehen auf der Stelle in der Kampfhaltung (S7even 14.10.: „turn in place fehlt“)
def k_kamera_drehen(grad):
    # Kamera relativ zur Blickrichtung der Figur stellen; Startort für die Wander-Messung merken
    def fn():
        p = pawn()
        r = p.get_control_rotation()
        p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=r.pitch, yaw=p.get_actor_rotation().yaw + grad))
        st["kd"] = {"ort": p.get_actor_location(), "gier": p.get_actor_rotation().yaw, "dreht": False, "weg": 0.0}
    return fn


def k_dreh_probe():
    if "kd" not in st:
        return
    p = pawn()
    st["kd"]["dreht"] = st["kd"]["dreht"] or k_bt().get_editor_property("Dreht")
    st["kd"]["weg"] = max(st["kd"]["weg"], ((p.get_actor_location() - st["kd"]["ort"]) * unreal.Vector(1, 1, 0)).length())


def k_dreh_soll(name, soll_dreh):
    def fn():
        p, kd = pawn(), st.pop("kd")
        rest = (p.get_actor_rotation().yaw - p.get_control_rotation().yaw + 540.0) % 360.0 - 180.0
        gedreht = (p.get_actor_rotation().yaw - kd["gier"] + 540.0) % 360.0 - 180.0
        print(f"{TAG} {name}: Figur drehte sich {gedreht:.0f}°, Rest zur Kamera {rest:.0f}°, Dreh-Schritt gespielt {kd['dreht']}, gewandert {kd['weg']:.0f} cm")
        if soll_dreh and (abs(rest) > 20.0 or not kd["dreht"]):
            err(f"{name}: dreht sich nicht zur Kamera (Rest {rest:.0f}°, Dreh-Schritt {kd['dreht']})")
        if not soll_dreh and (abs(gedreht) > 5.0 or kd["dreht"]):
            err(f"{name}: dreht sich unter der Grenze ({gedreht:.0f}°)")
        if kd["weg"] > 15.0:
            err(f"{name}: Figur wandert {kd['weg']:.0f} cm beim Drehen")
    return fn


if PART == "faust_drehen_bew":   # Kampfhaltung im Stand: Kamera 90° rechts -> Dreh-Schritt; 50° -> bleibt stehen; 180° -> dreht um
    STEPS = [(6.0, setup), (6.5, unequip), (7.5, k_haende_leer), (7.6, k_r_tippen), (8.2, k_kamera_drehen(90.0))] + [(8.2 + i / 30.0, k_dreh_probe) for i in range(1, 40)] + \
            [(9.6, k_dreh_soll("Kamera 90° rechts", True)), (9.8, k_kamera_drehen(-50.0))] + [(9.8 + i / 30.0, k_dreh_probe) for i in range(1, 40)] + \
            [(11.2, k_dreh_soll("Kamera 50° links (unter der Grenze)", False)), (11.4, k_kamera_drehen(180.0))] + [(11.4 + i / 30.0, k_dreh_probe) for i in range(1, 45)] + \
            [(13.0, k_dreh_soll("Kamera 180°", True)), (13.2, None)]
    STEPS.sort(key=lambda x: x[0])


# ---- Rollen in 8 Richtungen (S7even 14.10.: „rückwärts rollen buggt, andere Animation, in alle Richtungen“)
def k_rolle(name, x, y, soll_winkel):
    # Rolle mit Eingabe (x rechts, y vorn); Start merken
    def fn():
        p = pawn()
        p.call_method("ChangeEnergy", (1000.0, False))
        st["kr8"] = {"name": name, "soll": soll_winkel, "ort": p.get_actor_location(), "gier": p.get_actor_rotation().yaw}
        # Alt halten (S7even 15.10.): drücken, nicht loslassen -> nach 0,2 s Rolle (Loslassen danach ändert nichts)
        p.get_component_by_class(DODGE).call_method("AltDruck", (unreal.Vector2D(x, y),))
    return fn


def k_rolle_soll():
    import math
    p, r = pawn(), st.pop("kr8")
    d = p.get_actor_location() - r["ort"]
    rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=r["gier"])
    vor, rechts = unreal.MathLibrary.get_forward_vector(rot), unreal.MathLibrary.get_right_vector(rot)
    w = math.degrees(math.atan2(d.x * rechts.x + d.y * rechts.y, d.x * vor.x + d.y * vor.y))
    weit = math.hypot(d.x, d.y)
    dreh = (p.get_actor_rotation().yaw - r["gier"] + 540.0) % 360.0 - 180.0
    fehler = (w - r["soll"] + 540.0) % 360.0 - 180.0
    print(f"{TAG} Rolle {r['name']}: Richtung {w:.0f}° (soll {r['soll']}°), {weit:.0f} cm, Figur gedreht {dreh:.0f}°, "
          f"Modus {str(p.get_movement_component().get_editor_property('movement_mode')).split('.')[-1][:14]}, Ort {p.get_actor_location()}")
    if abs(fehler) > 25.0 or weit < 250.0:
        err(f"Rolle {r['name']}: Richtung {w:.0f}° statt {r['soll']}° oder zu kurz ({weit:.0f} cm)")
    if abs(dreh) > 15.0:
        err(f"Rolle {r['name']}: Figur dreht sich {dreh:.0f}° (soll nicht herumgerissen werden)")


def k_freier_platz():
    # freieste Stelle im Testgelände (kürzester freier Weg in 8 Richtungen am längsten), Blick weg von Gegnern (sonst Bogen-Rolle)
    import math
    p, w = pawn(), world()
    mitte = p.get_actor_location()
    halb = p.get_editor_property("capsule_component").get_scaled_capsule_half_height()
    gegner = [a.get_actor_location() for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Character) if a != p]
    wasser = list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume").generated_class()))
    ohne = [p] + wasser   # Wasser-Oberfläche ist kein Boden
    best = None
    for gx in range(-8, 9):
        for gy in range(-8, 9):
            o = mitte + unreal.Vector(gx * 300.0, gy * 300.0, 0.0)
            boden = unreal.SystemLibrary.line_trace_single(w, o + unreal.Vector(0, 0, 300), o - unreal.Vector(0, 0, 600),
                                                           unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ohne, unreal.DrawDebugTrace.NONE, True)
            if not boden:
                continue
            fuss = boden.to_tuple()[4]
            if abs(fuss.z - (mitte.z - halb)) > 50.0:   # nur dieselbe Bodenhöhe (sonst landet die Prüfung im Wasserbecken)
                continue
            brust = fuss + unreal.Vector(0, 0, 100)
            frei = []
            for yaw in range(0, 360, 45):
                d = unreal.MathLibrary.get_forward_vector(unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
                hit = unreal.SystemLibrary.line_trace_single(w, brust, brust + d * 700.0, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                              False, ohne, unreal.DrawDebugTrace.NONE, True)
                frei.append((hit.to_tuple()[4] - brust).length() if hit else 700.0)
            weg = min(frei) - (200.0 if any((g - fuss).length() < 900.0 for g in gegner) else 0.0)
            if not best or weg > best[0]:
                best = (weg, fuss)
    weg, fuss = best
    p.set_actor_location(fuss + unreal.Vector(0, 0, halb + 2.0), False, True)
    # Blick so, dass kein Gegner vorn liegt
    def vorn_frei(yaw):
        f = unreal.MathLibrary.get_forward_vector(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        return all(math.degrees(math.acos(max(-1.0, min(1.0, ((g - fuss) * unreal.Vector(1, 1, 0)).normal().dot(f))))) > 60.0
                   or (g - fuss).length() > 1200.0 for g in gegner)
    yaw = next((float(y) for y in range(0, 360, 15) if vorn_frei(float(y))), 0.0)
    rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)
    p.set_actor_rotation(rot, False)
    p.get_controller().set_control_rotation(rot)
    print(f"{TAG} freier Platz: rundum mindestens {weg:.0f} cm frei, Blick {yaw:.0f}°")
    if weg < 450.0:
        err(f"Testgelände: kein Platz mit 4,5 m rundum (nur {weg:.0f} cm)")


if PART == "rollen8_bew":   # 8 Richtungen, paarweise hin und zurück (bleibt im Testgelände): Richtung stimmt, weit genug, Figur dreht nicht
    FOLGE = [("vorn", 0, 1, 0), ("zurück", 0, -1, 180), ("links", -1, 0, -90), ("rechts", 1, 0, 90),
             ("vorn-links", -0.7, 0.7, -45), ("hinten-rechts", 0.7, -0.7, 135), ("vorn-rechts", 0.7, 0.7, 45), ("hinten-links", -0.7, -0.7, -135)]
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, k_freier_platz)]
    for k, (n, x, y, w) in enumerate(FOLGE):
        STEPS += [(7.5 + k * 2.0, k_rolle(n, x, y, w)), (9.2 + k * 2.0, k_rolle_soll)]
    STEPS += [(7.5 + len(FOLGE) * 2.0, None)]


# ---- Rolle im Ausholen (check_combat „früh“ wackelte 14.10.): Schwertschlag + Rolle im selben Bild, ohne und mit Treffer-Reaktion davor
def a_schlag(fall, rolle=0.0):
    # rolle: Sekunden nach Schlagbeginn bis zum Ausweich-Befehl (0 = selbes Bild, None = keine Rolle)
    def fn():
        import re
        pl = pawn()
        pl.call_method("ChangeEnergy", (1000.0, False))
        h = unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player"), row_name="Attack_Sword_A1")
        res = pl.call_method("FindInteractionPlayData", (h,))
        data = res[-1] if isinstance(res, tuple) else res
        names = re.findall(r"(?:^\(|,)((?:MontageToPlay|AnimationToPlay)_[0-9A-Za-z_]+)=", data.export_text())
        pl.call_method("TryPlayMontageOrAnimation", tuple(data.get_editor_property(n) for n in names[:2]))
        st["ah"] = {"fall": fall, "gt0": unreal.GameplayStatics.get_time_seconds(world()), "log": [], "rolle": rolle}
        if rolle == 0.0:
            pl.get_component_by_class(DODGE).call_method("QueueDodge", (unreal.Vector2D(-1.0, 0.0),))
    return fn


def a_probe():
    if "ah" not in st:
        return
    pl = pawn()
    ai = pl.get_editor_property("mesh").get_anim_instance()
    m = ai.get_current_active_montage() if ai else None
    t = unreal.GameplayStatics.get_time_seconds(world()) - st["ah"]["gt0"]
    if st["ah"]["rolle"] and t >= st["ah"]["rolle"]:
        st["ah"]["rolle"] = None
        pl.get_component_by_class(DODGE).call_method("QueueDodge", (unreal.Vector2D(-1.0, 0.0),))
    st["ah"]["log"].append((round(unreal.GameplayStatics.get_time_seconds(world()) - st["ah"]["gt0"], 3), pl.get_editor_property("IsAttacking"),
                            pl.get_editor_property("UpperBody"), m.get_name() if m else None, round(ai.montage_get_position(m), 2) if m else -1,
                            round(pl.get_component_by_class(DODGE).get_editor_property("LastDodge") - st["ah"]["gt0"], 2)))


def a_soll():
    a = st.pop("ah")
    roll = a["log"][-1][5] if a["log"] else -1.0
    print(f"{TAG} Ausholen {a['fall']}: Rolle bei {roll:.2f} s, Verlauf (t, greift an, Oberkörper, Montage, Pos, Rolle) {a['log'][:8]}")
    if 0.0 <= roll < 0.30:
        err(f"Ausholen {a['fall']}: Rolle bei {roll:.2f} s erlaubt – sollte bis zum Treffer gesperrt sein")


def a_treffer():
    pl, pu = pawn(), k_puppe()
    lib = unreal.get_default_object(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_DamageSystemLibrary").generated_class())
    mt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee").generated_class()
    def bpl(name, *args):
        try:
            return lib.call_method(name, args + (world(),))
        except TypeError:
            return lib.call_method(name, (world(),) + args)
    pl.call_method("ChangeHealth", (1000.0, False, None))
    d = bpl("MakeCommonDamageData", 10.0, mt, False)
    d = d[-1] if isinstance(d, tuple) else d
    bpl("ApplyAdvancedPointDamage", pl, d, pu.get_actor_location(), unreal.HitResult(), None, pu)
    ai = pl.get_editor_property("mesh").get_anim_instance()
    m = ai.get_current_active_montage() if ai else None
    print(f"{TAG} Treffer: Reaktion {m.get_name() if m else None}")


if PART == "ausholen_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (8.0, a_schlag("ohne Treffer davor"))]
    STEPS += [(8.0 + i / 60.0, a_probe) for i in range(1, 50)] + [(9.0, a_soll), (11.0, a_treffer), (11.6, a_schlag("0,6 s nach Treffer"))]
    STEPS += [(11.6 + i / 60.0, a_probe) for i in range(1, 50)] + [(12.6, a_soll), (14.0, a_schlag("nur Schlag", None))]
    STEPS += [(14.0 + i / 60.0, a_probe) for i in range(1, 50)] + [(15.0, a_soll), (16.5, a_schlag("Rolle nach 0,1 s", 0.1))]
    STEPS += [(16.5 + i / 60.0, a_probe) for i in range(1, 50)] + [(17.5, a_soll), (18.0, None)]


# ---- Lauf-Angriff-Weg (S7even 14.10.: „im Sprint 1 bis 2 m weiter, mehr Wumms“ -> SCHRITT_CM Lauf 330, „mach mal 3,5 m“): ein Klick im Sprint
def k_lauf_start():
    st["lw"] = {"an": None, "ende": None}
    k_bt().call_method("Leicht")


def k_lauf_probe():
    lw = st.get("lw")
    if not lw:
        return
    s_, ort = k_schlag(), pawn().get_actor_location()
    if s_ == "Lauf" and lw["an"] is None:
        lw["an"] = ort
    elif lw["an"] is not None and s_ != "Lauf" and lw["ende"] is None:
        lw["ende"] = ort


def k_lauf_soll():
    lw = st.pop("lw")
    if lw["an"] is None or lw["ende"] is None:
        err(f"Lauf-Angriff: kein vollständiger Lauf-Angriff gemessen ({lw})")
        return
    d = lw["ende"] - lw["an"]
    weit = (d.x * d.x + d.y * d.y) ** 0.5
    print(f"{TAG} Lauf-Angriff: Weg während des Schlags {weit:.0f} cm (Wurzelweg 330, Ziel 3,5 m)")
    if not 320.0 <= weit <= 390.0:
        err(f"Lauf-Angriff: {weit:.0f} cm statt ca. 350")


if PART == "faust_lauf_weit_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, lambda: frei_on()), (7.1, lambda: pawn().call_method("SetShouldSprint_BPI", (True,))),
             (8.8, k_lauf_start)] + [(8.8 + i / 60.0, k_lauf_probe) for i in range(1, 96)]
    STEPS += [(10.45, k_lauf_soll), (10.5, lambda: pawn().call_method("SetShouldSprint_BPI", (False,))), (10.6, lambda: st.update(sprint=False)), (11.0, None)]


# ---- Kamera-Stoß beim eigenen Treffer (Wumms-Plan Task 2, S7even 14.10.): Jab auf die Puppe -> Kamera stößt >= 8 cm vor, danach zurück
def k_stoss_ziel():
    # echter Bandit (die Kampf-Puppen sind ESRPG-Figuren ohne Ash-Treffer-Haken); KI bleibt an (angehalten stand er auf MOVE_None)
    z = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Character) if a.get_actor_label() == "Kampf_Bandit_A")
    z.call_method("ChangeHealth", (1000.0, False, None))
    return z


def k_stoss_start(schwer, wumms=True):
    def fn():
        k_vor_puppe()
        pawn().call_method("AshWumms", (wumms,))
        pl, pu = pawn(), k_stoss_ziel()
        d = pu.get_actor_location() - pl.get_actor_location()
        d.z = 0.0
        pl.set_actor_location(pu.get_actor_location() - d.normal() * 110.0 + unreal.Vector(0, 0, 5), False, True)
        rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=unreal.MathLibrary.make_rot_from_x(d).yaw)
        pl.get_controller().set_control_rotation(rot)
        pl.set_actor_rotation(rot, False)
        st["ks_umkreis"] = {a.get_actor_label(): (a.get_editor_property("Health"), a.get_actor_location()) for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Character)
                            if a != pl and (a.get_actor_location() - pl.get_actor_location()).length() < 500.0}
        st["ks_st"] = {"hp": pu.get_editor_property("Health"), "log": [], "t0": unreal.GameplayStatics.get_time_seconds(world()), "schwer": schwer,
                       "wumms": wumms, "orte": []}
        k_bt().call_method("Schwer" if schwer else "Leicht")
    return fn


def k_stoss_probe():
    ks = st.get("ks_st")
    if not ks:
        return
    pl, pu = pawn(), k_stoss_ziel()
    pcm = unreal.GameplayStatics.get_player_camera_manager(world(), 0)
    cam = pl.get_component_by_class(unreal.CameraComponent)
    vor = unreal.MathLibrary.get_forward_vector(pcm.get_camera_rotation())
    ks["orte"].append(pu.get_actor_location())
    # Treffer-Effekt (SpawnEmitterAtLocation hängt die Komponente an die WorldSettings)
    for c in world().get_world_settings().get_components_by_class(unreal.ParticleSystemComponent):
        t = c.get_editor_property("template")
        if t and c.is_active():
            ks.setdefault("fx", set()).add(t.get_name())
    ab = pu.get_component_by_class(unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshBandit").generated_class())
    if ab:   # Taumeln: wie lange der Bandit noch ohne KI ist
        ks["taumel"] = max(ks.get("taumel", 0.0), ab.get_editor_property("StaggerUntil") - unreal.GameplayStatics.get_time_seconds(world()))
    cm = pu.get_editor_property("character_movement")
    ks.setdefault("zustand", []).append((round(unreal.GameplayStatics.get_time_seconds(world()) - ks["t0"], 2), pu.get_editor_property("IsBlocking"),
                                         round(pu.get_velocity().length()), str(cm.movement_mode).split(".")[-1][:8] if cm else None))
    ks["log"].append((round(unreal.GameplayStatics.get_time_seconds(world()) - ks["t0"], 2), pu.get_editor_property("Health"),
                      round((pcm.get_camera_location() - cam.get_world_location()).dot(vor), 1)))


def k_stoss_soll():
    ks = st.pop("ks_st")
    log = ks["log"]
    # Treffer-Zeitpunkt: Leben sinkt – oder (eingefrorene Test-Banditen im Prüf-Aufbau nehmen keinen Schaden) Ziel rutscht / Kamera stößt
    treffer = next((t for (t, hp, v), o in zip(log, ks["orte"]) if hp < ks["hp"] - 0.1 or v > 1.0 or (o - ks["orte"][0]).length() > 2.0), None)
    name = ("Fronttritt" if ks["schwer"] else "Jab") + ("" if ks["wumms"] else " (Wumms aus)")
    if treffer is None and not ks["wumms"]:
        # Wumms aus: kein Rutschen, kein Kamera-Stoß – Treffer dann am Treffer-Effekt erkennen (Review 15.10.: sonst galt „gar nicht
        # getroffen“ als bestanden)
        fx = sorted(ks.get("fx", set()))
        print(f"{TAG} Kamera-Stoß {name}: nichts bewegt, Kamera ruhig (Kamera max {max((v for _, _, v in log), default=0):.1f} cm), Effekte {fx}")
        if "P_Blood_Splat_Cone" not in fx and "P_Sparks_E" not in fx:
            err(f"Wumms aus: kein Treffer erkannt (weder Bewegung noch Blut/Funken)")
        pawn().call_method("AshWumms", (True,))
        return
    if treffer is None:
        z = k_stoss_ziel()
        for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Character):
            if a.get_actor_label() in st.get("ks_umkreis", {}):
                h0, o0 = st["ks_umkreis"][a.get_actor_label()]
                print(f"{TAG} Umkreis {a.get_actor_label()} ({a.get_class().get_name()}): Leben {h0:.0f} -> {a.get_editor_property('Health'):.0f}, bewegt {(a.get_actor_location() - o0).length():.0f} cm")
        d = ks["orte"][-1] - ks["orte"][0] if ks["orte"] else unreal.Vector()
        print(f"{TAG} Zustand Ziel (t, blockt, Tempo, Modus): {[z_ for z_ in ks.get('zustand', []) if 0.3 <= z_[0] <= 0.9]}")
        err(f"Kamera-Stoß {name}: Ziel nicht getroffen (Leben {ks['hp']:.0f} -> {log[-1][1] if log else '?'}, blockt {z.get_editor_property('IsBlocking')}, "
            f"kann Schaden nehmen {z.get_editor_property('bCanBeDamaged')}, gerutscht {(d.x * d.x + d.y * d.y) ** 0.5:.0f} cm, "
            f"Abstand {(z.get_actor_location() - pawn().get_actor_location()).length():.0f} cm, Kamera max {max((v for _, _, v in log), default=0):.1f})")
        return
    spitze = max(v for t, _, v in log if treffer - 0.05 <= t <= treffer + 0.3)
    danach = max(abs(v) for t, _, v in log if t >= treffer + 0.5) if any(t >= treffer + 0.5 for t, _, _ in log) else None
    # Rückstoß (Wumms Task 1): Weg der Puppe vom Treffer bis zum Ende der Messung (waagrecht)
    i0 = next(i for i, (t, hp, _) in enumerate(log) if t == treffer)
    d = ks["orte"][-1] - ks["orte"][max(0, i0 - 1)]
    weg = (d.x * d.x + d.y * d.y) ** 0.5
    st.setdefault("rueck", {})[name] = weg
    print(f"{TAG} Kamera-Stoß {name}: Treffer bei {treffer:.2f} s, Kamera vor um {spitze:.1f} cm, 0,5 s danach {danach} cm, Puppe rutscht {weg:.0f} cm, Verlauf {log[:30:2]}")
    if not ks["wumms"]:
        # ohne Wumms bleibt nur das Stolpern der Treffer-Animation (42 cm, Liste A3), kein Rückstoß obendrauf, kein Kamera-Stoß
        if spitze > 1.0 or weg > 18.0:
            err(f"Wumms aus: Kamera {spitze:.1f} cm / Puppe {weg:.0f} cm – sollte 0 bzw. höchstens das Stolpern (10,5 cm) sein")
        pawn().call_method("AshWumms", (True,))
        return
    fx = sorted(ks.get("fx", set()))
    print(f"{TAG} Treffer-Effekt {name}: {fx}")
    if "P_Blood_Splat_Cone" not in fx and "P_Sparks_E" not in fx:
        err(f"Treffer-Effekt {name}: kein Blut/Funken gesehen ({fx})")
    taumel = ks.get("taumel", 0.0)
    print(f"{TAG} Taumeln {name}: Bandit ohne KI noch bis zu {taumel:.2f} s")
    if ks["schwer"] and not 0.4 <= taumel <= 0.7:
        err(f"Taumeln {name}: {taumel:.2f} s (soll 0,6 s)")
    if not ks["schwer"] and taumel > 0.05:
        err(f"Taumeln {name}: leichter Schlag ließ taumeln ({taumel:.2f} s)")
    # S7even 15.10.: Jab 20 cm, Tritte 72 cm – plus 42 cm Wurzelweg der Treffer-Animation (Gegner_Treffer_*, Liste A3)
    soll = (72.0 if ks["schwer"] else 20.0) + 10.5   # Stolpern 10,5 cm (S7even Handtest 15.10.: zweimal halbiert, bewegung_setup treffer_weg)
    if abs(weg - soll) > 8.0:
        err(f"Rückstoß {name}: Ziel {weg:.0f} cm weg (soll {soll:.0f} cm)")
    if spitze < (14.0 if ks["schwer"] else 8.0):
        err(f"Kamera-Stoß {name}: nur {spitze:.1f} cm (erwartet >= {14 if ks['schwer'] else 8} cm)")
    if danach is None or danach > 1.0:
        err(f"Kamera-Stoß {name}: Kamera kommt nicht zurück ({danach} cm)")


if PART == "kamera_stoss_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, k_stoss_start(False))] + [(7.0 + i / 60.0, k_stoss_probe) for i in range(1, 100)] + [(8.7, k_stoss_soll)]
    STEPS += [(9.5, k_stoss_start(True))] + [(9.5 + i / 60.0, k_stoss_probe) for i in range(1, 110)] + [(11.4, k_stoss_soll)]
    STEPS += [(12.0, k_stoss_start(False, False))] + [(12.0 + i / 60.0, k_stoss_probe) for i in range(1, 100)] + [(13.7, k_stoss_soll), (13.9, None)]


# ---- Springen/Landen (S7even 15.10.: „beim Springen/Landen kein Geräusch“): spielt das Schritt-Bauteil Jump/Land?
def k_sprung():
    # Schritt-Bauteile melden jeden gespielten Schritt (OnFootstepPlayed: Ort, Gangart, Untergrund, …)
    st["fslog"] = []
    t0 = unreal.GameplayStatics.get_time_seconds(world())
    for c in pawn().get_components_by_class(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_FootstepComponent").generated_class()):
        d = c.get_editor_property("OnFootstepPlayed")
        d.add_callable(lambda *a: st["fslog"].append((round(unreal.GameplayStatics.get_time_seconds(world()) - t0, 2), str(a[1]) if len(a) > 1 else str(a))))
        c.set_editor_property("OnFootstepPlayed", d)
    pawn().jump()


def k_sprung_soll():
    log = st.pop("fslog", [])
    print(f"{TAG} Sprung: gespielte Schritte (s nach Absprung, Gangart) {log[:12]}")
    if not any("LAND" in x[1].upper() for x in log):
        err(f"Landen: kein Land-Schritt gespielt ({log[:6]})")
    if not any("JUMP" in x[1].upper() for x in log):
        err(f"Springen: kein Jump-Schritt gespielt ({log[:6]})")


if PART == "landen_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (7.5, k_sprung), (9.6, k_sprung_soll), (9.8, None)]


# ---- Block-Bruch (Liste A1, 15.10.): Spieler ohne Ausdauer im Block -> Deckung bricht; Bandit nach 3 Treffern gegen den Block
def k_bruch_soll(name, blockt_soll, gesperrt):
    def fn():
        bt = k_bt()
        rest = bt.get_editor_property("BlockGesperrtBis") - unreal.GameplayStatics.get_time_seconds(world())
        b = bt.get_editor_property("Blockt")
        print(f"{TAG} Block-Bruch {name}: Blockt {b}, gesperrt noch {rest:.2f} s")
        if b != blockt_soll:
            err(f"Block-Bruch {name}: Blockt {b} statt {blockt_soll}")
        if gesperrt and not 0.3 <= rest <= 0.85:
            err(f"Block-Bruch {name}: Sperre {rest:.2f} s (soll bis 0,8 s)")
    return fn


def k_bandit_vor():
    pl, z = pawn(), k_stoss_ziel()
    d = z.get_actor_location() - pl.get_actor_location()
    d.z = 0.0
    pl.set_actor_location(z.get_actor_location() - d.normal() * 110.0 + unreal.Vector(0, 0, 5), False, True)
    rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=unreal.MathLibrary.make_rot_from_x(d).yaw)
    pl.get_controller().set_control_rotation(rot)
    pl.set_actor_rotation(rot, False)
    pl.call_method("ChangeEnergy", (1000.0, False))
    # Blocken über ESRPG (Variablen sind von außen gesperrt): Wunsch + Zustand IsBlocking (E_InteractionState 3)
    z.call_method("SetBlockingMode", (True,))
    cdo = unreal.get_default_object(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/AnimNotifyes/BP_NotifyState_InteractionState").generated_class())
    E = None
    for k in ("InteractionState", "NewState", "Selection", "State"):
        try:
            E = type(cdo.get_editor_property(k))
            break
        except Exception:
            pass
    z.call_method("SetInteractionState", (next(m for m in E if m.value == 3), True))


def k_bandit_bruch_soll(nach, soll_bricht):
    def fn():
        z = k_stoss_ziel()
        ab = z.get_component_by_class(unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshBandit").generated_class())
        taumel = ab.get_editor_property("StaggerUntil") - unreal.GameplayStatics.get_time_seconds(world())
        blockt = z.get_editor_property("IsBlocking")
        print(f"{TAG} Bandit-Block nach {nach}: Schläge bisher {st.get('ks', [])}, Faktor {k_bt().get_editor_property('AshSchadenFaktor'):.2f}")
        print(f"{TAG} Bandit-Block nach {nach} Jab(s): blockt {blockt}, Zähler {ab.get_editor_property('BlockTreffer'):.1f}, taumelt noch {taumel:.2f} s")
        if soll_bricht and (blockt or taumel < 0.2):
            err(f"Bandit-Block-Bruch nach {nach} Jabs: blockt {blockt}, taumelt {taumel:.2f} s")
        # 15.10.: stehende Banditen bewegen sich jetzt (Rückstoß/Stolpern, bandit_ohne_ki.py) – ESRPG lässt die erzwungene Deckung
        # dabei fallen; darum vor jedem Jab neu blocken (k_bandit_vor) und hier nur prüfen, dass der Zähler noch nicht gebrochen hat
        if not soll_bricht and (taumel > 0.05 or ab.get_editor_property("BlockTreffer") < nach - 0.01):
            err(f"Bandit-Block nach {nach} Jab(s) schon gebrochen (Zähler {ab.get_editor_property('BlockTreffer'):.1f}, taumelt {taumel:.2f} s)")
    return fn


if PART == "blockbruch_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (6.8, k_vor_puppe), (7.1, k_block(True)), (7.3, k_ausdauer(2)), (7.5, k_treffer),
             (7.6, k_treffer_soll("Block ohne Ausdauer", True, 0.0, False)), (7.65, k_bruch_soll("nach Treffer", False, True)),
             (7.8, k_block(True)), (7.9, k_bruch_soll("Block während Sperre", False, False)), (7.95, k_block(False)),
             (8.6, k_block(True)), (8.7, k_bruch_soll("Block nach der Sperre", True, False)), (8.8, k_block(False)),
             (9.5, k_bandit_vor), (9.6, k_ruf("Leicht"))] + k_proben(9.6, 12.3) + [ (10.5, k_bandit_bruch_soll(1, False)), (10.55, k_bandit_vor), (10.6, k_ruf("Leicht")),
             (11.5, k_bandit_bruch_soll(2, False)), (11.55, k_bandit_vor), (11.6, k_ruf("Leicht")), (12.4, k_bandit_bruch_soll(3, True)), (12.6, None)]
    STEPS.sort(key=lambda x: x[0])


# ---- Kurzer Ausweichschritt in der Kampfhaltung (Liste A2, 15.10.): 8 Richtungen, ~150 cm, keine Drehung, 10 Ausdauer
def k_schritt(name, x, y, soll_winkel):
    def fn():
        p = pawn()
        p.call_method("ChangeEnergy", (1000.0, False))
        st["kr8"] = {"name": name, "soll": soll_winkel, "ort": p.get_actor_location(), "gier": p.get_actor_rotation().yaw,
                     "e": p.get_editor_property("Energy")}
        # Alt kurz tippen (S7even 15.10.): drücken, nach 0,05 s loslassen -> Schritt
        p.get_component_by_class(DODGE).call_method("AltDruck", (unreal.Vector2D(x, y),))
    return fn


def k_schritt_soll():
    import math
    p, r = pawn(), st.pop("kr8")
    d = p.get_actor_location() - r["ort"]
    rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=r["gier"])
    vor, rechts = unreal.MathLibrary.get_forward_vector(rot), unreal.MathLibrary.get_right_vector(rot)
    w = math.degrees(math.atan2(d.x * rechts.x + d.y * rechts.y, d.x * vor.x + d.y * vor.y))
    weit, kosten = math.hypot(d.x, d.y), r["e"] - r.get("e_nach", p.get_editor_property("Energy"))
    dreh = (p.get_actor_rotation().yaw - r["gier"] + 540.0) % 360.0 - 180.0
    fehler = (w - r["soll"] + 540.0) % 360.0 - 180.0
    print(f"{TAG} Schritt {r['name']}: Richtung {w:.0f}° (soll {r['soll']}°), {weit:.0f} cm, gedreht {dreh:.0f}°, Ausdauer -{kosten:.0f}, Haltung {k_bt().get_editor_property('Haltung')}")
    if abs(fehler) > 25.0 or not 110.0 <= weit <= 210.0:
        err(f"Schritt {r['name']}: Richtung {w:.0f}° statt {r['soll']}° oder Weg {weit:.0f} cm (soll ~150)")
    if abs(dreh) > 15.0:
        err(f"Schritt {r['name']}: Figur dreht sich {dreh:.0f}°")
    if abs(kosten - 10.0) > 1.0:
        err(f"Schritt {r['name']}: Ausdauer -{kosten:.0f} statt 10")


def k_schritt_frei():
    # S7even 15.10.: „nach dem Ausfallschritt reagiert der Char kurz nicht“ -> 0,65 s nach dem Tippen frei
    p = pawn()
    ai = p.get_editor_property("mesh").get_anim_instance()
    m = ai.get_current_active_montage() if ai else None
    gesperrt = p.get_controller().is_move_input_ignored()
    print(f"{TAG} Schritt danach: Eingabe gesperrt {gesperrt}, Animation aktiv {m.get_name() if m else None}")
    if gesperrt or m:
        err(f"nach dem Schritt noch blockiert (Eingabe gesperrt {gesperrt}, Animation {m.get_name() if m else None})")


if PART == "schritte8_bew":   # wie rollen8_bew, aber Alt kurz getippt (Schritt)
    FOLGE = [("vorn", 0, 1, 0), ("zurück", 0, -1, 180), ("links", -1, 0, -90), ("rechts", 1, 0, 90),
             ("vorn-links", -0.7, 0.7, -45), ("hinten-rechts", 0.7, -0.7, 135), ("vorn-rechts", 0.7, 0.7, 45), ("hinten-links", -0.7, -0.7, -135)]
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, k_freier_platz), (7.5, k_haende_leer)]
    for k, (n, x, y, w) in enumerate(FOLGE):
        # Ausdauer direkt nach dem Schritt messen (danach erholt sie sich wieder)
        STEPS += [(8.0 + k * 1.6, k_schritt(n, x, y, w)), (8.05 + k * 1.6, lambda: pawn().get_component_by_class(DODGE).call_method("AltLos")),
                  (8.25 + k * 1.6, lambda: st["kr8"].update(e_nach=pawn().get_editor_property("Energy"))), (8.7 + k * 1.6, k_schritt_frei),
                  (9.3 + k * 1.6, k_schritt_soll)]
    STEPS += [(8.0 + len(FOLGE) * 1.6, None)]


# ---- Treffer-Reaktion je Richtung bei Banditen (Liste A3, 15.10.)
def k_seite(seite):
    def fn():
        pl, z = pawn(), k_stoss_ziel()
        st["kseite"] = z.get_actor_location()
        v = z.get_actor_forward_vector() if seite in "FB" else z.get_actor_right_vector()
        if seite in "BL":
            v = v * -1.0
        v.z = 0.0
        pl.set_actor_location(z.get_actor_location() + v.normal() * 110.0 + unreal.Vector(0, 0, 5), False, True)
        rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=unreal.MathLibrary.make_rot_from_x(v * -1.0).yaw)
        pl.get_controller().set_control_rotation(rot)
        pl.set_actor_rotation(rot, False)
        pl.call_method("ChangeEnergy", (1000.0, False))
        k_bt().call_method("Leicht")
    return fn


def k_seite_soll(seite):
    def fn():
        z = k_stoss_ziel()
        zeile = str(z.get_editor_property("DefaultHitReactionAnim").get_editor_property("row_name"))
        ai = z.get_editor_property("mesh").get_anim_instance()
        m = ai.get_current_active_montage() if ai else None
        anim = None
        if m:
            try:
                anim = m.get_editor_property("slot_anim_tracks")[0].get_editor_property("anim_track").get_editor_property("anim_segments")[0].get_editor_property("anim_reference").get_name()
            except Exception:
                anim = m.get_name()
        print(f"{TAG} Treffer von {seite}: Zeile {zeile}, Bandit spielt {anim}")
        if zeile != f"Gegner_Treffer_{seite}":
            err(f"Treffer von {seite}: Zeile {zeile} statt Gegner_Treffer_{seite}")
        if anim != f"AS_BH_Hurt_Light_{seite}_Seq_Jess":
            err(f"Treffer von {seite}: Bandit spielt {anim}")
    return fn


def k_seite_weg(seite):
    # S7even 15.10. „kein Unterschied“: der stehende Bandit (ohne KI) muss in Schlagrichtung stolpern (Rückstoß + Wurzelweg)
    def fn():
        z, pl = k_stoss_ziel(), pawn()
        d = z.get_actor_location() - st.pop("kseite")
        weg = z.get_actor_location() - pl.get_actor_location()
        weg.z, d.z = 0.0, 0.0
        entlang = d.x * weg.normal().x + d.y * weg.normal().y
        print(f"{TAG} Treffer von {seite}: Bandit {entlang:.0f} cm vom Spieler weg (gesamt {d.length():.0f} cm)")
        if entlang < 25.0:   # Rückstoß 20 + Stolpern 10,5
            err(f"Treffer von {seite}: Bandit nur {entlang:.0f} cm weg – stolpert nicht")
    return fn


def k_standfest_soll(nr, soll_reagiert):
    # Liste A3 Nachtrag (S7even 15.10.): jeder Treffer reagiert, nach 3 Reaktionen kurz hintereinander 2 s standfest
    def fn():
        z = k_stoss_ziel()
        ab = z.get_component_by_class(unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshBandit").generated_class())
        jetzt = unreal.GameplayStatics.get_time_seconds(world())
        reagiert = jetzt - ab.get_editor_property("LastHitReact") < 0.8
        print(f"{TAG} Standfest Schlag {nr}: reagiert {reagiert}, Zahl {ab.get_editor_property('ReaktionsZahl'):.0f}, "
              f"standfest noch {ab.get_editor_property('StandfestBis') - jetzt:.2f} s")
        if reagiert != soll_reagiert:
            err(f"Standfest Schlag {nr}: reagiert {reagiert} (soll {soll_reagiert})")
    return fn


if PART == "standfest_bew":
    # Schläge 1–3 je 0,8 s: Reaktion; 4 (noch standfest): keine; 5 nach Ablauf der 2 s: wieder Reaktion
    STEPS = [(6.0, setup), (6.5, unequip)]
    for nr, (t, soll) in enumerate([(7.5, True), (8.3, True), (9.1, True), (9.9, False), (12.5, True)], 1):
        STEPS += [(t, k_seite("F")), (t + 0.6, k_standfest_soll(nr, soll))]
    STEPS += [(13.5, None)]


# ---- Blutlache (S7even 15.10.): Tropfen unter 30 % Leben, Lache nach dem Tod (3 Stücke wachsen auf)
def k_blut_wenig():
    z = k_stoss_ziel()
    h, mx = z.get_editor_property("Health"), z.get_editor_property("MaxHealth")
    z.call_method("ChangeHealth", (mx * 0.2 - h, False, None))


def k_blut_soll(was):
    def fn():
        z = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Character) if a.get_actor_label() == "Kampf_Bandit_A")
        jetzt = unreal.GameplayStatics.get_time_seconds(world())
        lachen = [d for d in z.get_editor_property("BlutLachen") if d]
        groesse = [round(d.get_world_scale().y, 2) for d in lachen]
        tropfen = jetzt - z.get_editor_property("BlutTropfenAb")
        print(f"{TAG} Blut {was}: lebt {z.get_editor_property('IsAlive')}, letzter Tropfen vor {tropfen:.1f} s, Lachen {len(lachen)} Größe {groesse}")
        if was == "verletzt" and tropfen > 1.5:
            err("kein Bluttropfen unter 30 % Leben")
        nimmt = [c.get_name() for c in z.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_editor_property("receives_decals")]
        if nimmt:
            err(f"Körper nimmt noch Decals an (Blut läge auf der Leiche): {nimmt}")
        if was == "frisch tot" and (len(lachen) != 3 or max(groesse) > 0.5):
            err(f"Lache nach dem Tod: {len(lachen)} Stücke, Größe {groesse} (soll 3, klein)")
        if was == "nach 13 s" and (len(lachen) != 3 or min(groesse[:2]) < 0.9):
            err(f"Lache wächst nicht: Größe {groesse}")
    return fn


def k_blut_tot():
    k_stoss_ziel()   # (heilt) – dann töten
    z = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Character) if a.get_actor_label() == "Kampf_Bandit_A")
    z.call_method("ChangeHealth", (-10000.0, False, None))


def k_blut_blick():
    pl, z = pawn(), next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Character) if a.get_actor_label() == "Kampf_Bandit_A")
    ziel = z.get_editor_property("mesh").get_socket_location("pelvis")
    weg = pl.get_actor_location() - ziel
    weg.z = 0.0
    pl.set_actor_location(ziel + weg.normal() * 230.0 + unreal.Vector(0.0, 0.0, 60.0), False, True)
    d = ziel - pl.get_actor_location()
    pl.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=-50.0, yaw=unreal.MathLibrary.make_rot_from_x(d).yaw))


def k_blut_bild():
    unreal.SystemLibrary.execute_console_command(world(), "HighResShot 1280x720")
    print(f"{TAG} Bild Blutlache")


if PART == "blut_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (7.5, k_seite("F")), (8.3, k_blut_wenig), (10.5, k_blut_soll("verletzt")),
             (11.0, k_blut_tot), (13.0, k_blut_soll("frisch tot")), (25.5, k_blut_soll("nach 13 s")), (26.0, k_blut_blick), (26.6, k_blut_bild),
             (27.5, None)]


# ---- Liste A4 (S7even 15.10.): Stimme des Spielers – Anstrengung beim schweren Schlag, Schmerz bei Schaden, Tod
def k_stimme_soll(was, soll_art):
    def fn():
        k = k_bt()
        alter = unreal.GameplayStatics.get_time_seconds(world()) - k.get_editor_property("StimmeZeit")
        art = k.get_editor_property("StimmeLetzte")
        print(f"{TAG} Stimme {was}: zuletzt Art {art} vor {alter:.2f} s (soll Art {soll_art})")
        if art != soll_art or alter > 0.6:
            err(f"Stimme {was}: Art {art} vor {alter:.2f} s (soll {soll_art}, gerade eben)")
    return fn


def k_stimme_schaden():
    pawn().call_method("ChangeHealth", (-10.0, False, None))


def k_stimme_tot():
    pawn().call_method("ChangeHealth", (-10000.0, False, None))


if PART == "stimme_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (7.5, k_ruf("Schwer")), (7.8, k_stimme_soll("schwerer Schlag", 1)),
             (9.0, k_stimme_schaden), (9.2, k_stimme_soll("Schaden", 2)), (10.5, k_stimme_tot), (10.7, k_stimme_soll("Tod", 3)), (11.5, None)]


# ---- Handtest 15.10. k1/k2/k5: Eingaben während einer Ausweichbewegung werden gemerkt statt verworfen
def k_dg():
    return pawn().get_component_by_class(DODGE)


def k_alt(tippen, richtung=(0.0, -1.0)):
    def fn():
        pawn().call_method("ChangeEnergy", (1000.0, False))
        st.setdefault("nh_dodge", []).append(k_dg().get_editor_property("LastDodge"))
        k_dg().call_method("AltDruck", (unreal.Vector2D(*richtung),))
        if tippen:
            k_dg().call_method("AltLos")
    return fn


def k_nh_soll(was):
    def fn():
        k, d = k_bt(), k_dg()
        jetzt = unreal.GameplayStatics.get_time_seconds(world())
        letzte = jetzt - d.get_editor_property("LastDodge")
        print(f"{TAG} Nachholen {was}: Schlag {k.get_editor_property('Schlag')} seit {k.get_editor_property('SchlagZeit'):.2f} s, "
              f"letztes Ausweichen vor {letzte:.2f} s, Puffer {k.get_editor_property('Puffer')}, Bewegung {pawn().get_editor_property('character_movement').movement_mode}, "
              f"Ausweich-Dauer {d.get_editor_property('AktDauer'):.2f}")
        if was == "k1" and not (k.get_editor_property("Schlag") == 1 and 0.1 <= k.get_editor_property("SchlagZeit") <= 0.3):
            err("k1: Klick 0,1 s nach dem Schritt bricht ihn nicht bei 0,2 s mit L1 ab (Schlag soll seit ~0,2 s laufen)")
        if was == "k1b" and not (k.get_editor_property("Schlag") > 0 and k.get_editor_property("SchlagZeit") < 0.35):
            err("k1b: Klick nach dem Schritt startet keinen Schlag")
        if was == "k5" and not letzte < 0.5:
            err(f"k5: Alt kurz vor dem Ende der Ausweichbewegung nicht nachgeholt (letztes Ausweichen vor {letzte:.2f} s)")
        if was == "k2" and not letzte < 0.9:
            err(f"k2: Rolle kam nicht, er schlägt weiter (letztes Ausweichen vor {letzte:.2f} s)")
    return fn


def k_platz_merken():
    p = pawn()
    st["nh_platz"] = (p.get_actor_location(), p.get_actor_rotation())


def k_platz_zurueck():
    p = pawn()
    ort, rot = st["nh_platz"]
    p.set_actor_location(ort, False, True)
    p.set_actor_rotation(rot, False)
    p.get_controller().set_control_rotation(rot)


if PART == "nachhol_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, k_freier_platz), (7.2, k_platz_merken), (7.5, k_haende_leer),
             # k1 (S7even: „Schlag kommt zu spät“): Schritt, 0,1 s später klicken -> Schlag bricht den Schritt bei 0,2 s ab
             (8.0, k_alt(True)), (8.1, k_ruf("Leicht")), (8.4, k_nh_soll("k1")),
             # k5: Schritt, 0,3 s danach (kurz vor seinem Ende bei 0,45 s) nochmal tippen -> zweiter Schritt direkt danach (gleicher Weg
             # wie Rolle -> Tippen; die Rolle rückwärts landete im Prüfaufbau im Wasserbecken)
             (10.0, k_platz_zurueck), (10.5, k_alt(True)), (10.82, k_alt(True, (1.0, 0.0))),
             (11.3, k_nh_soll("k5")),
             # k2: Schlag, dann Alt halten und weiter klicken -> Rolle kommt am Abbruch-Punkt, kein neuer Schlag schiebt sie weg
             (13.5, k_platz_zurueck), (14.0, k_ruf("Leicht")), (14.1, k_alt(False)), (14.35, k_ruf("Leicht")), (14.5, k_ruf("Leicht")), (14.65, k_ruf("Leicht")),
             (15.3, lambda: k_dg().call_method("AltLos")), (15.4, k_nh_soll("k2")),
             # k1b (Handtest 15.10.): Klick erst kurz NACH dem Schritt (0,5 s) -> Schlag spätestens 0,35 s danach
             (16.5, k_platz_zurueck), (17.0, k_alt(True)), (17.5, k_ruf("Leicht")), (17.8, k_nh_soll("k1b")), (18.8, None)]


# ---- Bewegungs-Runde B Punkt 8 (S7even 15.10.): Handlungen – Aufheben nur am Boden (Höhe), Ufer, Essen/Trinken-Zeilen
def k_spieler_anim():
    ai = pawn().get_editor_property("mesh").get_anim_instance()
    m = ai.get_current_active_montage() if ai else None
    if not m:
        return None
    try:
        return m.get_editor_property("slot_anim_tracks")[0].get_editor_property("anim_track").get_editor_property("anim_segments")[0].get_editor_property("anim_reference").get_name()
    except Exception:
        return m.get_name()


def k_item_hinlegen(hoehe):
    def fn():
        p = pawn()
        items = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item").generated_class())
                 if a.get_class().get_name() == "BP_Item_C"]
        if not items:
            err("kein BP_Item auf der Karte")
            return
        it = items[0]
        fuss = p.get_editor_property("mesh").get_world_location().z
        ort = p.get_actor_location() + p.get_actor_forward_vector() * 80.0
        ort.z = fuss + hoehe
        for c in it.get_components_by_class(unreal.PrimitiveComponent):
            try:
                c.set_simulate_physics(False)
            except Exception:
                pass
        it.set_actor_location(ort, False, True)
        st["hd_item"] = it
        it.call_method("TryInteract_BPI", (True, p.get_controller()))
    return fn


def k_hd_soll(was, soll):
    def fn():
        a = k_spieler_anim()
        print(f"{TAG} Handlung {was}: spielt {a}")
        if (soll is None and a is not None and "PickUp" in a) or (soll is not None and a != soll):
            err(f"Handlung {was}: spielt {a} statt {soll}")
    return fn


def k_hd_zeilen():
    import csv as _csv, io as _io
    dt = unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player")
    rows = {r[0]: r for r in _csv.reader(_io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}
    for z, anim in (("Use_Food", "AS_Eat_MH"), ("Use_Drink", "AS_Drink_MH"), ("Ash_Ufer_Fuellen", "AS_FillContainer_MH"), ("Ash_Aufheben_Boden", "AS_BH_PickUp_01_Seq_MH"),
                    ("Ash_Aufheben_Hoch", "AS_BH_PickUp_02_Seq_MH"), ("Ash_Aufheben_Duck_Boden", "AS_BH_Crouch_PickUp_02_Seq_MH"), ("Ash_Aufheben_Duck_Hoch", "AS_BH_Crouch_PickUp_01_Seq_MH")):
        if z not in rows or anim not in rows[z][2]:
            err(f"Zeile {z}: nicht auf {anim}")
    for anim in ("AS_Eat_MH", "AS_Drink_MH"):
        seq = unreal.load_asset(f"/Game/Ash/Characters/Animations/Bewegung/MH/{anim}")
        marken = [(e.get_editor_property("notify") or e.get_editor_property("notify_state_class")) for e in unreal.AnimationLibrary.get_animation_notify_events(seq)]
        namen = [m.get_class().get_name() for m in marken if m]
        print(f"{TAG} Handlung {anim}: Marken {namen}")
        if not any("ItemUsed" in x for x in namen):
            err(f"{anim}: keine ESRPG-Wirk-Marke (BP_Notify_ItemUsed)")


def k_hd_still_start():
    st["hd_ort"] = pawn().get_actor_location()
    st["hd_gier"] = pawn().get_actor_rotation().yaw
    st["hold_right"] = True


def k_hd_still_soll(gegenprobe=False):
    def fn():
        st["hold_right"] = False
        d = pawn().get_actor_location() - st.pop("hd_ort")
        d.z = 0.0
        dreh = abs((pawn().get_actor_rotation().yaw - st.pop("hd_gier") + 540.0) % 360.0 - 180.0)
        print(f"{TAG} Handlung {'Gegenprobe ohne Animation' if gegenprobe else 'Ufer'} mit gehaltener Laufrichtung: {d.length():.0f} cm bewegt, {dreh:.0f}° gedreht")
        if not gegenprobe and dreh > 5.0:
            err(f"Ufer: Figur dreht sich während des Füllens ({dreh:.0f}°)")
        if gegenprobe and d.length() < 50.0:
            err(f"Gegenprobe: gehaltene Laufrichtung bewegt die Figur nicht ({d.length():.0f} cm) – Prüfung taugt nicht")
        if not gegenprobe and d.length() > 10.0:
            err(f"Ufer: Figur läuft während des Füllens ({d.length():.0f} cm)")
    return fn


def k_hd_ufer():
    # wie E halten am Wasser: AC_AshWater.UferFuellenAnim (Animation + Drehsperre); CanUseWater braucht ein Wasser -> erstes der Karte
    wasser = unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume").generated_class())
    aw = pawn().get_component_by_class(unreal.load_asset("/Game/Ash/Systems/Water/AC_AshWater").generated_class())
    aw.call_method("UferFuellenAnim", (wasser[0],))


def k_hd_bfl(zeile):
    # Bibliotheks-Funktion (statisch) über das Standard-Objekt; der versteckte Welt-Kontext kommt zuerst
    def fn():
        cdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BFL_AshWorld").generated_class())
        cdo.call_method("AshHandlung", (pawn(), pawn(), zeile))   # (Welt-Kontext, Figur, Zeile)
    return fn


# S7even 19.10.: „wenn ich was aufhebe und mich direkt bewege, gleitet er über den Boden“ – Aufheben im Stand bricht ab, sobald die
# Figur läuft; im Laufen gibt es kein Ganzkörper-Aufheben (BFL_AshWorld.AshAufheben + BP_AshPlayerCharacter.AshAufhebenLos)
def k_lauf(an):
    def fn():
        st["hold_right"] = an
    return fn


def k_kein_aufheben_beim_laufen(was):
    def fn():
        a = k_spieler_anim()
        v = pawn().get_velocity().length()
        print(f"{TAG} Aufheben {was}: Tempo {v:.0f} cm/s, spielt {a}")
        if v < 60.0:
            err(f"Aufheben {was}: Figur läuft nicht ({v:.0f} cm/s) – Prüfung taugt nicht")
        if a is not None and "PickUp" in a:
            err(f"Aufheben {was}: {a} spielt beim Laufen weiter (Figur gleitet)")
    return fn


if PART == "aufheben_lauf_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, k_freier_platz), (7.5, k_haende_leer),
             (8.0, k_item_hinlegen(5.0)), (8.15, k_hd_soll("stehend vom Boden", "AS_BH_PickUp_01_Seq_MH")),
             (8.2, k_lauf(True)), (8.45, k_kein_aufheben_beim_laufen("im Stand begonnen, dann losgelaufen")), (9.1, k_lauf(False)),
             (10.5, k_lauf(True)), (11.0, k_item_hinlegen(5.0)), (11.3, k_kein_aufheben_beim_laufen("im Laufen begonnen")), (11.5, k_lauf(False)),
             (12.0, None)]


if PART == "handlung_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (6.6, k_hd_zeilen), (7.0, k_freier_platz), (7.5, k_haende_leer),
             # S7even 15.10.: Simple Survival Pack, stehend/geduckt je nach Höhe über den Füßen
             (8.0, k_item_hinlegen(5.0)), (8.3, k_hd_soll("stehend vom Boden", "AS_BH_PickUp_01_Seq_MH")),
             (9.8, k_item_hinlegen(100.0)), (10.1, k_hd_soll("stehend vom Tisch", "AS_BH_PickUp_02_Seq_MH")),
             (11.6, k_item_hinlegen(200.0)), (11.9, k_hd_soll("über 150 cm (keine Animation)", None)),
             (12.5, lambda: pawn().crouch()), (13.3, k_item_hinlegen(5.0)), (13.6, k_hd_soll("geduckt vom Boden", "AS_BH_Crouch_PickUp_02_Seq_MH")),
             (15.0, k_item_hinlegen(60.0)), (15.3, k_hd_soll("geduckt halbhoch", "AS_BH_Crouch_PickUp_01_Seq_MH")), (16.3, lambda: pawn().un_crouch()),
             (16.6, k_hd_still_start), (17.4, k_hd_still_soll(True)),
             (17.6, k_hd_ufer), (18.0, k_hd_soll("Ufer füllen", "AS_FillContainer_MH")),
             # S7even 15.10.: beim Füllen/Trinken am Ufer keine Bewegung – rechts halten darf die Figur nicht verschieben
             (18.1, k_hd_still_start), (19.1, k_hd_still_soll()), (19.6, None)]


if PART == "gegner_richtung_bew":
    STEPS = [(6.0, setup), (6.5, unequip)]
    for k, sd in enumerate("FBLR"):
        STEPS += [(7.5 + k * 3.0, k_seite(sd)), (8.1 + k * 3.0, k_seite_soll(sd)), (9.2 + k * 3.0, k_seite_weg(sd))]   # 3 s > Abklingzeit 2,5 s
    STEPS += [(7.5 + 4 * 3.0, None)]


if PART == "faust_kombo_bew":   # Kampf Task 2: L1-L4 mit Puffer, Einzelschlag endet, Klick in der Rolle -> Schlag danach, keiner ohne Ausdauer, Lauf-Angriff -> L2, Abbruch-Punkt, Strg duckt nicht
    STEPS = [(6.0, setup), (6.5, unequip), (6.8, k_strg), (7.0, k_ruf("Leicht")), (7.35, k_ruf("Leicht")), (7.7, k_ruf("Leicht")), (8.05, k_ruf("Leicht"))]
    STEPS += k_proben(7.0, 10.4) + [(10.5, k_soll("Kombo L1-L4", ["L1", "L2", "L3", "L4"])), (10.6, k_ruf("Leicht"))] + k_proben(10.6, 12.4)
    STEPS += [(12.5, k_soll("Einzelschlag", ["L1"])), (12.6, hold_right), (12.7, roll), (12.75, k_ruf("Leicht"))] + k_proben(12.75, 14.6)
    # S7even Handtest 15.10. (k1): ein Klick während der Rolle wird gemerkt -> L1 direkt nach der Rolle (früher: verworfen)
    STEPS += [(14.7, k_soll("Klick in der Rolle", ["L1"])), (14.75, lambda: st.update(hold_right=False)), (15.2, k_ausdauer(5)), (15.3, k_ruf("Leicht"))]
    STEPS += k_proben(15.3, 15.9) + [(16.0, k_soll("ohne Ausdauer", [])), (16.1, k_ausdauer(100)), (16.2, lambda: frei_on())]
    # Lauf-Angriff: die Figur dreht sich erst zur freien Richtung und beschleunigt -> Klick 1,7 s nach dem Sprint-Start
    STEPS += [(16.3, lambda: pawn().call_method("SetShouldSprint_BPI", (True,))), (18.0, k_ruf("Leicht tempo")), (18.4, k_ruf("Leicht"))]
    STEPS += k_proben(18.0, 20.2) + [(20.3, k_soll("Lauf-Angriff", ["Lauf", "L2"])), (20.4, lambda: pawn().call_method("SetShouldSprint_BPI", (False,))),
                                     (20.5, lambda: st.update(sprint=False))]
    # Rolle 0,1 s nach L1 -> L1 endet erst am Abbruch-Punkt
    STEPS += [(21.3, k_abbruch_start), (21.3, k_ruf("Leicht")), (21.4, hold_right), (21.4, roll)] + [(21.3 + i / 60.0, k_abbruch_probe) for i in range(1, 60)]
    STEPS += [(22.4, k_abbruch_end), (22.5, lambda: st.update(hold_right=False)), (23.3, None)]
    STEPS.sort(key=lambda x: x[0])


if PART == "gstehen_bew":
    STEPS = [(6.0, setup), (6.5, unequip), (7.5, g_start), (7.6, pose)] + [(7.7 + i * 0.25, g_sample) for i in range(84)] +             [(28.8, g_pausen_check), (29.0, g_erzwingen), (29.5, g_soll("AshGASPPause", ">0")), (29.6, walk_on), (30.0, g_soll("AshGASPPause", 0)),
             (32.6, walk_off), (33.5, fp(True)), (34.0, g_erzwingen), (34.6, g_soll("AshGASPPause", 0)), (34.8, fp(False)),
             (35.5, hold_right), (35.7, roll), (37.2, roll_end), (37.5, None)]
def cam_height(label, need=None, most=None):
    def fn():
        p = pawn()
        ground = p.get_actor_location().z - p.get_editor_property("capsule_component").get_scaled_capsule_half_height()
        z = unreal.GameplayStatics.get_player_camera_manager(world(), 0).get_camera_location().z - ground
        print(f"{TAG} Kamera {label}: {z:.0f} cm über dem Boden")
        if need and z < need:
            err(f"Kamera {label} nur {z:.0f} cm hoch (erwartet mindestens {need} cm, Schulterhöhe wie vor dem Umbau)")
        if most and z > most:
            err(f"Kamera {label} {z:.0f} cm hoch (Demo-Karte: höchstens {most} cm, Arm 8,5 cm über Kapselmitte)")
    return fn


if PART == "zielkamera_bew":   # Handtest 12.10.: Kamera wieder wie vor dem Umbau (Arm 60 + Versatz 45 -> ~156 cm), Fadenkreuz
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, cam_height("normal", 140)), (8.2, aim(True)), (9.7, cam_height("zielen", 140)), (9.8, aim(False)), (10.2, None)]
def jump_press():
    pawn().call_method("TryJump")   # ESRPG-Weg (Taste Leertaste): Sprung + Jump_Server mit Haltungs-Sprunganimation


def jump_check(label):
    def fn():
        p = pawn()
        ai = p.get_editor_property("mesh").get_anim_instance()
        slot, mont = ai.is_slot_active("StateSlot"), ai.is_any_montage_playing()
        print(f"{TAG} Sprung {label}: in der Luft {p.get_movement_component().is_falling()}, ESRPG-Ganzkörper-Kanal {slot}, Montage {mont}")
        if slot:
            err(f"Sprung {label}: ESRPG spielt eine Ganzkörper-Animation zusätzlich zum Paket-Sprung")
    return fn


if PART == "sprung_bew":   # Handtest 12.10.: doppelte Animation beim Springen und beim Leertaste-Drücken in der Luft
    STEPS = [(6.0, setup), (7.0, jump_press), (7.2, jump_check("Absprung")), (7.45, jump_press), (7.6, jump_check("zweite Leertaste")),
             (9.0, jump_check("Landung")), (9.5, None)]
def stance_log():
    st.setdefault("haltungen", [])
    def fn():
        ai = pawn().get_editor_property("mesh").get_anim_instance()   # Montagen laufen auf dem Haupt-ABP
        hl = schicht_ai(pawn().get_editor_property("mesh")).get_editor_property("AshHaltung")
        m = ai.get_current_active_montage()
        if m:
            try:
                tr = m.get_editor_property("slot_anim_tracks")[0]
                seg = tr.get_editor_property("anim_track").get_editor_property("anim_segments")[0]
                m = type("M", (), {"get_name": lambda self, n=f"{seg.get_editor_property('anim_reference').get_name()}@{tr.get_editor_property('slot_name')}": n})()
            except Exception:
                pass
        slots = [n for n in ("StateSlot", "UpperBody", "DefaultSlot", "Shooting", "Blocking", "FullBody") if ai.is_slot_active(n)]
        cmc = pawn().get_movement_component()
        st["haltungen"].append((hl, m.get_name() if m else "-", ",".join(slots), round(cmc.get_editor_property("max_walk_speed")), round(pawn().get_velocity().length())))
    return fn


def roll_go():
    st["roll0"] = pawn().get_actor_location()
    roll()


def after_roll_off():
    walk_off()
    print(f"{TAG} Haltung während der Rolle: {st.get('haltungen')}")


if PART == "rolle_bew":   # Handtest 12.10.: nach der Rolle spielt die Paket-Ausrüsten-Animation (ganzer Körper) -> Gleiten
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, walk_on), (8.5, roll_go)] +             [(8.6 + i * 0.2, stance_log()) for i in range(8)] +             [(10.3, walk_on), (10.31, lambda: st.update(walk_min=400)), (11.3, after_roll_off), (11.7, None)]   # 1 s nach der Rolle, vor der Wand
def reselect(slot_name):
    # Schnellleisten-Platz wählen, während die Figur läuft (Platz des Gegenstands oder ein leerer)
    def fn():
        pc, man = pcm()
        hr = slot_rows(man.get_editor_property("PlayerHotbar"), 12)
        i = hr.index(slot_name) if slot_name in hr else next(i for i, r in enumerate(hr) if not r or r == "None")
        man.call_method("TryToSelectHotbarSlot_Server", (i,))
    return fn


if PART == "wechsel_bew":   # Handtest 12.10. (Fackel): Haltungswechsel im Laufen -> Paket-Ausrüsten-Zustand ohne Beine -> Gleiten
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Torch")), (8.0, walk_on), (8.5, reselect("")), (8.6, lambda: st.update(walk_min=150, swing_min=20.0)),
             (8.61, walk_on), (9.6, walk_off), (9.7, lambda: print(f"{TAG} Wechsel: {st.get('haltungen')}")), (10.0, None)]
# (Wieder-Ziehen hält ESRPG die Figur ganz an -> kein Gleiten, nicht Teil der Prüfung)
def schicht_log(label):
    def fn():
        p = pawn()
        sa = schicht_ai(p.get_editor_property("mesh"))
        vals = {}
        for k in ("Stance", "AshHaltung", "AshHasItem", "ShouldBlocking", "IsAlive", "Speed"):
            try:
                vals[k] = sa.get_editor_property(k)
            except Exception as e:
                vals[k] = "?"
        ai = p.get_editor_property("mesh").get_anim_instance()
        m = ai.get_current_active_montage()
        try:
            can = p.call_method("IsCanInteract")
        except Exception as e:
            can = f"? {str(e)[:60]}"
        cmc = p.get_movement_component()
        print(f"{TAG} Schicht {label}: {vals}, Figur Stance {p.get_editor_property('Stance')}, Montage {m.get_name() if m else '-'}, kann handeln {can}, "
              f"Modus {str(cmc.get_editor_property('movement_mode')).split('.')[-1][:14]} fällt {cmc.is_falling()} schwimmt {cmc.is_swimming()} z {p.get_actor_location().z:.0f} vz {p.get_velocity().z:.0f} "
              f"Wurzelbewegung {ai.get_editor_property('root_motion_mode')}")
    return fn


if PART == "schicht_bew":
    STEPS = [(6.0, setup), (6.2, schicht_log("Start")), (6.5, equip("Weapon_Bow")), (7.5, schicht_log("Bogen")), (8.0, walk_on), (8.5, schicht_log("Bogen gehen")),
             (9.0, walk_off), (9.5, block_on), (10.5, schicht_log("Block")), (11.0, None)]
def anim_log():
    # aktive Montage -> Name der abgespielten Animation (dynamische Montagen aus der Aktions-Tabelle)
    ai = pawn().get_editor_property("mesh").get_anim_instance()
    m = ai.get_current_active_montage()
    if not m:
        return None
    try:
        tr = m.get_editor_property("slot_anim_tracks")[0]
        return tr.get_editor_property("anim_track").get_editor_property("anim_segments")[0].get_editor_property("anim_reference").get_name() + "@" + str(tr.get_editor_property("slot_name"))
    except Exception:
        return m.get_name()


def kombo_flags(label):
    def fn():
        p = pawn()
        vals = {}
        for k in ("IsAttacking", "TryContinueAttack", "IsInteracting"):
            try:
                vals[k] = p.get_editor_property(k)
            except Exception:
                vals[k] = "?"
        print(f"{TAG} Kombo {label}: {vals}, Animation {anim_log()}")
    return fn


def kombo_watch():
    p = pawn()
    st.setdefault("atk", []).append(int(bool(p.get_editor_property("IsAttacking"))))
    n = anim_log()
    if n and (not st["kombo"] or st["kombo"][-1] != n):
        st["kombo"].append(n)


def kombo_end():
    k = st.pop("kombo")
    print(f"{TAG} Kombo: {k}, IsAttacking je 0,1 s: {''.join(map(str, st.pop('atk', [])))}")
    names = [x.split("@")[0] for x in k]
    want = ["AS_1H_Attack_01_Seq_MH", "AS_1H_Attack_02_Seq_MH", "AS_1H_Attack_03_Seq_MH"]
    if [n for n in names if n in want] != want:
        err(f"Kombo nicht Paket-Angriff 1-2-3 (gesehen {names})")


if PART == "kombo_bew":   # Teilprojekt A: drei Klicks -> Paket-Angriffe 1, 2, 3 (einhändig)
    clicks = []
    for i, t in enumerate((8.0, 8.7, 9.4)):
        clicks += [(t - 0.01, kombo_flags(f"vor Klick {i + 1}")), (t, swing), (t + 0.05, kombo_flags(f"nach Klick {i + 1}")), (t + 0.12, swing_release)]
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (7.9, lambda: st.update(kombo=[]))] + clicks +             [(t / 10.0, kombo_watch) for t in range(80, 115)] + [(11.6, kombo_end), (12.0, None)]
    STEPS.sort(key=lambda x: x[0])
def kombo_frueh_end():
    # A+ „Eingabe merken“ (Fahrplan §11): Klick VOR dem Weiter-Fenster -> ESRPG merkt ihn (TryContinueAttack) und spielt Angriff 2
    k = st.pop("kombo")
    names = [x.split("@")[0] for x in k]
    print(f"{TAG} Kombo früh geklickt: {names}")
    if names[:2] != ["AS_1H_Attack_01_Seq_MH", "AS_1H_Attack_02_Seq_MH"]:
        err(f"Früher Klick wird nicht gemerkt (gesehen {names})")


if PART == "kombo_frueh_bew":   # A+: zweiter Klick 0,2 s nach dem ersten (vor dem Weiter-Fenster), keiner danach
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (7.9, lambda: st.update(kombo=[])), (8.0, swing), (8.08, swing_release), (8.2, swing), (8.28, swing_release)] + \
            [(t / 10.0, kombo_watch) for t in range(80, 105)] + [(10.6, kombo_frueh_end), (10.8, None)]
    STEPS.sort(key=lambda x: x[0])


def dodge_merk(label):
    def fn():
        st.setdefault("dg", {})[label] = pawn().get_component_by_class(DODGE).get_editor_property("LastDodge")
    return fn


def rolle_schlag_end():
    # Fahrplan §11 C/3: aus dem eigenen Paket-Schlag erst nach DodgeAttackCancel rollen (vorher gesperrt), danach erlaubt;
    # Vergleich mit dem Treffer-Moment (TraceDamage) von Paket-Angriff 1
    dg = st.pop("dg", {})
    seq = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/MH/AS_1H_Attack_01_Seq_MH")
    hits = [round(unreal.AnimationLibrary.get_anim_notify_event_trigger_time(e), 2) for e in unreal.AnimationLibrary.get_animation_notify_events(seq)
            if "TraceDamage" in str(e.get_editor_property("notify").get_class().get_name() if e.get_editor_property("notify") else "")]
    cancel = unreal.get_default_object(DODGE).get_editor_property("DodgeAttackCancel")
    print(f"{TAG} Rolle aus dem Schlag: {dg}, Treffer Angriff 1 bei {hits} s, Abbruch ab {cancel} s")
    if dg.get("frueh_nach") != dg.get("frueh_vor"):
        err("Rolle 0,2 s nach dem Schlag (vor dem Treffer) war möglich")
    if dg.get("spaet_nach") == dg.get("spaet_vor"):
        err("Rolle 0,45 s nach dem Schlag (nach dem Treffer) war nicht möglich")
    if hits and min(hits) > cancel:
        err(f"Treffer von Angriff 1 ({min(hits)} s) liegt nach dem Abbruch-Zeitpunkt ({cancel} s): Rolle bricht den Schlag vor dem Treffer ab")


if PART == "rolle_schlag_bew":
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, swing), (8.08, swing_release), (8.15, dodge_merk("frueh_vor")), (8.2, roll),
             (8.6, dodge_merk("frueh_nach")), (10.0, swing), (10.08, swing_release), (10.4, dodge_merk("spaet_vor")), (10.45, roll), (10.9, dodge_merk("spaet_nach")),
             (11.0, rolle_schlag_end), (11.2, None)]


def duck_sprint_probe(label):
    def fn():
        p = pawn()
        st.setdefault("ds", {}).setdefault(label, []).append((p.get_movement_component().is_crouching(), round(p.get_velocity().length()),
                                                             bool(p.get_editor_property("IsSprinting"))))
    return fn


def duck_sprint_end():
    # Vormerkung S7even 13.10.: Sprint-Taste im Ducken bricht das Schleichen nicht ab -> geduckt schneller (Paket-Ducken im echten Tempo 326)
    ds = st.pop("ds", {})
    print(f"{TAG} Geduckt (geduckt, Tempo, sprintet): {ds}")
    med = {k: sorted(x[1] for x in v)[len(v) // 2] for k, v in ds.items()}
    if not all(x[0] for v in ds.values() for x in v):
        err("Sprint-Taste beendet das Ducken")
    if not 120 <= med.get("schleichen", 0) <= 170:
        err(f"normales Schleichen {med.get('schleichen')} cm/s statt ~150")
    if not 280 <= med.get("schnell", 0) <= 360:
        err(f"geduckt mit Sprint-Taste {med.get('schnell')} cm/s statt ~326 (schneller schleichen)")
    if not 120 <= med.get("danach", 0) <= 170:
        err(f"nach dem Loslassen {med.get('danach')} cm/s statt ~150")


if PART == "schleich_schnell_bew":   # geduckt sprinten: Standfuß-Rutschen beim schnellen Schleichen (Paket-Ducken im echten Tempo 326)
    STEPS = [(6.0, setup), (6.5, duck), (7.0, lambda: frei_on()), (7.5, lambda: pawn().call_method("SetShouldSprint_BPI", (True,)))] + \
            [(9.0 + i / 30.0, lambda: schritt_probe()) for i in range(45)] + \
            [(10.6, lambda: pawn().call_method("SetShouldSprint_BPI", (False,))), (10.7, lambda: st.update(sprint=False)), (10.8, lambda: schritt_end("schnell", 0.45)()), (11.0, None)]
    st["walk_min"] = 50
    # 13.10.: Bei der normalen Ducken-Animation misst das „tiefster Fuß“-Verfahren bis 326 cm/s fast gleich ~130 cm/s Rutschen
    # (Untergrenze der Messung, nicht des Tempos) -> nur Rückfall-Grenze 45 % (Stand 40 %); ob es gut aussieht, zeigt der Handtest
if PART == "duck_sprint_bew":
    STEPS = [(6.0, setup), (6.5, duck), (7.0, lambda: frei_on())] + [(8.0 + i * 0.1, duck_sprint_probe("schleichen")) for i in range(9)] +             [(9.0, lambda: pawn().call_method("SetShouldSprint_BPI", (True,)))] + [(10.0 + i * 0.1, duck_sprint_probe("schnell")) for i in range(9)] +             [(11.0, lambda: pawn().call_method("SetShouldSprint_BPI", (False,)))] + [(12.0 + i * 0.1, duck_sprint_probe("danach")) for i in range(9)] +             [(13.0, lambda: st.update(sprint=False)), (13.1, duck_sprint_end), (13.3, None)]


def frei_on():
    # in die freieste Richtung laufen (Testgelände: Wände/Tische), Blick dorthin (ESRPG sprintet nur vorwärts)
    st["sprint"] = True   # ESRPG sprintet nur vorwärts -> in Blickrichtung (watch)
    p = pawn()
    free = []
    for yaw in range(0, 360, 45):
        d = unreal.MathLibrary.get_forward_vector(unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
        hit = unreal.SystemLibrary.line_trace_single(world(), p.get_actor_location(), p.get_actor_location() + d * 3000.0,
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [p], unreal.DrawDebugTrace.NONE, True)
        free.append((yaw, round((hit.to_tuple()[4] - p.get_actor_location()).length()) if hit else 3000))
    best = max(free, key=lambda x: x[1])[0]   # freieste Richtung (Testgelände: Wände/Tische)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(best)))
    print(f"{TAG} Sprint frei je Gier: {free} -> Blick {best}")


def sprint_on():
    # wie die Sprint-Taste: ESRPG ShouldSprint (Server-Aufruf, im Ein-Spieler-Play sofort)
    pawn().call_method("SetShouldSprint_BPI", (True,))
    frei_on()
    st["start"] = pawn().get_actor_location()


def sprint_klick():
    p = pawn()
    st["sprint_tempo"] = round(p.get_velocity().length())
    print(f"{TAG} Sprint vor Klick: Weg {(p.get_actor_location() - st['start']).length():.0f} cm, Höchsttempo {p.get_movement_component().get_editor_property('max_walk_speed'):.0f}, "
          f"Sprint {p.get_editor_property('IsSprinting')}/{p.get_editor_property('ShouldSprint')}, "
          f"erste Zeilen {[(str(k).split('.')[-1][:8], str(v.row_name)) for k, v in p.get_editor_property('FirstAttackAnims').items()]}")
    st["kombo"] = []
    swing()


def sprint_end():
    k = [x.split("@")[0] for x in st.pop("kombo")]
    print(f"{TAG} Sprint-Angriff: Tempo beim Klick {st['sprint_tempo']} cm/s, Animationen {k}")
    if st["sprint_tempo"] < 600:
        err(f"Sprint-Angriff: kein Sprint beim Klick ({st['sprint_tempo']} cm/s)")
    if not k or "Run-To-Attack" not in k[0]:
        err(f"Sprint-Angriff: erste Animation nicht Run-To-Attack ({k})")


if PART in ("sprint_angriff_bew", "sprint_speer_bew"):   # Handtest 12.10.: im Sprint klicken -> Paket-Angriff aus dem Lauf
    STEPS = [(6.0, setup), (6.5, equip("Weapon_WoodenSpear" if "speer" in PART else "Weapon_Sword")), (8.5, sprint_on), (9.5, sprint_klick), (9.62, swing_release)] +             [(9.5 + t / 10.0, kombo_watch) for t in range(1, 16)] + [(11.2, lambda: st.update(sprint=False)), (11.3, sprint_end), (11.6, None)]
    STEPS.sort(key=lambda x: x[0])
def ziehen_probe(phase):
    # Fuß-Schwung (Fuß zum Becken, waagrecht in Laufrichtung) und Handhöhe (Hand über Becken) je Bild-Probe
    def fn():
        p = pawn()
        body = p.get_editor_property("mesh")
        fwd = p.get_actor_forward_vector()
        f = body.get_socket_location("foot_l") - body.get_socket_location("pelvis")
        # Zieh-Animation aktiv? (Prüf-Marke AshZiehen aus bewegung_setup.py zieh_marken; Python sieht keine ABP-Zustände)
        zieh = zieh_aktiv(body.get_anim_instance())
        st.setdefault("zp", {}).setdefault(phase, []).append((f.x * fwd.x + f.y * fwd.y, int(zieh), round(p.get_velocity().length())))
    return fn


def ziehen_end():
    zp = st.pop("zp", {})
    res = {}
    for ph, v in zp.items():
        on = [x for x in v if x[1]] if ph != "laufen" else v   # Fußschwung nur während der Zieh-Animation (Laufen: gleich lange Strecke)
        res[ph] = (round(max(x[0] for x in on) - min(x[0] for x in on)) if on else 0, len([x for x in v if x[1]]), min(x[2] for x in v))
    print(f"{TAG} Ziehen/Wegstecken im Laufen (Fußschwung cm, Proben mit Zieh-Animation, Tempo min): {res}")
    print(f"{TAG} Zieh-Marke je Probe: " + " | ".join(f"{ph} " + "".join(str(x[1]) for x in v) for ph, v in zp.items()))
    if res["laufen"][1]:
        err("Zieh-Marke schon beim normalen Laufen aktiv (Prüfung kaputt)")
    for ph in [x for x in ("ziehen", "wegstecken") if x in res]:
        schwung, hand, tempo = res[ph]
        if schwung < res["laufen"][0] * 0.7:
            err(f"{ph}: Beine laufen nicht (Fußschwung {schwung} cm) -> Gleiten")
        if tempo < (600 if "sprint" in PART else 300):   # Sprint: Figur läuft noch an; ESRPG-Halt ginge gegen 0
            err(f"{ph}: Figur bremst auf {tempo} cm/s")
        if hand < 32:   # 40 Proben/s: Zieh-Animation (1,25–1,43 s) mindestens 0,8 s sichtbar (vorher Rate 50 = übersprungen)
            err(f"{ph}: Zieh-Animation nur {hand / 40:.2f} s sichtbar")


if PART == "ziehen_stand_bew":   # Vergleich: Ziehen im Stand (Paket-Zustand BH-To-1H, ganzer Körper)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (7.5, reselect(""))] + [(8.6 + i / 20.0, ziehen_probe("laufen")) for i in range(14)] +             [(9.3, reselect("Weapon_Sword"))] + [(9.3 + i / 20.0, ziehen_probe("ziehen")) for i in range(1, 20)] + [(10.4, reselect(""))] +             [(10.4 + i / 20.0, ziehen_probe("wegstecken")) for i in range(1, 20)] + [(11.6, lambda: print(TAG, "Stand (Proben mit Zieh-Animation)", {k: sum(x[1] for x in v) for k, v in st.pop("zp").items()})), (11.9, None)]
    STEPS.sort(key=lambda x: x[0])
if PART in ("ziehen_sprint_bew", "ziehen_sprintweg_bew"):   # dasselbe im Sprint, je nur ein Wechsel (nach ~23 m Sprint fällt die Figur im Testgelände über eine Kante)
    weg = "weg" in PART
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword"))] + ([] if weg else [(7.0, reselect(""))]) + [(9.0, sprint_on)] + [(9.4 + i / 40.0, ziehen_probe("laufen")) for i in range(16)] + [(9.8, reselect("" if weg else "Weapon_Sword"))] + [(9.8 + i / 40.0, ziehen_probe("wegstecken" if weg else "ziehen")) for i in range(1, 68)] + [(11.5, lambda: st.update(sprint=False)), (11.6, ziehen_end), (11.9, None)]
    STEPS.sort(key=lambda x: x[0])
def haltung_merken(label):
    def fn():
        p = pawn()
        _, man = pcm()
        st.setdefault("hl", []).append((label, schicht_ai(p.get_editor_property("mesh")).get_editor_property("AshHaltung"),
                                        man.get_editor_property("SelectedHotbarSlot") if hasattr(man, "get_editor_property") else "?"))
    return fn


def wegstecken_end():
    h = st.pop("hl", [])
    print(f"{TAG} Wegstecken (Schritt, Haltung, gewählter Platz): {h}")
    d = dict((x[0], x[1]) for x in h)
    if d.get("gezogen") != 1:
        err(f"Schwert nicht gezogen ({h})")
    if d.get("nochmal") != 0:
        err(f"gleiche Taste nochmal steckt nicht weg ({h})")
    if d.get("wieder") != 1:
        err(f"danach gleiche Taste zieht nicht wieder ({h})")


def platz(i):
    def fn():
        pcm()[1].call_method("TryToSelectHotbarSlot_Server", (i,))
    return fn


if PART == "platz_probe_bew":   # Probe: versteht ESRPG Platz -1 als "nichts in der Hand"?
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, haltung_merken("gezogen")), (8.1, platz(-1)), (9.6, haltung_merken("minus1")),
             (9.7, reselect("Weapon_Sword")), (11.2, haltung_merken("wieder")), (11.3, lambda: print(TAG, "Probe", st.pop("hl"))), (11.6, None)]
if PART == "r_halten_bew":   # Punkt 10: R halten -> AshRHalten steckt weg (der Zeitgeber an der Taste ist Handtest)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, haltung_merken("gezogen")), (8.1, lambda: pawn().call_method("AshRHalten")), (9.6, haltung_merken("nochmal")),
             (9.7, reselect("Weapon_Sword")), (11.2, haltung_merken("wieder")), (11.3, wegstecken_end), (11.6, None)]
def licht_check():
    # Fackel gegeben (equip legt sie in die Schnellleiste): sie muss im Lichtplatz (Index 9) liegen, nicht in 1–9;
    # danach Verschieben in Platz 1 versuchen -> muss abgelehnt werden
    pc, man = pcm()
    hb = man.get_editor_property("PlayerHotbar")
    hr = slot_rows(hb, 10)
    print(f"{TAG} Lichtplatz: Schnellleiste {hr}")
    if "Weapon_Torch" not in hr or hr.index("Weapon_Torch") != 9:
        err(f"Fackel nicht im Lichtplatz ({hr})")
        return
    try:
        r = hb.call_method("TryMoveItemToContainerSlot", (9, hb, 0, 1))
        print(f"{TAG} Lichtplatz: Verschieben in Platz 1 -> {r}")
    except Exception as e:
        err(f"Lichtplatz: Verschieben-Aufruf {e}")
    hr2 = slot_rows(hb, 10)
    print(f"{TAG} Lichtplatz: nach Verschieben in Platz 1 {hr2}")
    if hr2[0] == "Weapon_Torch":
        err("Fackel ließ sich in Platz 1 legen")
    # Gegenprobe: Schwert (liegt in Platz 1) lässt sich nach Platz 2 schieben -> der Aufruf wirkt wirklich
    hr3 = slot_rows(hb, 10)
    if hr3[0] == "Weapon_Sword":
        hb.call_method("TryMoveItemToContainerSlot", (0, hb, 1, 1))
        hr4 = slot_rows(hb, 10)
        print(f"{TAG} Lichtplatz: Gegenprobe Schwert Platz 1 -> 2: {hr4}")
        if hr4[1] != "Weapon_Sword":
            err("Gegenprobe: Schwert ließ sich nicht verschieben (Prüfung wirkungslos)")
    else:
        err(f"Gegenprobe: Schwert nicht in Platz 1 ({hr3})")


if PART == "lichtplatz_bew":   # Handtest 12.10. Punkt 7: Fackel nur in den Lichtplatz (10. Feld), nicht in 1–9
    STEPS = [(6.0, setup), (6.5, lambda: equip("Weapon_Torch")()), (7.0, lambda: equip("Weapon_Sword")()), (7.5, licht_check), (8.0, None)]
def sitz_log(label):
    # Sitz-Phase im Paket-ABP (0 nichts, 1 Hinsetzen, 2 Hinsetzen aus der Hocke, 3 Sitzen, 4 Aufstehen), Tempo, Ort
    def fn():
        p = pawn()
        body = p.get_editor_property("mesh")
        ph = body.get_anim_instance().get_editor_property("AshSitzPhase")
        boden = p.get_actor_location().z - p.get_editor_property("capsule_component").get_scaled_capsule_half_height()
        st.setdefault("sitz", []).append((label, ph, round(p.get_velocity().length()), round(p.get_actor_location().x), round(p.get_actor_location().y),
                                          round(body.get_socket_location("pelvis").z - boden)))
    return fn


def sitz_x():
    pawn().call_method("AshSitzenTaste")


def sitz_end():
    log = st.pop("sitz", [])
    print(f"{TAG} Sitzen (Schritt, Phase, Tempo, x, y, Becken cm): {log}")
    d = {x[0]: x for x in log}
    want = {"setzen": 1, "sitzt": 3, "aufstehen": 4, "geht": 0, "x_auf": 4, "geduckt": 2, "geduckt_sitzt": 3}
    for k, v in want.items():
        if k in d and d[k][1] != v:
            err(f"Sitzen {k}: Phase {d[k][1]} statt {v}")
    weg = abs(d["aufstehen"][3] - d["setzen"][3]) + abs(d["aufstehen"][4] - d["setzen"][4])
    if weg > 30:
        err(f"Figur rutscht beim Sitzen/Aufstehen ({weg} cm)")
    if d["sitzt"][5] > 60 or d["sitzt"][5] > d["geht"][5] - 30:   # sichtbar sitzen: Becken tief (Stand ~95 cm)
        err(f"Sitzen nicht sichtbar: Becken {d['sitzt'][5]} cm über dem Boden (Stand {d['geht'][5]} cm)")
    if d["geht"][2] < 300:
        err(f"nach dem Aufstehen läuft die Figur nicht ({d['geht'][2]} cm/s)")


if PART == "sitzen_bew":   # Handtest 12.10. Punkt 8: X setzt hin (Sitz-Schleife), Bewegen bzw. X steht auf; geduckt: Hinsetzen aus der Hocke
    # Laufbefehle im Sitzen bewegen nichts (Eingabe gesperrt); „Bewegen steht auf“ hängt an der Laufachse (W/A/S/D), die Python nicht drücken
    # kann -> hier AshAufstehen direkt (wie AshSitzBewegt), danach läuft die Figur wieder (Sperre nach 1,6 s frei)
    STEPS = [(6.0, setup), (7.0, sitz_x), (7.4, sitz_log("setzen")), (9.3, frei_on), (9.5, sitz_log("sitzt")),
             (9.6, lambda: pawn().call_method("AshAufstehen")), (10.0, sitz_log("aufstehen")),
             (12.4, sitz_log("geht")), (12.5, lambda: st.update(sprint=False)), (13.5, sitz_x), (16.0, sitz_x), (16.4, sitz_log("x_auf")),
             (18.5, duck), (19.0, sitz_x), (19.4, sitz_log("geduckt")), (21.5, sitz_log("geduckt_sitzt")), (21.6, sitz_x),
             (23.6, sitz_end), (24.0, None)]


# S7even 15.10.: „beim Hinsetzen und Aufstehen steht er ganz kurz wieder“ – Beckenhöhe + Phase 30× je s; ein Sprung nach oben mitten im
# Ablauf (Becken über 70 cm zwischen zwei tiefen Werten) = Stand-Blitz
def sitz_probe(teil):
    def fn():
        p = pawn()
        body = p.get_editor_property("mesh")
        ai = body.get_anim_instance()
        boden = p.get_actor_location().z - p.get_editor_property("capsule_component").get_scaled_capsule_half_height()
        st.setdefault("sv_" + teil, []).append((round(st["t"], 3), ai.get_editor_property("AshSitzPhase"), round(body.get_socket_location("pelvis").z - boden)))
    return fn


def sitz_verlauf_soll(teil):
    def fn():
        v = st.pop("sv_" + teil, [])
        print(f"{TAG} Sitz-Verlauf {teil} ab {v[0][0] if v else 0:.2f} s, je 1/30 s – Phase: {''.join(str(x[1]) for x in v)}")
        print(f"{TAG} Sitz-Verlauf {teil} Becken: {' '.join(str(x[2]) for x in v)}")
        h = [x[2] for x in v]
        tief = [i for i, x in enumerate(h) if x < 60]
        if tief:
            for i in range(tief[0], tief[-1]):
                if h[i] > 70:
                    err(f"Sitz-Verlauf {teil}: Stand-Blitz bei t={v[i][0]} (Phase {v[i][1]}, Becken {h[i]} cm)")
                    break
    return fn


def sitz_nicht_soll():
    p = pawn()
    ph = p.get_editor_property("mesh").get_anim_instance().get_editor_property("AshSitzPhase")
    print(f"{TAG} X im Sprint ({p.get_velocity().length():.0f} cm/s): sitzt {p.get_editor_property('AshSitzt')}, Phase {ph}")
    if p.get_editor_property("AshSitzt") or ph != 0:
        err("X im Sprint setzt die Figur hin (soll nur im Stehen)")


def kopf_achse():
    # welche lokale Achse des Kopfknochens zeigt nach vorn (Figur-Blickrichtung)? -> LookAt_Axis im Look-At-Knoten (B5)
    p = pawn()
    body = p.get_editor_property("mesh")
    xf = body.get_socket_transform("head", unreal.RelativeTransformSpace.RTS_WORLD)
    r = xf.rotation.rotator()
    achsen = {"X": unreal.MathLibrary.get_forward_vector(r), "Y": unreal.MathLibrary.get_right_vector(r), "Z": unreal.MathLibrary.get_up_vector(r)}
    vor = p.get_actor_forward_vector()
    werte = {k: round(v.x * vor.x + v.y * vor.y + v.z * vor.z, 2) for k, v in achsen.items()}
    print(f"{TAG} Kopf-Achsen gegen Blickrichtung: {werte} (Hoch: {[round(v.z, 2) for v in achsen.values()]})")


def kopf_winkel():
    # Kopf-Blickrichtung (+Y des Kopfknochens) gegen die Figur-Blickrichtung, waagrecht, Grad (Unreal-Gier: − = nach links)
    import math
    p = pawn()
    r = p.get_editor_property("mesh").get_socket_transform("head", unreal.RelativeTransformSpace.RTS_WORLD).rotation.rotator()
    k, v = unreal.MathLibrary.get_right_vector(r), p.get_actor_forward_vector()
    a = math.degrees(math.atan2(k.y, k.x) - math.atan2(v.y, v.x))
    return (a + 540.0) % 360.0 - 180.0


def kopf_platz(seite, abstand=200.0):
    # Spieler so hinstellen, dass Kampf_Bandit_A abstand cm links vorn (45°) steht – oder weit weg (seite None)
    def fn():
        import math
        p, z = pawn(), k_stoss_ziel()
        if seite is None:
            p.set_actor_location(z.get_actor_location() + unreal.Vector(0.0, -2500.0, 50.0), False, True)
            return
        gier = 0.0
        rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=gier)
        vor = unreal.MathLibrary.get_forward_vector(rot)
        links = unreal.MathLibrary.get_right_vector(rot) * -1.0
        ort = z.get_actor_location() - (vor + links) * (abstand * 0.7071)
        p.set_actor_location(unreal.Vector(ort.x, ort.y, z.get_actor_location().z + 5.0), False, True)
        p.get_controller().set_control_rotation(rot)
        p.set_actor_rotation(rot, False)
    return fn


def kopf_soll(was, min_grad, max_grad):
    def fn():
        a = kopf_winkel()
        ai = pawn().get_editor_property("mesh").get_anim_instance()
        print(f"{TAG} Kopf {was}: {a:.0f}° (soll {min_grad}..{max_grad}), Blick-Stärke {ai.get_editor_property('AshBlickAlpha'):.2f}, "
              f"Ziel gefunden {ai.get_editor_property('AshBlickHat')}, Soll {ai.get_editor_property('AshBlickSoll'):.2f}, Kampfhaltung {ai.get_editor_property('AshFaustHaltung')}, "
              f"Akteur {(lambda a: a.get_actor_label() + f' {(a.get_actor_location() - pawn().get_actor_location()).length():.0f} cm' if a else None)(ai.get_editor_property('AshBlickAkteur'))}")
        if not min_grad <= a <= max_grad:
            err(f"Kopf {was}: {a:.0f}° statt {min_grad}..{max_grad}°")
    return fn


if PART == "kopf_bew":   # B5 (S7even 15.10.): Kopf dreht zum Lebewesen links vorn, ohne Ziel geradeaus
    # Schulter-Sicht erzwingen (in der Ich-Sicht ist der Kopf-Blick aus; gespeicherte Wahl kann Ich-Sicht sein), Kampfhaltung aus
    STEPS = [(6.0, setup), (6.5, unequip), (6.6, lambda: pawn().get_editor_property("AshCameraMode").call_method("SetFirstPerson", (False, False))), (7.0, kopf_platz("links")), (7.1, lambda: pawn().get_controller().set_control_rotation(unreal.Rotator(0.0, 0.0, 0.0))),
             (8.5, kopf_soll("Bandit 2 m links vorn", -35.0, -8.0)), (9.0, kopf_platz(None)), (10.5, kopf_soll("ohne Ziel", -5.0, 5.0)),
             # Reichweite 3 m (S7even 15.10.): Bandit 4 m entfernt -> kein Blick
             (11.0, kopf_platz("links", 500.0)), (12.5, kopf_soll("Bandit 5 m (zu weit)", -5.0, 5.0)), (13.0, None)]


def cam_probe():
    p = pawn()
    cls = unreal.load_asset("/Game/Ash/Systems/Camera/AC_AshCameraMode").generated_class() if unreal.EditorAssetLibrary.does_asset_exist("/Game/Ash/Systems/Camera/AC_AshCameraMode") else None
    comps = [c.get_name() for c in p.get_components_by_class(unreal.ActorComponent) if "Camera" in c.get_class().get_name()]
    try:
        v = p.get_editor_property("AshCameraMode")
    except Exception as e:
        v = f"x {e}"
    print(f"{TAG} CAM Figur {p.get_class().get_name()}: Variable AshCameraMode={v}, Bauteile mit Camera: {comps}")


def cam_fp(an):
    def fn():
        p = pawn()
        p.get_editor_property("AshCameraMode").call_method("SetFirstPerson", (an, False))
    return fn


def cam_log(label):
    def fn():
        p = pawn()
        c = p.get_editor_property("AshCameraMode")
        ts = p.get_editor_property("TargetCameraSettings")
        boom = p.get_editor_property("CameraBoom")
        werte = {}
        for k in ("bFirstPerson", "CombatAuto", "CombatLocked", "CombatUserChose", "bSwitching"):
            try:
                werte[k] = c.get_editor_property(k)
            except Exception:
                pass
        for k in ("InCombatStance", "ShouldBlocking", "IsAimingCamera"):
            try:
                werte[k] = p.get_editor_property(k)
            except Exception:
                pass
        print(f"{TAG} CAMLOG {label}: Ziel-Länge {ts.get_editor_property('CameraLength') if ts else None}, Federarm {boom.get_editor_property('target_arm_length'):.0f}, {werte}")
    return fn


if PART == "cam_bew":
    STEPS = [(6.0, setup), (6.5, cam_probe), (6.6, cam_fp(False)), (7.5, cam_log("Schulter")), (7.6, cam_fp(True))] +             [(7.6 + i * 0.1, cam_log(f"+{i * 0.1:.1f}")) for i in range(1, 8)] + [(8.6, cam_fp(False)), (9.0, None)]


if PART == "kopf_achse_bew":
    STEPS = [(6.0, setup), (6.5, kopf_achse), (7.0, None)]


if PART == "sitzen_lauf_bew":   # S7even 15.10.: X im Sprint -> kein Hinsetzen
    STEPS = [(6.0, setup), (6.5, frei_on), (8.5, sitz_x), (8.8, sitz_nicht_soll), (9.0, lambda: st.update(sprint=False)), (9.5, None)]


if PART == "sitzen_verlauf_bew":
    STEPS = [(6.0, setup), (7.0, sitz_x)] + [(7.0 + i / 30.0, sitz_probe("hinsetzen")) for i in range(1, 75)] + [(9.6, sitz_verlauf_soll("hinsetzen")),
             (10.0, lambda: pawn().call_method("AshAufstehen"))] + [(10.0 + i / 30.0, sitz_probe("aufstehen")) for i in range(1, 60)] +             [(12.1, sitz_verlauf_soll("aufstehen")), (12.5, None)]


def bandit(label="Kampf_Bandit_A"):
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor) if a.get_actor_label() == label), None)


def bandit_comp(b):
    return next(c for c in b.get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshBandit")


def bandit_anim(b):
    m = b.get_editor_property("mesh").get_anim_instance().get_current_active_montage()
    if not m:
        return "-"
    try:
        return m.get_editor_property("slot_anim_tracks")[0].get_editor_property("anim_track").get_editor_property("anim_segments")[0].get_editor_property("anim_reference").get_name()
    except Exception:
        return m.get_name()


def wehrlos_log(label):
    def fn():
        b = bandit()
        c = bandit_comp(b)
        st.setdefault("wl", []).append((label, c.get_editor_property("Wehrlos"), b.get_editor_property("IsEnabledAI"), bandit_anim(b),
                                        round(b.get_editor_property("Health") / max(b.get_editor_property("MaxHealth"), 1) * 100)))
    return fn


def wehrlos_treffer():
    # Bandit auf 20 % (ESRPG-Lebensweg, Server = Ein-Spieler-Play)
    b = bandit()
    st["wl_b"] = b
    h, mx = b.get_editor_property("Health"), b.get_editor_property("MaxHealth")
    b.call_method("ChangeHealth", (mx * 0.20 - h, False, None))
    ctrl = b.get_controller()
    st["wl_ki"] = bool(ctrl and unreal.AIBlueprintHelperLibrary.get_blackboard(b))


def wehrlos_end():
    log = st.pop("wl", [])
    print(f"{TAG} Wehrlos (Schritt, wehrlos, KI an, Animation, Leben %): {log}, KI-Gedächtnis {st.get('wl_ki')}")
    d = {x[0]: x for x in log}
    if d["vorher"][1] or not d["vorher"][2]:
        err(f"Bandit vorher schon wehrlos/ohne KI ({d['vorher']})")
    # KI-Schalter nur bei Banditen mit KI-Gedächtnis (ESRPG DisableAI wirkt sonst nicht; Kampf_Bandit_A ruht ohne KI-Steuerung)
    if not d["betaeubt"][1] or (d["betaeubt"][2] and st.get("wl_ki")) or "Stun" not in d["betaeubt"][3]:
        err(f"unter 25 %: nicht betäubt ({d['betaeubt']})")
    if "Stun_Loop" not in d["schleife"][3]:
        err(f"keine Betäubungs-Schleife ({d['schleife']})")
    if d["danach"][1] or not d["danach"][2]:
        err(f"nach 4 s nicht wieder bei sich ({d['danach']})")


def vor_bandit(abstand, hinten=False, seitlich=0.0):
    # Figur vor/hinter/neben Kampf_Bandit_A stellen und zu ihm drehen (hinten: gleiche Blickrichtung wie er)
    def fn():
        b, p = bandit(), pawn()
        bf = b.get_actor_forward_vector()
        right = unreal.Vector(-bf.y, bf.x, 0.0)
        loc = b.get_actor_location() + (bf * (-abstand if hinten else abstand)) + right * seitlich
        loc.z = p.get_actor_location().z
        to = b.get_actor_location() - loc
        yaw = unreal.MathLibrary.make_rot_from_x(unreal.Vector(to.x, to.y, 0.0)).yaw
        p.set_actor_location_and_rotation(loc, unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False, True)
        p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        st["hr_h0"] = b.get_editor_property("Health")
    return fn


def hr_log(label):
    def fn():
        b = bandit()
        st.setdefault("hr", []).append((label, (anim_log() or "-").split("@")[0], bandit_anim(b), b.get_editor_property("IsAlive"),
                                        round(b.get_editor_property("Health")), pawn().get_editor_property("AshHinrichtungArt")))
        if label == "bereit":
            p = pawn()
            d = b.get_actor_location() - p.get_actor_location()
            print(f"{TAG} Hinrichtung bereit: Ziel {b.get_editor_property('TargetActor')}, geduckt {p.get_movement_component().is_crouching()}, "
                  f"Abstand {d.length():.0f}, vor ihr {p.get_actor_forward_vector().dot(d.normal()):.2f}, gleiche Richtung {p.get_actor_forward_vector().dot(b.get_actor_forward_vector()):.2f}, "
                  f"Modus {p.get_movement_component().get_editor_property('movement_mode')}, will ducken {p.get_movement_component().get_editor_property('wants_to_crouch') if 0 else '?'}, z Figur {p.get_actor_location().z:.0f} Bandit {b.get_actor_location().z:.0f}")
    return fn


def hr_end(art, spieler, gegner):
    def fn():
        log = st.pop("hr", [])
        print(f"{TAG} Hinrichtung {art} (Schritt, Spieler-Animation, Bandit-Animation, lebt, Leben, Art): {log}")
        d = {x[0]: x for x in log}
        if d["bereit"][5] != {"vorn": 1, "hinten": 2}[art]:
            err(f"Hinrichtung {art}: Ziel nicht erkannt (Art {d['bereit'][5]})")
        if spieler not in d["spielt"][1]:
            err(f"Hinrichtung {art}: Spieler spielt {d['spielt'][1]} statt {spieler}")
        if gegner not in d["spielt"][2]:
            err(f"Hinrichtung {art}: Bandit spielt {d['spielt'][2]} statt {gegner}")
        if d["ende"][3]:
            err(f"Hinrichtung {art}: Bandit lebt noch ({d['ende']})")
    return fn


def schleich_end():
    log = st.pop("hr", [])
    print(f"{TAG} Schleichangriff (Schritt, Spieler-Animation, Bandit-Animation, lebt, Leben, Art): {log}")
    d = {x[0]: x for x in log}
    schleich = st["hr_h0"] - d["nach_schleich"][4]
    normal = d["nach_schleich"][4] - d["nach_normal"][4]
    print(f"{TAG} Schleichangriff: Schaden {schleich}, danach normal {normal}")
    if d["bereit"][5] != 3 or "Crouch_Attack" not in d["schleicht"][1]:
        err(f"Schleichangriff nicht gewählt (Art {d['bereit'][5]}, Animation {d['schleicht'][1]})")
    if normal <= 0 or schleich < normal * 1.6:
        err(f"Schleichangriff nicht doppelt ({schleich} gegen {normal})")
    if d["normal_bereit"][5] == 3:
        err("bemerkter Bandit: trotzdem Schleichangriff")


def bandit_bemerkt():
    # leichter Treffer (1 Schaden) von der Figur: der Bandit bemerkt sie (TargetActor), bleibt aber wach (nicht wehrlos)
    pl, b = pawn(), bandit()
    lib = unreal.get_default_object(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_DamageSystemLibrary").generated_class())
    mt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee").generated_class()
    def bpl(name, *args):
        try:
            return lib.call_method(name, args + (world(),))
        except TypeError:
            return lib.call_method(name, (world(),) + args)
    d = bpl("MakeCommonDamageData", 1.0, mt, False)
    d = d[-1] if isinstance(d, tuple) else d
    bpl("ApplyAdvancedPointDamage", b, d, pl.get_actor_location(), unreal.HitResult(), pl.get_controller(), pl)


def schleich_bemerkt_end():
    log = st.pop("hr", [])
    ziel = bandit().get_editor_property("TargetActor")
    print(f"{TAG} Schleichangriff bemerkt (Schritt, Spieler-Animation, Bandit-Animation, lebt, Leben, Art): {log}, Bandit-Ziel {ziel}")
    d = {x[0]: x for x in log}
    if d["vorher"][5] != 3:
        err(f"Schleichangriff (Vorbereitung, Bandit ahnungslos): nicht angeboten (Art {d['vorher'][5]})")
    if not ziel:
        err("Prüfweg: Bandit hat die Figur nach dem Treffer nicht bemerkt (kein TargetActor)")
    elif d["bemerkt_geduckt"][5] in (2, 3):
        err(f"bemerkter, wacher Bandit, Figur geduckt: trotzdem Schleichangriff angeboten (Art {d['bemerkt_geduckt'][5]})")


if PART == "hinrichtung_vorn_bew":   # Handtest 2 Task 9: wehrlosen Banditen von vorn hinrichten (Schwert)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, vor_bandit(110)), (8.1, wehrlos_treffer), (8.9, hr_log("bereit")),
             (9.0, swing), (9.12, swing_release), (9.6, hr_log("spielt")), (12.0, hr_log("ende")),
             (12.1, hr_end("vorn", "AS_1H_Execution_02", "AS_1H_Enemy_Execution_02")), (12.4, None)]
def hr_keine(label):
    # Review 13.10.: Waffe ohne Hinrichtungs-Zeile (Werkzeug) -> normaler Schlag, kein Hinrichtungs-Ablauf beim Gegner
    def fn():
        log = st.pop("hr", [])
        print(f"{TAG} {label}: {log}")
        d = {x[0]: x for x in log}
        if "Execution" in d["spielt"][1] or "Execution" in d["spielt"][2]:
            err(f"{label}: Hinrichtung lief ohne passende Zeile ({d['spielt'][1]} / {d['spielt'][2]})")
    return fn


if PART == "hinrichtung_werkzeug_bew":   # Review 13.10.: Steinbeil am wehrlosen Banditen -> normaler Schlag
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, vor_bandit(110)), (8.1, wehrlos_treffer), (8.9, hr_log("bereit")),
             (9.0, swing), (9.12, swing_release), (9.6, hr_log("spielt")), (10.0, hr_keine("Werkzeug am wehrlosen Banditen")), (10.2, None)]
# ---- Werkzeuge Task 0 (Plan 2026-10-15-werkzeuge): rechnet ESRPG Holz-/Erzschaden auch über eine Treffer-Marke ab (wie die Kampfaxt)?
def wz_ziel(label):
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        if a.get_actor_label() == label:
            return a


def wz_vor(label, abstand=120.0):
    def fn():
        p, tl = pawn(), wz_ziel(label).get_actor_location()
        p.set_actor_location(unreal.Vector(tl.x - abstand, tl.y, p.get_actor_location().z), False, True)
        p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        p.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), False)
        p.call_method("ChangeEnergy", (1000.0, False))
    return fn


def wz_haltbar(label):
    return float(wz_ziel(label).get_editor_property("Durability"))


def wz_mess(key, label):
    def fn():
        st.setdefault("wz", {})[key] = wz_haltbar(label)
    return fn


def wz_zeile(zeile):
    def fn():
        import re
        pl = pawn()
        h = unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player"), row_name=zeile)
        res = pl.call_method("FindInteractionPlayData", (h,))
        data = res[-1] if isinstance(res, tuple) else res
        names = re.findall(r"(?:^\(|,)((?:MontageToPlay|AnimationToPlay)_[0-9A-Za-z_]+)=", data.export_text())
        pl.call_method("TryPlayMontageOrAnimation", tuple(data.get_editor_property(n) for n in names[:2]))
    return fn


def wz_montage(label):
    def fn():
        ai = pawn().get_editor_property("mesh").get_anim_instance()
        m = ai.get_current_active_montage() if ai else None
        print(f"{TAG} Montage {label}: {m.get_name() if m else None}")
    return fn


def wz_mess_end(label):
    def fn():
        w = st["wz"]
        heute, marke, direkt = w["a0"] - w["a1"], w["b0"] - w["b1"], w["c0"] - w["c1"]
        print(f"{TAG} Steinbeil an {label}: heutiger Werkzeug-Hieb −{heute:.1f}, Schwert-Zeile −{marke:.1f}, Werkzeug-Zeile direkt −{direkt:.1f} Haltbarkeit")
        if heute <= 0:
            err("heutiger Werkzeug-Hieb hat den Baum nicht getroffen (Prüfstelle falsch)")
        if direkt <= 0:
            err("direkt gespielte Werkzeug-Zeile rechnet am Baum nichts ab – eigener Abspielweg trägt nicht")
    return fn


if PART == "werkzeug_mess_bew":
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, wz_vor("Ash_Test_Eiche")), (8.2, wz_mess("a0", "Ash_Test_Eiche")),
             (8.3, swing), (8.45, swing_release), (11.0, wz_mess("a1", "Ash_Test_Eiche")),
             (11.2, wz_vor("Ash_Test_Eiche")), (11.4, wz_mess("b0", "Ash_Test_Eiche")), (11.5, wz_zeile("Attack_Sword_A1")),
             (11.7, wz_montage("schwert")), (14.0, wz_mess("b1", "Ash_Test_Eiche")),
             (14.2, wz_vor("Ash_Test_Eiche")), (14.4, wz_mess("c0", "Ash_Test_Eiche")), (14.5, wz_zeile("Tool_Hatchet")),
             (14.7, wz_montage("werkzeug_direkt")), (17.0, wz_mess("c1", "Ash_Test_Eiche")), (17.1, wz_mess_end("Ash_Test_Eiche")), (17.3, None)]
# ---- Werkzeuge Task 3: AC_AshWerkzeug – Klick-Hieb, Kombo, Hieb ins Leere, Rolle, Höhe, geduckt, fremder Rohstoff, Gegner
def wz_anim(key):
    def fn():
        st.setdefault("wza", {})[key] = (anim_log() or "-").split("@")[0]
    return fn


def wz_energie(key):
    def fn():
        st.setdefault("wze", {})[key] = float(pawn().get_editor_property("Energy"))
    return fn


def wz_halt(key, ziel):
    def fn():
        a = wz_ziel(ziel)
        st.setdefault("wzh", {})[key] = float(a.get_editor_property("Durability" if "Bandit" not in ziel else "Health"))
    return fn


def wz_werkzeug_haltbar(key):
    def fn():
        import re
        _, man = pcm()
        hb = man.get_editor_property("PlayerHotbar")
        m = re.search(r'Durability[^=,]*=([-\d.]+)', hb.call_method("GetItem", (st["slot"],)).export_text())
        st.setdefault("wzd", {})[key] = float(m.group(1)) if m else None
    return fn


def wz_erwarte(key, teil):
    def fn():
        a = st.get("wza", {}).get(key, "-")
        print(f"{TAG} Werkzeug {key}: {a}")
        wz = any(f"_{w}_MH" in a for w in ("Beil", "Hacke", "Messer", "Haeuten"))
        if (teil is None and wz) or (teil is not None and teil not in a):
            err(f"{key}: Animation {a}, erwartet {teil or 'keine Werkzeug-Animation'}")
    return fn


def wz_hieb_end():
    h, e = st["wzh"], st["wze"]
    print(f"{TAG} Werkzeug Eiche {h['e0']:.1f} -> {h['e1']:.1f} -> {h['e2']:.1f}; leer Ausdauer {e['l0']:.1f} -> {e['l1']:.1f}, Eiche {h['e2']:.1f} -> {h['e3']:.1f}")
    if not (h["e0"] > h["e1"] > h["e2"]):
        err("zwei Beil-Hiebe haben die Eiche nicht zweimal getroffen")
    if e["l1"] >= e["l0"]:
        err("Hieb ins Leere kostet keine Ausdauer")
    if h["e3"] != h["e2"]:
        err("Hieb ins Leere hat die Eiche getroffen")


def wz_fremd_end():
    h, d = st["wzh"], st["wzd"]
    mine, baum = h["m0"] - h["m1"], h["b0"] - h["b1"]
    abn_m, abn_b = d["m0"] - d["m1"], d["b0"] - d["b1"]
    print(f"{TAG} Werkzeug fremd: Beil an Kupfer −{mine:.1f} (Baum −{baum:.1f}), Abnutzung Kupfer {abn_m:.2f} / Baum {abn_b:.2f}")
    if not 0 < mine < baum:
        err(f"Beil an Kupfer: Ertrag {mine:.1f} soll klein, aber > 0 sein (Baum {baum:.1f})")
    if not abn_m > abn_b > 0:
        err(f"Beil nutzt sich am Kupfer ({abn_m:.2f}) nicht stärker ab als am Baum ({abn_b:.2f})")


def wz_gegner_end():
    h = st["wzh"]
    print(f"{TAG} Werkzeug Bandit Leben {h['g0']:.1f} -> {h['g1']:.1f}")
    if h["g1"] >= h["g0"]:
        err("Beil-Hieb hat den Banditen nicht getroffen")


if PART == "werkzeug_hieb_bew":   # Klick-Kombo am Baum, Hieb ins Leere (Ausdauer), Klick in der Rolle; Rückfall Faust/Schwert separat
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, wz_vor("Ash_Test_Eiche")), (8.2, wz_halt("e0", "Ash_Test_Eiche")),
             (8.3, swing), (8.45, swing_release), (8.7, wz_anim("hieb1")), (10.3, wz_halt("e1", "Ash_Test_Eiche")), (10.4, swing), (10.55, swing_release), (10.8, wz_anim("hieb2")),
             (12.6, wz_halt("e2", "Ash_Test_Eiche")),
             (12.8, wz_vor("Ash_Test_Eiche", 600.0)), (13.6, wz_energie("l0")), (13.7, swing), (13.85, swing_release), (14.0, wz_anim("leer")), (14.0, wz_energie("l1")),
             (15.9, wz_halt("e3", "Ash_Test_Eiche")),
             (16.0, roll), (16.2, swing), (16.35, swing_release), (16.5, wz_anim("rolle")), (17.5, wz_hieb_end),
             (17.6, wz_erwarte("hieb1", "A_Ash_Tool_Axe_High_1")), (17.6, wz_erwarte("hieb2", "A_Ash_Tool_Axe_High_2")),
             (17.6, wz_erwarte("leer", "AS_1H_Attack_0")), (17.6, wz_erwarte("rolle", None)),
             # Gesamtprüfung Befund 2: ohne Ausdauer kein Hieb (vorher voller Hieb samt Ertrag)
             (18.0, wz_vor("Ash_Test_Eiche")), (18.6, wz_halt("e4", "Ash_Test_Eiche")), (18.7, lambda: pawn().call_method("ChangeEnergy", (-1000.0, False))),
             (18.8, swing), (18.95, swing_release), (19.2, wz_anim("ohne_ausdauer")), (21.0, wz_halt("e5", "Ash_Test_Eiche")),
             (21.1, lambda: err("Hieb ohne Ausdauer hat die Eiche getroffen") if st["wzh"]["e5"] < st["wzh"]["e4"] else None),
             (21.1, wz_erwarte("ohne_ausdauer", None)), (21.3, None)]
    STEPS.sort(key=lambda x: x[0])
if PART == "messer_stich_bew":   # Task 7 Schritt 4: Messer in der Hand -> Stich (Einhand), geduckt -> geduckter Stich; Hieb trifft die Eiche (minimal)
    STEPS = [(6.0, setup), (6.5, equip("Ash_Knife")), (8.0, wz_vor("Ash_Test_Eiche")), (8.8, swing), (8.95, swing_release), (9.2, wz_anim("stich")),
             (11.0, duck), (11.8, swing), (11.95, swing_release), (12.2, wz_anim("stich_geduckt")), (14.0, lambda: pawn().un_crouch(False)),
             (14.2, wz_erwarte("stich", "A_Ash_Tool_Knife_Stab")), (14.2, wz_erwarte("stich_geduckt", "A_Ash_Tool_Knife_Crouch")), (14.4, None)]
if PART == "werkzeug_hoehe_bew":   # Hacke: Eiche (Stamm auf Hüfthöhe) -> hoch, flacher Kadaver -> tief, geduckt -> geduckt
    STEPS = [(6.0, setup), (6.5, equip("Tool_StonePickaxe")), (8.0, wz_vor("Ash_Test_Eiche")), (8.3, swing), (8.45, swing_release), (8.7, wz_anim("hoch")),
             (11.0, wz_vor("Ash_Test_Kadaver", 110.0)), (11.3, swing), (11.45, swing_release), (11.7, wz_anim("tief")),
             (14.0, wz_vor("Ash_Test_Eiche")), (14.2, duck), (15.0, swing), (15.15, swing_release), (15.4, wz_anim("geduckt")), (17.0, lambda: pawn().un_crouch(False)),
             (17.2, wz_erwarte("hoch", "A_Ash_Tool_Pickaxe_High_1")), (17.2, wz_erwarte("tief", "A_Ash_Tool_Pickaxe_Low")),
             (17.2, wz_erwarte("geduckt", "A_Ash_Tool_Pickaxe_Crouch")),
             # Handtest 16.10.: direkt am Stein (Strahlen nach vorn starten im Stein) -> trotzdem tief
             (18.0, wz_vor("Ash_Test_Kupfer", 25.0)), (18.4, wz_halt("d0", "Ash_Test_Kupfer")), (18.5, swing), (18.65, swing_release), (18.9, wz_anim("dicht")),
             (20.0, wz_halt("d1", "Ash_Test_Kupfer")),
             (20.2, wz_erwarte("dicht", "A_Ash_Tool_Pickaxe_Low")),
             # 16.10. tiefer Hieb mit eigenem Schlag-Kasten (AN_AshToolTrace): muss den Stein auch ganz dicht treffen
             (20.2, lambda: err(f"tiefer Hieb dicht am Stein trifft nicht ({st['wzh']['d0']} -> {st['wzh']['d1']})") if st["wzh"]["d1"] >= st["wzh"]["d0"] else print(f"{TAG} Werkzeug dicht getroffen {st['wzh']['d0']} -> {st['wzh']['d1']}")),
             (20.4, None)]
if PART == "werkzeug_fremd_bew":   # Beil am Kupfer: kleiner Ertrag, stärkere Abnutzung als am Baum
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, wz_vor("Ash_Test_Eiche")), (8.2, wz_halt("b0", "Ash_Test_Eiche")), (8.2, wz_werkzeug_haltbar("b0")),
             (8.3, swing), (8.45, swing_release), (10.6, wz_halt("b1", "Ash_Test_Eiche")), (10.6, wz_werkzeug_haltbar("b1")),
             (10.8, wz_vor("Ash_Test_Kupfer")), (11.0, wz_halt("m0", "Ash_Test_Kupfer")), (11.0, wz_werkzeug_haltbar("m0")),
             (11.1, swing), (11.25, swing_release), (13.4, wz_halt("m1", "Ash_Test_Kupfer")), (13.4, wz_werkzeug_haltbar("m1")), (13.5, wz_fremd_end), (13.7, None)]
if PART == "werkzeug_gegner_bew":   # Beil als Notwaffe am Banditen
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, vor_bandit(110)), (8.1, wz_halt("g0", "Kampf_Bandit_A")),
             (8.3, swing), (8.45, swing_release), (8.7, wz_anim("gegner")), (10.6, wz_halt("g1", "Kampf_Bandit_A")), (10.7, wz_gegner_end),
             (10.8, wz_erwarte("gegner", "Seq_Beil_MH")), (11.0, None)]
# ---- Werkzeuge Task 4: Taste halten -> Schleife (Beil Wood-Chopping Start/Loop/End, Hacke Mining_Loop/Idle), Ende bei Loslassen/
#      keine Ausdauer/Wechsel; Spitzhacke behält die Zweihand-Haltung bis 8 s nach dem Hieb oder bis zum Loslaufen
def wz_comp():
    return next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWerkzeug")


def wz_diag(label):
    def fn():
        c, p = wz_comp(), pawn()
        vals = {}
        for k in ("HaltDauer", "Phase", "PhaseBis", "HandBeimStart", "Art", "HackeHaltung", "Gespielt"):
            try:
                v = c.get_editor_property(k)
                vals[k] = v.get_name() if hasattr(v, "get_name") else v
            except Exception as e:
                vals[k] = f"? {e}"[:50]
        try:
            vals["ShouldContinue"] = p.get_editor_property("ShouldContinueMainInteraction")
        except Exception as e:
            vals["ShouldContinue"] = f"? {e}"[:50]
        vals["tick"] = c.is_component_tick_enabled()
        h = p.get_editor_property("UsableItemActor")
        print(f"{TAG} Werkzeug Diagnose {label}: {vals} Hand {h.get_name() if h else None} Zeit {unreal.GameplayStatics.get_time_seconds(world()):.2f} Anim {anim_log()} Energie {p.get_editor_property('Energy')}")
    return fn


def wz_ausdauer_weg():
    pawn().call_method("ChangeEnergy", (-1000.0, False))


def wz_halt_end(label, mehr):
    def fn():
        h = st["wzh"]
        print(f"{TAG} Werkzeug Halten {label}: Haltbarkeit {h[mehr[0]]:.1f} -> {h[mehr[1]]:.1f} -> {h[mehr[2]]:.1f}")
        if not (h[mehr[0]] > h[mehr[1]] > h[mehr[2]]):
            err(f"Halten {label}: Schleife trifft nicht je Hieb ({h[mehr[0]]:.1f} / {h[mehr[1]]:.1f} / {h[mehr[2]]:.1f})")
    return fn


def wz_haltung(key):
    def fn():
        c = wz_comp()
        st.setdefault("wzg", {})[key] = (bool(c.get_editor_property("HackeHaltung")), (anim_log() or "-"))
    return fn


def wz_haltung_end():
    g = st["wzg"]
    print(f"{TAG} Werkzeug Hacken-Haltung {g}")
    if not g["nach"][0] or "AS_2H_Idle" not in g["nach"][1]:
        err(f"nach dem Hacken-Hieb keine Zweihand-Haltung ({g['nach']})")
    if g["spaet"][0]:
        err("Zweihand-Haltung nach 8 s noch an")
    if g["gelaufen"][0]:
        err("Zweihand-Haltung beim Loslaufen nicht beendet")


if PART == "werkzeug_ausweichen_bew":   # Handtest 16.10. („Ausweichen geht nicht, erst verzögert“): mitten im Beil-Hieb ausweichen -> sofort
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, wz_vor("Ash_Test_Eiche")), (8.2, swing), (8.3, swing_release),
             (8.5, wz_anim("im_hieb")), (8.52, lambda: print(f"{TAG} Werkzeug Ausweich-Zustand: attacking {pawn().get_editor_property('IsAttacking')}, oben {pawn().get_editor_property('UpperBody')}, Hand {pawn().get_editor_property('UsableItemActor').get_name() if pawn().get_editor_property('UsableItemActor') else '-'}")), (8.55, roll), (8.85, wz_anim("nach_alt")),
             (9.5, wz_erwarte("im_hieb", "AS_1H_Attack_0")),
             (9.5, lambda: err(f"Ausweichen im Hieb verzögert: 0,3 s nach Alt noch {st['wza']['nach_alt']}") if "Attack" in st["wza"]["nach_alt"] else print(f"{TAG} Werkzeug Ausweichen: {st['wza']['nach_alt']}")),
             (9.7, None)]
if PART == "werkzeug_halten_bew":   # Beil halten -> kein Einzelhieb (16.10.), Start/Loop (Treffer je Hieb) -> loslassen End; Hacke halten -> Mining_Loop; Ausdauer leer -> Ende
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, wz_vor("Ash_Test_Eiche")), (8.2, swing), (8.5, wz_anim("h_hieb")), (9.0, wz_diag("halten 0,8 s")), (10.0, wz_diag("halten 1,8 s")), (10.5, wz_diag("halten 2,3 s")), (11.0, wz_diag("halten 2,8 s")), (11.6, wz_diag("halten 3,4 s")),
             (11.2, wz_anim("h_schleife1")), (11.3, wz_halt("s0", "Ash_Test_Eiche")), (12.3, wz_halt("s1", "Ash_Test_Eiche")),
             (13.3, wz_halt("s2", "Ash_Test_Eiche")), (13.4, wz_anim("h_schleife2")), (13.5, swing_release), (13.75, wz_anim("h_ende")),
             (13.9, wz_halt_end("Beil", ("s0", "s1", "s2"))),
             (15.5, wz_vor("Ash_Test_Eiche")), (15.6, swing), (18.6, wz_anim("h_vor_leer")), (18.7, wz_ausdauer_weg), (19.1, wz_anim("h_leer")), (19.8, swing_release),
             (27.5, lambda: err(f"Halten: erst ein Einzelhieb ({st['wza']['h_hieb']}) – S7even 16.10.: Halten = nur Schleife") if "Attack" in st["wza"]["h_hieb"] else None), (27.5, wz_erwarte("h_schleife1", "Wood-Chopping_")),
             (27.5, wz_erwarte("h_schleife2", "A_Ash_Tool_Axe_Hold_Loop")), (27.5, wz_erwarte("h_ende", "A_Ash_Tool_Axe_Hold_End")),
             (27.5, wz_erwarte("h_vor_leer", "A_Ash_Tool_Axe_Hold_Loop")), (27.5, wz_erwarte("h_leer", "Wood-Chopping_End")),
             (27.7, None)]
if PART == "hacke_halten_bew":   # Hacke halten -> Mining_Loop (Treffer je Hieb), loslassen -> Mining_Idle
    # erst landen lassen: ESRPG setzt das Halten bei jedem Wechsel der Bewegungsart zurück (MovementModeChanged -> ResetInteractionStates)
    STEPS = [(6.0, setup), (6.5, equip("Tool_StonePickaxe")), (8.0, wz_vor("Ash_Test_Kupfer")), (9.0, swing), (9.3, wz_anim("k_hieb")),
             (11.3, wz_diag("hacke 2,3 s")), (13.6, wz_anim("k_schleife")), (13.7, swing_release), (14.0, wz_anim("k_ende")),
             (14.3, wz_erwarte("k_schleife", "A_Ash_Tool_Pickaxe_Hold_Loop")), (14.3, wz_erwarte("k_ende", "A_Ash_Tool_Pickaxe_Hold_End")), (14.5, None)]
# ---- Halten-Griff (S7even 16.10.): beim Halten sitzt das Modell auf der Halten-Lage (AshGrip_*_Hold), sonst auf der normalen
def g_lage(key):
    def fn():
        h = pawn().get_editor_property("UsableItemActor")
        c = wz_comp()
        meshes = list(c.get_editor_property("GriffMeshes"))
        for m in h.get_components_by_class(unreal.StaticMeshComponent):
            sm = m.get_editor_property("static_mesh")
            if sm in meshes:
                i = meshes.index(sm)
                ist = m.get_editor_property("relative_location")
                soll_n = c.get_editor_property("GriffNormal")[i].translation
                soll_h = c.get_editor_property("GriffHalten")[i].translation
                st.setdefault("glage", {})[key] = (round((ist - soll_n).length(), 2), round((ist - soll_h).length(), 2), round((soll_n - soll_h).length(), 2))
    return fn


def g_end():
    g = st.get("glage", {})
    print(f"{TAG} Werkzeug Halten-Griff (Abstand zu normal, zu halten, normal-halten) {g}")
    for k, idx in (("ruhe", 0), ("schleife", 1), ("danach", 0)):
        if k not in g:
            err(f"Halten-Griff {k}: kein Modell gefunden")
        elif g[k][idx] > 0.5:
            err(f"Halten-Griff {k}: Modell nicht auf der {'Halten' if idx else 'normalen'}-Lage ({g[k]})")
    if g.get("ruhe", (0, 0, 0))[2] < 0.5:
        print(f"{TAG} Werkzeug Hinweis: Halten-Lage = normale Lage (noch nicht eingestellt) – Prüfung beweist dann wenig")


if PART == "werkzeug_griff_bew":
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, wz_vor("Ash_Test_Eiche")), (8.5, g_lage("ruhe")), (8.6, swing),
             (12.0, g_lage("schleife")), (12.1, swing_release), (14.0, g_lage("danach")), (14.2, g_end), (14.4, None)]
if PART == "werkzeug_wechsel_bew":   # Schleife läuft, Schnellleiste auf Schwert: ESRPG sperrt den Wechsel während der Arbeit (BlockUsedSlot) ->
    # Schleife läuft weiter, kein Schwert-Hieb; nach dem Loslassen endet sie und das Schwert kommt in die Hand
    def w_hand(want):
        def fn():
            h = pawn().get_editor_property("UsableItemActor")
            n = h.get_class().get_name() if h else "-"
            print(f"{TAG} Werkzeug Wechsel: Hand {n}")
            if want not in n:
                err(f"Hand {n} statt {want}")
        return fn
    STEPS = [(6.0, setup), (6.2, equip("Weapon_Sword")), (6.5, equip("Tool_StoneHatchet")), (8.0, wz_vor("Ash_Test_Eiche")), (8.2, swing),
             (11.5, wz_anim("w_schleife")), (11.6, reselect("Weapon_Sword")), (12.8, wz_anim("w_gesperrt")), (12.9, w_hand("StoneHatchet")),
             (13.0, swing_release), (15.0, wz_anim("w_nach")), (15.1, w_hand("Sword")),
             (15.2, wz_erwarte("w_schleife", "A_Ash_Tool_Axe_Hold_Loop")), (15.2, wz_erwarte("w_gesperrt", "A_Ash_Tool_Axe_Hold_Loop")),
             (15.2, wz_erwarte("w_nach", None)), (15.4, None)]
if PART == "hacke_wechsel_bew":   # Gesamtprüfung Befund 5: nach Hacken-Hieb aufs Schwert wechseln -> Zweihand-Haltung endet
    STEPS = [(6.0, setup), (6.2, equip("Weapon_Sword")), (6.5, equip("Tool_StonePickaxe")), (8.0, wz_vor("Ash_Test_Kupfer")), (9.0, swing), (9.15, swing_release),
             (11.8, wz_haltung("nach")), (12.0, reselect("Weapon_Sword")), (14.5, wz_haltung("schwert")),
             (14.7, lambda: err(f"Hacken-Haltung nach Wechsel aufs Schwert noch an ({st['wzg']['schwert']})") if st["wzg"]["schwert"][0] or "AS_2H_Idle" in st["wzg"]["schwert"][1] else None),
             (14.7, lambda: err("nach dem Hacken-Hieb keine Zweihand-Haltung") if not st["wzg"]["nach"][0] else None), (14.9, None)]
if PART == "hacke_haltung_bew":   # Hacke: nach dem Hieb Zweihand-Haltung (AS_2H_Idle oben), aus nach 8 s; neuer Hieb + Loslaufen -> aus
    STEPS = [(6.0, setup), (6.5, equip("Tool_StonePickaxe")), (8.0, wz_vor("Ash_Test_Kupfer")), (9.0, swing), (9.15, swing_release), (9.7, wz_diag("hacke nach Hieb")), (10.7, wz_diag("hacke 1,7 s")),
             (11.8, wz_haltung("nach")), (21.3, wz_haltung("spaet")), (21.4, swing), (21.55, swing_release)] +             [(23.8, walk_on), (25.0, wz_haltung("gelaufen")), (25.1, walk_off), (25.2, wz_haltung_end), (25.4, None)]
def wz_links(key, sockel):
    # linke Hand am Stiel (16.10.): Abstand Handgelenk hand_l zum Sockel AshLeftHand_* (an hand_r), Stärke LinksAlpha
    def fn():
        m = pawn().get_editor_property("mesh")
        d = (m.get_socket_location("hand_l") - m.get_socket_location(sockel)).length()
        st.setdefault("wzl", {})[key] = (round(d, 1), round(wz_comp().get_editor_property("LinksAlpha"), 2), anim_log() or "-")
    return fn


def wz_links_end():
    g = st["wzl"]
    print(f"{TAG} Werkzeug linke Hand (Abstand cm, Stärke, Animation) {g}")
    for k in ("hacke", "beil_halten"):
        if g[k][1] < 0.95 or g[k][0] > 3.0:
            err(f"linke Hand {k}: nicht am Stiel ({g[k]})")
    for k in ("beil", "hacke_gelaufen", "hacke_hieb"):
        if g[k][1] > 0.05:
            err(f"linke Hand {k}: Ausrichtung an, obwohl einhändig ({g[k]})")


if PART == "links_hand_bew":
    STEPS = [(6.0, setup), (6.5, equip("Tool_StonePickaxe")), (8.0, wz_vor("Ash_Test_Kupfer")), (9.0, swing), (9.15, swing_release), (9.6, wz_links("hacke_hieb", "AshLeftHand_Pickaxe")),
             (11.0, wz_links("hacke", "AshLeftHand_Pickaxe")), (11.2, walk_on), (12.5, wz_links("hacke_gelaufen", "AshLeftHand_Pickaxe")), (12.6, walk_off),
             (13.0, equip("Tool_StoneHatchet")), (15.0, wz_vor("Ash_Test_Eiche")), (15.5, wz_links("beil", "AshLeftHand_Hatchet_Hold")), (15.6, swing),
             (19.0, wz_links("beil_halten", "AshLeftHand_Hatchet_Hold")), (19.1, swing_release), (21.0, wz_links_end), (21.2, None)]
def wz_pos(key):
    def fn():
        p = pawn()
        st.setdefault("wzp", {})[key] = (p.get_actor_location(), bool(p.get_editor_property("IsBlockRotation")), anim_log() or "-")
    return fn


def wz_sperre_end():
    g = st["wzp"]
    schleife = (g["s2"][0] - g["s1"][0]).length()
    danach = (g["d2"][0] - g["d1"][0]).length()
    print(f"{TAG} Werkzeug Sperre: in der Schleife {schleife:.0f} cm, danach {danach:.0f} cm, Drehsperre {g['s2'][1]}/{g['d2'][1]}, {g['s2'][2]}")
    if schleife > 10:
        err(f"in der Halten-Schleife bewegt ({schleife:.0f} cm)")
    if not g["s2"][1]:
        err("in der Halten-Schleife keine Drehsperre")
    if "Wood-Chopping_End" in g["d2"][2]:
        err(f"End-Animation läuft beim Loslaufen weiter (Gleiten): {g['d2'][2]}")
    if danach < 25 or g["d2"][1]:
        err(f"nach dem Loslassen nicht wieder frei ({danach:.0f} cm, Drehsperre {g['d2'][1]})")


if PART == "werkzeug_sperre_bew":   # S7even 16.10.: in der Halten-Schleife keine Bewegung (wie Auffüllen am Wasser), danach wieder frei
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, wz_vor("Ash_Test_Eiche")), (8.2, swing), (11.0, wz_pos("s1")), (11.1, walk_on),
             (12.5, wz_pos("s2")), (12.6, lambda: st.update(walk=False)), (12.7, swing_release), (12.9, wz_pos("d1")), (12.95, walk_on), (13.7, wz_pos("d2")),
             (13.8, lambda: st.update(walk=False)), (16.5, wz_sperre_end), (16.7, None)]
# ---- Werkzeuge Task 5: Treffer-Rückmeldung – Kamera-Stoß an Baum/Stein, Funken beim Beil am Kupfer (Klang/Späne: ESRPG, Handtest)
def wz_fx_start(key):
    def fn():
        pawn().call_method("AshWumms", (True,))
        st.setdefault("wzfx", {})[key] = {"stoss": 0.0, "funken": 0, "t0": unreal.GameplayStatics.get_time_seconds(world())}
        st["wzfx_akt"] = key
    return fn


def wz_fx_probe():
    # wie k_stoss_probe: Kamera-Stoß = Kamera vor der Kamera-Komponente (cm, Blickrichtung); Effekte hängen an den WorldSettings
    key = st.get("wzfx_akt")
    if not key:
        return
    pl = pawn()
    pcm = unreal.GameplayStatics.get_player_camera_manager(world(), 0)
    cam = pl.get_component_by_class(unreal.CameraComponent)
    vor = unreal.MathLibrary.get_forward_vector(pcm.get_camera_rotation())
    v = (pcm.get_camera_location() - cam.get_world_location()).dot(vor)
    st["wzfx"][key]["stoss"] = max(st["wzfx"][key].get("stoss") or 0.0, round(v, 1))
    for c in world().get_world_settings().get_components_by_class(unreal.ParticleSystemComponent):
        t = c.get_editor_property("template")
        if t and c.is_active() and "Sparks" in t.get_name():
            st["wzfx"][key]["funken"] += 1


def wz_fx_end():
    st["wzfx_akt"] = None
    fx = st["wzfx"]
    print(f"{TAG} Werkzeug Rückmeldung {fx}")
    if fx["baum"]["stoss"] < 1.0:
        err(f"Beil an der Eiche: kein Kamera-Stoß ({fx['baum']['stoss']} cm)")
    if fx["kupfer"]["stoss"] < 1.0:
        err(f"Beil am Kupfer: kein Kamera-Stoß ({fx['kupfer']['stoss']} cm)")
    if fx["kupfer"]["funken"] < 1:
        err("Beil am Kupfer: keine Funken")
    if fx["baum"]["funken"] > 0:
        err("Beil an der Eiche: Funken (nur am Stein/Erz)")


if PART == "werkzeug_fx_bew":
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, wz_vor("Ash_Test_Eiche")), (9.0, wz_fx_start("baum")), (9.0, swing), (9.15, swing_release)] + \
            [(9.2 + i / 20.0, wz_fx_probe) for i in range(30)] + \
            [(11.0, wz_vor("Ash_Test_Kupfer")), (12.0, wz_fx_start("kupfer")), (12.0, swing), (12.15, swing_release)] + \
            [(12.2 + i / 20.0, wz_fx_probe) for i in range(30)] + [(14.0, wz_fx_end), (14.2, None)]
    STEPS.sort(key=lambda x: x[0])
if PART == "hinrichtung_speer_bew":   # zweihändig: 2H-Spieler-Animation, Gegner mit Bloße-Hand-Animation (S7even 12.10.)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_WoodenSpear")), (8.0, vor_bandit(110)), (8.1, wehrlos_treffer), (8.9, hr_log("bereit")),
             (9.0, swing), (9.12, swing_release), (9.6, hr_log("spielt")), (12.4, hr_log("ende")),
             (12.5, hr_end("vorn", "AS_2H_Execution_01", "AS_2H_Enemy_01")), (12.8, None)]
def tod_probe(label):
    def fn():
        b = bandit()
        m = b.get_editor_property("mesh")
        boden = b.get_actor_location().z - b.get_editor_property("capsule_component").get_scaled_capsule_half_height()
        st.setdefault("tp", []).append((label, round(m.get_socket_location("pelvis").z - boden), int(m.is_simulating_physics("pelvis")), bandit_anim(b)[:34], int(b.get_editor_property("IsAlive"))))
    return fn


def tod_pose_end():
    tp = st.pop("tp")
    for x in tp:
        print(TAG, "Tod-Pose (t, Becken cm, Ragdoll, Animation, lebt)", x)
    k = next((i for i, x in enumerate(tp) if x[1] < 30), None)   # liegt
    if k is None:
        err("Bandit liegt nach der Hinrichtung nicht")
        return
    hoch = max(x[1] for x in tp[k:])
    if hoch > 60:
        err(f"Bandit steht nach dem Hinlegen wieder auf / fällt neu (Becken bis {hoch} cm)")
    if tp[-1][4]:
        err("Bandit lebt noch")


if PART == "tod_pose_bew":   # Punkt 4: was passiert mit dem Banditen nach der Hinrichtung (bleibt er liegen?)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, vor_bandit(110)), (8.1, wehrlos_treffer), (9.0, swing), (9.12, swing_release)] +             [(9.2 + i / 5.0, tod_probe(f"{i / 5.0:.1f}")) for i in range(25)] + [(14.3, tod_pose_end), (14.6, None)]
if PART == "hinrichtung_hinten_bew":   # angeschlichen von hinten (geduckt, Bandit ahnungslos)
    # ducken VOR dem Versetzen (direkt danach griff crouch() mit Schwert nicht, Test 12.10.)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (7.0, duck), (8.0, vor_bandit(110, hinten=True)), (8.9, hr_log("bereit")),
             (9.0, swing), (9.12, swing_release), (9.6, hr_log("spielt")), (12.0, hr_log("ende")),
             (12.1, hr_end("hinten", "AS_1H_Execution_01", "AS_1H_Enemy_Execution_01")), (12.4, None)]
if PART == "schleich_bemerkt_bew":   # 17.10. (IsValid-Falle in AC_AshBandit.HinrichtbarInfo): bemerkter, wacher Bandit -> geduckt kein Schleichangriff
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (7.0, duck), (8.0, vor_bandit(110, seitlich=0.0)), (8.9, hr_log("vorher")),
             (9.0, bandit_bemerkt), (10.0, vor_bandit(110, seitlich=0.0)), (10.9, hr_log("bemerkt_geduckt")), (11.0, schleich_bemerkt_end), (11.2, None)]
if PART == "schleich_bew":   # Schleichangriff: geduckt neben ahnungslosem Banditen -> Ducken-Angriff, doppelter Schaden; danach bemerkt -> normal
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (7.0, duck), (8.0, vor_bandit(110, seitlich=0.0)), (8.9, hr_log("bereit")),
             (9.0, swing), (9.12, swing_release), (9.3, hr_log("schleicht")), (10.8, hr_log("nach_schleich")),
             (11.0, lambda: pawn().un_crouch(False)), (11.5, hr_log("normal_bereit")), (11.6, swing), (11.72, swing_release),
             (13.4, hr_log("nach_normal")), (13.5, schleich_end), (13.8, None)]


def diag(label):
    # Mess-Runde Handtest 3 (12.10. abends): Haltung/Stance/CurrentWeapon, Zieh-Marke, Montage, Tempo, Fußschwung-Rohwert
    def fn():
        p = pawn()
        body = p.get_editor_property("mesh")
        ai = body.get_anim_instance()
        sa = schicht_ai(body)
        f = body.get_socket_location("foot_l") - body.get_socket_location("pelvis")
        fwd = p.get_actor_forward_vector()
        st.setdefault("dg", []).append((label, str(p.get_editor_property("Stance")).split(".")[-1][:14], sa.get_editor_property("AshHaltung"),
                                        ai.get_editor_property("Current Weapon"), int(zieh_aktiv(ai)),
                                        (anim_log() or "-").split("@")[0][:28], round(p.get_velocity().length()), round(f.x * fwd.x + f.y * fwd.y),
                                        int(p.get_movement_component().is_crouching()), sa.get_editor_property("AshUseStanceLayer"), sa.get_editor_property("AshPaketDirekt")))
    return fn


def diag_end():
    print(f"{TAG} Diagnose (Schritt, Stance, Haltung, Waffe, Zieh, Montage, Tempo, Fuß, geduckt, ESRPG-Schicht, Paket direkt):")
    for x in st.pop("dg", []):
        print(f"{TAG}   {x}")


def h3_probe(label):
    def fn():
        p = pawn()
        ai = p.get_editor_property("mesh").get_anim_instance()
        st.setdefault("h3", []).append((label, int(zieh_aktiv(ai)),
                                        round(p.get_velocity().length()), round(ai.get_editor_property("AshFackelAlpha"), 2), st.get("t", 0)))
    return fn


def h3_zieh(prefix):
    return sum(x[1] for x in st.get("h3", []) if x[0].startswith(prefix))


def h3_end_schlag():
    n = h3_zieh("nach")
    print(f"{TAG} Schlag: Zieh-Proben nach dem Schlag {n}, beim Ausrüsten {h3_zieh('aus')}")
    if n:
        err(f"nach dem Schlag spielt eine Zieh-/Wegsteck-Animation ({n} Proben)")
    if h3_zieh("aus") < 5:
        err("beim Ausrüsten im Stand keine Zieh-Animation")


def h3_end_wechsel():
    sp, fa = h3_zieh("speer"), h3_zieh("fackel")
    print(f"{TAG} Waffenwechsel: Zieh-Proben Schwert->Speer {sp}, Speer->Fackel {fa}, Fackel->Schwert {h3_zieh('schwert')}")
    for name, n in (("Schwert->Speer", sp), ("Speer->Fackel", fa), ("Fackel->Schwert", h3_zieh("schwert"))):
        if n < 8:
            err(f"Wechsel {name}: keine Wechsel-Animation ({n} Proben)")


def h3_end_rolle():
    log = st.pop("h3", [])
    t0 = st["rolle_t0"]
    # erst nach dem Rollen-Ende zählen: erste Probe nach dem langsamsten Moment (Rolle steht/blendet aus), die wieder >= 300 cm/s hat
    r = [x for x in log if x[0].startswith("rolle")]
    tief = min(range(len(r)), key=lambda k: r[k][2] if 0.5 < r[k][4] - t0 < 1.3 else 1e9)
    frei = next((x[4] - t0 for x in r[tief:] if x[2] >= 300), None)
    print(f"{TAG} Rolle: wieder 3 m/s nach {frei} s; Tempi {[x[2] for x in log]}")
    if frei is None or frei > 1.2:   # Rolle ~0,75 s + normales Anlaufen bis 3 m/s
        err(f"nach der Rolle zu lange unbeweglich ({frei} s)")


def h3_end_fackel():
    an = [x[3] for x in st.get("h3", []) if x[0].startswith("zieh") and x[1]]
    print(f"{TAG} Fackel ziehen: Arm-Drehung während der Zieh-Animation {an}")
    if not an:
        err("keine Zieh-Animation beim Fackel-Ziehen")
    elif max(an) > 0.25:
        err(f"Fackel-Armdrehung beim Ziehen aktiv (bis {max(an)})")


def idle_probe(label):
    # Ducken im Stand: Fuß links/rechts zum Becken (Figur-Raum vorn/seitlich), Blend-Space-Eingaben
    def fn():
        p = pawn()
        body = p.get_editor_property("mesh")
        ai = body.get_anim_instance()
        fwd = p.get_actor_forward_vector()
        right = unreal.Vector(-fwd.y, fwd.x, 0.0)
        out = []
        for f in ("foot_l", "foot_r"):
            d = body.get_socket_location(f) - body.get_socket_location("pelvis")
            out.append((round(d.x * fwd.x + d.y * fwd.y), round(d.x * right.x + d.y * right.y)))
        st.setdefault("idle", []).append((label, out, round(ai.get_editor_property("GroundSpeed(Length)"), 1), round(ai.get_editor_property("Direction(Degree)")),
                                          ai.get_editor_property("Should Move"), round(p.get_velocity().length(), 1)))
    return fn


def idle_end():
    log = st.pop("idle", [])
    print(f"{TAG} Ducken im Stand (Schritt, Füße [vorn, seitlich], Tempo, Richtung, soll laufen, echt):")
    for x in log:
        print(f"{TAG}   {x}")
    for ph in ("bloss", "schwert", "schwert_stopp"):
        v = [x for x in log if x[0].startswith(ph)]
        if v:
            span = max(max(abs(a[1][0][0] - b[1][0][0]) for a in v for b in v), max(abs(a[1][1][0] - b[1][1][0]) for a in v for b in v))
            print(f"{TAG} {ph}: Fuß-Bewegung im Stand {span} cm")
            if span > 12:
                err(f"Ducken im Stand ({ph}): Füße laufen ({span} cm), Rückwärts-Schleichen")


if PART == "p1_ducken_idle_bew":   # Handtest 3 Punkt 1: geduckt stehen mit Waffe -> lief rückwärts
    STEPS = [(6.0, setup), (6.5, duck)] + [(7.5 + i / 10.0, idle_probe(f"bloss+{i}")) for i in range(12)] + [(8.8, equip("Weapon_Sword"))] + \
            [(10.5 + i / 10.0, idle_probe(f"schwert+{i}")) for i in range(12)] + [(11.8, walk_on), (12.8, walk_off)] + \
            [(13.0 + i / 10.0, idle_probe(f"schwert_stopp+{i}")) for i in range(15)] + [(14.6, idle_end), (14.9, None)]
    st["walk_min"] = 50


def fein(label):
    def fn():
        p = pawn()
        ai = p.get_editor_property("mesh").get_anim_instance()
        sa = schicht_ai(p.get_editor_property("mesh"))
        st.setdefault("fein", []).append((label, int(ai.get_editor_property("Is One Handed")), ai.get_editor_property("Current Weapon"), round(ai.get_editor_property("AshWechselZeit"), 2),
                                          int(ai.get_editor_property("Is In Air")), int(ai.get_editor_property("Is Roll")), sa.get_editor_property("AshHaltung"), int(sa.get_editor_property("AshFackel")),
                                          int(zieh_aktiv(ai))))
    return fn


def ende_probe():
    p = pawn()
    body = p.get_editor_property("mesh")
    sa = schicht_ai(body)
    h = body.get_socket_location("hand_r") - body.get_socket_location("pelvis")
    st.setdefault("ep", []).append((round(st.get("t", 0), 3), (anim_log() or "-").split("@")[0][:22], int(sa.get_editor_property("AshUseStanceLayer")), int(sa.get_editor_property("AshPaketDirekt")), h))


def ende_end():
    ep = st.pop("ep")
    sprung = []
    for a, b in zip(ep, ep[1:]):
        d = (b[4] - a[4]).length()
        sprung.append((round(d), a[0], a[1], a[2], a[3]))
    print(TAG, "Schlag-Ende: größte Handsprünge (cm/Bild, t, Montage, ESRPG-Schicht, Paket direkt):", sorted(sprung, reverse=True)[:6])
    print(TAG, "Schlag-Ende: Schicht-Wechsel:", [(x[0], x[1], x[2], x[3]) for a_, x in zip(ep, ep[1:]) if (a_[2], a_[3]) != (x[2], x[3])])


if PART == "schlag_ende_bew":   # S7even 12.10.: nach dem Schwert-Angriff zu schneller, ruckartiger Wechsel in den Stand
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (9.0, swing), (9.12, swing_release)] + [(9.8 + i / 60.0, ende_probe) for i in range(90)] + [(11.4, ende_end), (11.7, None)]
if PART == "fein_schlag_bew":
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (9.0, swing), (9.12, swing_release)] + [(9.0 + i / 20.0, fein(f"{i / 20.0:.2f}")) for i in range(60)] +             [(12.1, lambda: [print(TAG, "fein (t, einh, Waffe, WechselZeit, Luft, Rolle, Haltung, Fackel, Zieh)", x) for x in st.pop("fein")]), (12.4, None)]
def schritt_probe():
    # Standfuß-Rutschen beim geduckten Gehen: Fuß in Bodennähe (tiefster Fuß) -> seine waagrechte Weltgeschwindigkeit; passt die Animation
    # zum Tempo, steht der Standfuß fast still (Rutschen klein im Verhältnis zum Lauftempo)
    p = pawn()
    body = p.get_editor_property("mesh")
    fl, fr = body.get_socket_location("foot_l"), body.get_socket_location("foot_r")
    tief = fl if fl.z < fr.z else fr
    seite = "l" if fl.z < fr.z else "r"
    st.setdefault("sp", []).append((st.get("t", 0), seite, tief, round(p.get_velocity().length())))


def schritt_end(name, grenze=0.35):
    def fn():
        sp = st.pop("sp", [])
        rutsch = []
        for (t0, s0, a, v0), (t1, s1, b_, v1) in zip(sp, sp[1:]):
            if s0 == s1 and t1 > t0:
                rutsch.append(((b_ - a) * unreal.Vector(1, 1, 0)).length() / (t1 - t0))
        tempo = sum(x[3] for x in sp) / max(len(sp), 1)
        mittel = sum(rutsch) / max(len(rutsch), 1)
        print(f"{TAG} Schleichen {name}: Tempo {tempo:.0f} cm/s, Standfuß rutscht im Mittel {mittel:.0f} cm/s ({mittel / max(tempo, 1) * 100:.0f} %)")
        if tempo > 50 and mittel > tempo * grenze:
            err(f"Schleichen {name}: Standfuß rutscht {mittel:.0f} cm/s bei {tempo:.0f} cm/s (Schritte passen nicht zum Tempo)")
    return fn


if PART == "geh_schritte_bew":   # Vergleich der Messung: normales Gehen (sollte gut passen)
    STEPS = [(6.0, setup), (7.0, frei_on)] + [(7.8 + i / 30.0, schritt_probe) for i in range(45)] + [(9.4, lambda: st.update(sprint=False)), (9.5, schritt_end("Gehen")), (9.8, None)]
if PART == "schleich_schritte_bew":   # S7even 12.10.: Schleichen „zu große Schritte“ – Standfuß-Rutschen bloß / mit Schwert
    STEPS = [(6.0, setup), (6.5, duck), (7.0, frei_on)] + [(7.8 + i / 30.0, schritt_probe) for i in range(45)] + [(9.4, lambda: st.update(sprint=False)), (9.5, schritt_end("bloß")),
             (9.7, equip("Weapon_Sword")), (11.2, frei_on)] + [(12.0 + i / 30.0, schritt_probe) for i in range(45)] + \
            [(13.6, lambda: st.update(sprint=False)), (13.7, schritt_end("Schwert")), (14.0, None)]
    st["walk_min"] = 50


if PART == "h3_schlag_bew":   # Handtest 3 Punkt 5: nach einem Schlag keine Wegsteck-/Zieh-Animation (Ausrüsten im Stand zeigt sie gleich)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword"))] + [(6.5 + i / 10.0, h3_probe("aus")) for i in range(1, 20)] + \
            [(9.0, swing), (9.12, swing_release)] + [(10.4 + i / 10.0, h3_probe("nach")) for i in range(20)] + [(12.5, h3_end_schlag), (12.8, None)]
if PART == "h3_wechsel_bew":   # Punkt 3: Wechsel zwischen Waffen zeigt Wegstecken/Ziehen
    STEPS = [(6.0, setup), (6.1, equip("Weapon_WoodenSpear")), (6.2, equip("Weapon_Torch")), (6.3, equip("Weapon_Sword")),
             (9.0, reselect("Weapon_WoodenSpear"))] + [(9.0 + i / 10.0, h3_probe("speer")) for i in range(1, 30)] + \
            [(12.2, lambda: pcm()[1].call_method("TryToSelectHotbarSlot_Server", (9,)))] + [(12.2 + i / 10.0, h3_probe("fackel")) for i in range(1, 30)] + \
            [(15.4, reselect("Weapon_Sword"))] + [(15.4 + i / 10.0, h3_probe("schwert")) for i in range(1, 30)] + [(18.6, h3_end_wechsel), (18.9, None)]
if PART == "h3_rolle_bew":   # Punkt 6: nach der Rolle sofort weiterlaufen
    STEPS = [(6.0, setup), (7.0, lambda: st.update(hold_right=True)), (8.0, lambda: (st.update(rolle_t0=st["t"]), roll())),] + \
            [(8.0 + i / 20.0, h3_probe("rolle")) for i in range(1, 50)] + [(10.6, lambda: st.update(hold_right=False)), (10.7, h3_end_rolle), (11.0, None)]
if PART == "h3_fackel_bew":   # Punkt 2: beim Ziehen der Fackel keine Armdrehung (Hand griff durch die Brust)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Torch")), (7.0, reselect(""))] + \
            [(9.5, lambda: pcm()[1].call_method("TryToSelectHotbarSlot_Server", (9,)))] + [(9.5 + i / 20.0, h3_probe("zieh")) for i in range(1, 40)] + \
            [(11.6, h3_end_fackel), (11.9, None)]


if PART == "diag_schlag_bew":   # 5: nach einem Schlag Wegsteck-Animation?
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.5, diag("stehen")), (8.6, swing), (8.72, swing_release)] + \
            [(8.6 + i / 5.0, diag(f"schlag+{i / 5.0:.1f}")) for i in range(1, 16)] + [(11.9, diag_end), (12.2, None)]
if PART == "diag_wechsel_bew":   # 3: Schwert -> Speer -> Fackel im Stand
    STEPS = [(6.0, setup), (6.2, equip("Weapon_WoodenSpear")), (6.4, equip("Weapon_Torch")), (6.6, equip("Weapon_Sword")), (8.5, diag("schwert")),
             (8.6, reselect("Weapon_WoodenSpear"))] + [(8.6 + i / 5.0, diag(f"speer+{i / 5.0:.1f}")) for i in range(1, 13)] + \
            [(11.2, reselect("Weapon_Sword"))] + [(11.2 + i / 5.0, diag(f"schwert+{i / 5.0:.1f}")) for i in range(1, 13)] + [(13.9, diag_end), (14.2, None)]
if PART == "diag_rolle_bew":   # 6: nach der Rolle kurz unbeweglich? (rechts halten, rollen, weiter rechts halten)
    STEPS = [(6.0, setup), (7.0, lambda: st.update(hold_right=True)), (8.0, roll)] + [(8.0 + i / 10.0, diag(f"rolle+{i / 10.0:.1f}")) for i in range(1, 26)] + \
            [(10.7, lambda: st.update(hold_right=False)), (10.8, diag_end), (11.0, None)]
if PART == "diag_ducken_bew":   # 1: geduckt gehen ohne/mit Schwert
    STEPS = [(6.0, setup), (6.5, duck), (7.0, walk_on)] + [(7.6 + i / 10.0, diag(f"bloss+{i / 10.0:.1f}")) for i in range(6)] + [(8.3, walk_off),
             (8.5, equip("Weapon_Sword")), (10.0, walk_on)] + [(10.6 + i / 10.0, diag(f"schwert+{i / 10.0:.1f}")) for i in range(6)] + \
            [(11.3, walk_off), (11.4, diag_end), (11.7, None)]
    st["walk_min"] = 100


if PART == "wehrlos_bew":   # Handtest 2 Task 9b: Bandit unter 25 % Leben einmal 4 s betäubt, danach KI wieder an (und Flucht wie bisher)
    STEPS = [(6.0, setup), (7.0, wehrlos_log("vorher")), (7.1, wehrlos_treffer), (7.6, wehrlos_log("betaeubt")), (9.0, wehrlos_log("schleife")),
             (12.6, wehrlos_log("danach")), (12.7, wehrlos_end), (13.0, None)]


if PART == "wegstecken_bew":   # Handtest 12.10. Punkt 10: gleiche Schnellleisten-Taste nochmal -> Waffe weg, nochmal -> wieder da
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, haltung_merken("gezogen")), (8.1, reselect("Weapon_Sword")), (9.6, haltung_merken("nochmal")),
             (9.7, reselect("Weapon_Sword")), (11.2, haltung_merken("wieder")), (11.3, wegstecken_end), (11.6, None)]
if PART == "ziehen_bew":   # Handtest 12.10. Punkt 11: Ziehen/Wegstecken im Laufen/Sprint -> Paket-Animation im Oberkörper, Beine laufen weiter
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (7.0, reselect("")), (8.5, frei_on)] + [(9.4 + i / 40.0, ziehen_probe("laufen")) for i in range(16)] + [(9.8, reselect("Weapon_Sword"))] + [(9.8 + i / 40.0, ziehen_probe("ziehen")) for i in range(1, 68)] + [(11.5, reselect(""))] + [(11.5 + i / 40.0, ziehen_probe("wegstecken")) for i in range(1, 68)] + [(13.2, lambda: st.update(sprint=False)), (13.3, ziehen_end), (13.6, None)]
    STEPS.sort(key=lambda x: x[0])
def figur_werte(label):
    def fn():
        ai = pawn().get_editor_property("mesh").get_anim_instance()
        vals = {k: ai.get_editor_property(k) for k in ("GroundSpeed(Length)", "Direction(Degree)", "AshIsCrouching", "Is One Handed", "Should Move")}
        vals = {k: (round(v, 1) if isinstance(v, float) else v) for k, v in vals.items()}
        st.setdefault("fw", []).append((label, vals))
    return fn


def figur_werte_end():
    for label, v in st.pop("fw", []):
        print(f"{TAG} Ducken {label}: {v}")


def fwd_on():
    st["walk"] = True
    st["walk_dir"] = unreal.Vector(1.0, 0.0, 0.0)


if PART == "ducken_fackel_bew":   # Handtest 12.10.: Ducken mit Fackel – im Stand Rückwärts-Schleichen, vorwärts wie Gleiten
    st["walk_min"] = 200   # geduckt 150 cm/s × 1,7 s
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Torch")), (7.5, duck)] + [(8.5 + i * 0.25, figur_werte(f"Stand {i}")) for i in range(4)] +             [(9.6, walk_on)] + [(10.2 + i * 0.25, figur_werte(f"vorwärts {i}")) for i in range(4)] + [(11.3, walk_off), (11.4, figur_werte_end), (11.6, None)]
def fackel_hand(label, need_up=None):
    def fn():
        p = pawn()
        body = p.get_editor_property("mesh")
        fwd = p.get_actor_forward_vector()
        d = body.get_socket_location("hand_r") - body.get_socket_location("pelvis")
        vorn, oben = d.x * fwd.x + d.y * fwd.y, d.z
        ai = body.get_anim_instance()
        print(f"{TAG} Fackel {label}: Hand {vorn:.0f} cm vor, {oben:.0f} cm über dem Becken; Alpha {ai.get_editor_property('AshFackelAlpha')}, "
              f"Schicht Fackel {schicht_ai(body).get_editor_property('AshFackel')}, direkt {schicht_ai(body).get_editor_property('AshPaketDirekt')}, Montage {ai.is_any_montage_playing()}")
        if need_up is not None and (oben < need_up or vorn < 5.0):
            err(f"Fackel {label}: Hand nicht vor dem Körper (vorn {vorn:.0f}, oben {oben:.0f})")
    return fn


if PART == "fackel_bew":   # Handtest 12.10.: Fackel vor sich halten (auch geduckt)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Torch")), (8.8, fackel_hand("Stand", 15.0)), (9.0, walk_on), (10.3, fackel_hand("Gehen", 15.0)),
             (10.4, walk_off), (10.6, duck), (11.8, fackel_hand("geduckt", 0.0)), (12.0, None)]   # Ziehen ~1,2 s + weiches Einblenden des Arms
def yaw_mark(key):
    def fn():
        st[key] = pawn().get_actor_rotation().yaw
    return fn


def lenken_log():
    p = pawn()
    cmc = p.get_movement_component()
    st.setdefault("ll", []).append((round(p.get_actor_rotation().yaw), round(cmc.get_editor_property("rotation_rate").yaw), round(cmc.get_current_acceleration().length()),
                                    cmc.get_editor_property("orient_rotation_to_movement"), cmc.get_editor_property("use_controller_desired_rotation"),
                                    bool(p.get_editor_property("IsAttacking")), round(cmc.get_editor_property("max_walk_speed"))))


def lenken_check():
    print(f"{TAG} Kombo lenken Verlauf (Gier, Drehrate, Beschl., zur Laufrichtung, Controller, greift an, Tempo): {st.pop('ll', [])}")
    st["hold_right"] = False
    d = abs(((pawn().get_actor_rotation().yaw - st["y0"]) + 180.0) % 360.0 - 180.0)
    print(f"{TAG} Kombo lenken: Figur dreht sich während des Angriffs um {d:.0f}° (Eingabe rechts)")
    if d < 30.0:
        err(f"Angriff lässt sich nicht lenken (nur {d:.0f}°)")


if PART == "kombo_lenken_bew":   # Handtest 12.10.: Kombo nicht nur stur geradeaus
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (7.8, yaw_mark("y0")), (8.0, swing), (8.12, swing_release),
             (8.2, lambda: st.update(hold_right=True))] + [(8.25 + i * 0.1, lenken_log) for i in range(7)] + [(9.0, lenken_check), (9.5, None)]
if PART == "ducken_bew":
    STEPS = [(6.0, setup), (7.0, pose), (7.2, duck), (8.5, duck_end), (9.0, None)]
if PART == "haltung_bew":   # Bogen: ESRPG-Arme, Beine aus dem Paket (Review Focus 1)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, hand_on), (8.5, walk_on), (11.5, walk_off), (11.6, hand_off("Bogen gehen")), (12.0, None)]
if PART.startswith("lenken"):
    STEPS = [(6.0, setup), (6.5, lenk_on("kamera")), (10.5, lenk_off), (11.0, lenk_on("a_d")), (14.0, lenk_off), (14.5, None)]


# ---------- Waffen-Halterungen (Plan docs/superpowers/plans/2026-10-13-halterungen.md) ----------
def holster():
    return next((c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshHolster"), None)


def hand_mesh(label):
    # Modell des Hand-Gegenstands merken (erstes StaticMesh-Bauteil mit Modell) – Vergleichswert für die Halterung
    def fn():
        a = pawn().get_editor_property("UsableItemActor")
        ms = [c.get_editor_property("static_mesh") for c in (a.get_components_by_class(unreal.StaticMeshComponent) if a else [])]
        st.setdefault("hm", {})[label] = next((m.get_name() for m in ms if m), None)
        if st["hm"][label] is None:
            err(f"{label}: kein Modell in der Hand ({a.get_class().get_name() if a else 'nichts in der Hand'}, Leiste {slot_rows(pcm()[1].get_editor_property('PlayerHotbar'), 12)})")
    return fn


def slots_sind(label, want):
    # want: je Platz Schlüssel aus hand_mesh, None = leer, "*" = egal
    def fn():
        h = holster()
        if h is None:
            err(f"{label}: kein Bauteil AshHolster an der Figur")
            return
        have = [m.get_name() if m else None for m in (list(h.get_editor_property("SlotMesh")) + [None] * 3)[:3]]
        exp = [None if w is None else "*" if w == "*" else st.get("hm", {}).get(w) for w in want]
        print(f"{TAG} {label}: Plätze {have} erwartet {exp} Wechsel {h.get_editor_property('Wechsel')} Hand {h.get_editor_property('HandKlasse')} Art {h.get_editor_property('HandArt')} ID {h.get_editor_property('HandID')} HM {h.get_editor_property('HandMesh')} IDs {list(h.get_editor_property('SlotID'))} AltNach {h.get_editor_property('AltNach')} AltArt {h.get_editor_property('AltArt')} Sel {pcm()[1].get_editor_property('SelectedHotbarSlot') if False else ''}")
        if any(e != "*" and e != v for e, v in zip(exp, have)):
            err(f"{label}: Plätze {have} statt {exp}")
    return fn


def aus_leiste(item):
    # Gegenstand aus der Schnellleiste zurück ins Inventar
    def fn():
        pc, man = pcm()
        inv, hb = pc.call_method("GetInventoryContainer_BPI"), man.get_editor_property("PlayerHotbar")
        hb_rows = slot_rows(hb, 12)
        if item in hb_rows:
            inv.call_method("TryAddItemFromContainer", (hb, hb_rows.index(item), True))
        if item in slot_rows(hb, 12):
            err(f"{item} nicht aus der Schnellleiste genommen")
    return fn


if PART == "halter_belegung_bew":   # Task 2: Belegung auf dem Server (Hüfte links = zuletzt, bisherige nach rechts, Rücken, Fackel nie, Abgleich)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (7.9, hand_mesh("schwert")), (8.0, reselect("Weapon_Sword")), (9.6, slots_sind("Schwert weg", ["schwert", None, None])),
             (9.7, equip("Tool_StoneHatchet")), (11.1, hand_mesh("beil")), (11.2, reselect("Tool_StoneHatchet")), (12.8, slots_sind("Beil weg (Werkzeug nie am Körper)", ["schwert", None, None])),
             (12.9, equip("Weapon_WoodenSpear")), (14.3, hand_mesh("speer")), (14.4, reselect("Weapon_WoodenSpear")), (16.0, slots_sind("Speer weg", ["schwert", None, "speer"])),
             (16.1, equip("Weapon_Torch")), (17.6, reselect("Weapon_Torch")), (19.2, slots_sind("Fackel weg", ["schwert", None, "speer"])),
             (19.3, aus_leiste("Weapon_Sword")), (20.3, slots_sind("Schwert aus der Leiste", [None, None, "speer"])),
             # Review 13.10.: Waffe IN DER HAND aus der Leiste nehmen, dann wegstecken -> sie kommt nicht an den Körper und schiebt nichts herunter
             (20.4, equip("Weapon_Sword")), (22.0, aus_leiste("Weapon_Sword")), (22.4, reselect("")), (24.0, slots_sind("Schwert in der Hand aus der Leiste", [None, None, "speer"])),
             (24.2, None)]

if PART == "halter_schwerter_bew":   # Schwert-Kapitel 22.10. (Plan 2026-10-21-schwert, Aufgabe 4): je Schwert eigener Hand-Sockel, zuletzt weggestecktes links
    def sockel_ist(label, want):
        def fn():
            a = pawn().get_editor_property("UsableItemActor")
            s = str(a.get_attach_parent_socket_name()) if a else None
            print(f"{TAG} {label}: Hand-Sockel {s}")
            if s != want:
                err(f"{label}: Hand-Sockel {s} statt {want}")
        return fn
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword_Steel")), (7.9, hand_mesh("stahl")), (8.0, sockel_ist("Stahl", "AshGrip_Sword_Steel")),
             (8.1, reselect("Weapon_Sword_Steel")), (9.7, slots_sind("Stahl weg", ["stahl", None, None])),
             (9.8, equip("Weapon_Sword_Wood")), (11.2, hand_mesh("holz")), (11.3, sockel_ist("Holz", "AshGrip_Sword_Wood")),
             (11.4, reselect("Weapon_Sword_Wood")), (13.0, slots_sind("Holz weg (Stahl nach rechts)", ["holz", "stahl", None])),
             (13.1, equip("Weapon_Sword")), (14.5, hand_mesh("eisen")), (14.6, sockel_ist("Eisen", "AshGrip_Sword_Iron")),
             (14.7, reselect("Weapon_Sword")), (16.3, slots_sind("Eisen weg (Holz nach rechts)", ["eisen", "holz", None])),
             (16.4, equip("Weapon_Sword_Legend")), (17.8, hand_mesh("legend")), (17.9, sockel_ist("Ahnenklinge", "AshGrip_Sword_Legend")),
             (18.0, reselect("Weapon_Sword_Legend")), (19.6, slots_sind("Ahnenklinge weg (Eisen nach rechts)", ["legend", "eisen", None])),
             (19.8, None)]

def halter_probe():
    # je Bild: Zieh-Montage, Hand-Gegenstand versteckt?, sichtbare Modelle an den Plätzen (0–2) und Hand-Kopie (3)
    p = pawn()
    h = holster()
    ai = p.get_editor_property("mesh").get_anim_instance()
    a = p.get_editor_property("UsableItemActor")
    rc = a.get_editor_property("root_component") if a else None
    teile = list(h.get_editor_property("Teile")) if h else []
    vis = [(c.get_editor_property("static_mesh").get_name() if c and c.is_visible() and c.get_editor_property("static_mesh") else None) for c in teile] + [None] * 4
    st.setdefault("hp", []).append((round(st["t"] - st.get("ht0", 0), 3), zieh_montage(ai), bool(rc and rc.get_editor_property("hidden_in_game")),
                                   a.get_class().get_name() if a and rc else None, vis[:4], ai.is_any_montage_playing()))


def halter_start(label):
    def fn():
        st["hp"] = []
        st["ht0"] = st["t"]
        st["hl"] = label
    return fn


def halter_auswerten(fn_check):
    def fn():
        hp = st.pop("hp", [])
        print(f"{TAG} {st['hl']}: " + " | ".join(f"{x[0]:.2f} {x[1] and x[1][3:-7]} {'v' if x[2] else 's'} {x[4]}" for x in hp[::3]))
        fn_check(hp, st["hl"])
    return fn


def erste(hp, cond):
    return next((x[0] for x in hp if cond(x)), None)


def chk_ziehen(anim, mesh_key, slot):
    def c(hp, label):
        mesh = st.get("hm", {}).get(mesh_key)
        anims = {x[1] for x in hp if x[1]}
        if anim not in anims:
            err(f"{label}: Zieh-Montage {anim} lief nicht ({anims})")
        sichtbar = erste(hp, lambda x: not x[2] and x[3])
        if sichtbar is None or not 0.25 <= sichtbar <= 0.7:
            err(f"{label}: Waffe erst nach {sichtbar} s in der Hand sichtbar (Griff-Moment ~0,42 s)")
            return
        vor = [x for x in hp if x[0] < sichtbar - 0.05]
        nach = [x for x in hp if x[0] > sichtbar + 0.1]
        if any(x[4][slot] != mesh for x in vor):
            err(f"{label}: vor dem Griff hängt die Waffe nicht an Platz {slot} ({[x[4] for x in vor][:3]})")
        if any(x[4][slot] == mesh for x in nach):
            err(f"{label}: nach dem Griff hängt die Waffe noch an Platz {slot}")
    return c


def chk_weg(anim, mesh_key, slot):
    def c(hp, label):
        mesh = st.get("hm", {}).get(mesh_key)
        anims = {x[1] for x in hp if x[1]}
        if anim not in anims:
            err(f"{label}: Wegsteck-Montage {anim} lief nicht ({anims})")
        an = erste(hp, lambda x: x[4][slot] == mesh)
        if an is None or not 0.4 <= an <= 0.85:
            err(f"{label}: Waffe erst nach {an} s an Platz {slot} (Ablege-Moment ~0,62 s)")
        if not any(x[4][3] == mesh for x in hp if x[0] < 0.3):
            err(f"{label}: Hand-Kopie fehlt beim Wegstecken")
    return c


def chk_wechsel(hp, label):
    anims = [x[1] for x in hp if x[1]]
    if not anims or "Unequip_1H" not in anims[0] or not any("Equip_BH-To-2H" in a for a in anims):
        err(f"{label}: Reihenfolge der Montagen {sorted(set(anims), key=anims.index)}")
    sichtbar = erste(hp, lambda x: not x[2] and x[3] == "BP_AshWoodenSpear_C")
    ende = max((x[0] for x in hp if x[5]), default=None)   # inkl. Ausblenden (aktive Montage zählt das nicht)
    print(f"{TAG} {label}: Speer sichtbar nach {sichtbar} s, Montagen bis {ende} s")
    if sichtbar is None or not 0.45 <= sichtbar <= 0.95:
        err(f"{label}: Speer nach {sichtbar} s sichtbar (erwartet ~0,66 s)")
    if ende is None or not 0.95 <= ende <= 1.45:
        err(f"{label}: Wechsel dauert {ende} s statt ~1,2 s")
    if hp[-1][4][0] != st.get("hm", {}).get("schwert"):
        err(f"{label}: Schwert hängt danach nicht an der linken Hüfte ({hp[-1][4]})")


def chk_montage(anim):
    def c(hp, label):
        anims = {x[1] for x in hp if x[1]}
        if anim not in anims:
            err(f"{label}: Zieh-Montage {anim} lief nicht ({anims})")
        if hp and hp[-1][2]:
            err(f"{label}: Gegenstand am Ende versteckt")
    return c


def chk_ende_sichtbar(klasse):
    def c(hp, label):
        last = hp[-1] if hp else None
        if not last or last[2] or last[3] != klasse:
            err(f"{label}: am Ende nicht {klasse} sichtbar in der Hand ({last})")
    return c


def probes(t0, dauer):
    return [(t0 + i / 30.0, halter_probe) for i in range(int(dauer * 30))]


if PART == "halter_ziehen_bew":   # Task 3: Wegstecken mit Hand-Kopie, Ziehen von der Hüfte im Griff-Moment; geduckt
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, hand_mesh("schwert")),
             (8.1, halter_start("Wegstecken")), (8.1, reselect("Weapon_Sword"))] + probes(8.1, 1.6) + [(9.75, halter_auswerten(chk_weg("AS_Unequip_1H-To-BH_Seq_MH", "schwert", 0))),
             (9.8, halter_start("Ziehen")), (9.8, reselect("Weapon_Sword"))] + probes(9.8, 1.6) + [(11.45, halter_auswerten(chk_ziehen("AS_Equip_BH-To-1H_Seq_MH", "schwert", 0))),
             (11.5, reselect("Weapon_Sword")), (13.0, duck), (13.8, halter_start("Ziehen geduckt")), (13.8, reselect("Weapon_Sword"))] + probes(13.8, 1.6) + \
            [(15.45, halter_auswerten(chk_ziehen("AS_Equip_Crouch_BH-To-1H_Seq_MH", "schwert", 0))), (15.6, None)]
    STEPS.sort(key=lambda x: x[0])
if PART == "halter_wechsel_bew":   # Task 3: Schwert -> Speer: wegstecken, dann ziehen, flott (~1,2 s)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_WoodenSpear")), (8.0, reselect("Weapon_WoodenSpear")), (9.6, equip("Weapon_Sword")), (11.2, hand_mesh("schwert")),
             (11.3, halter_start("Schwert->Speer")), (11.3, reselect("Weapon_WoodenSpear"))] + probes(11.3, 1.9) + [(13.25, halter_auswerten(chk_wechsel)), (13.4, None)]
    STEPS.sort(key=lambda x: x[0])
# ---- Werkzeuge Task 6: Beil/Spitzhacke greifen zur Hüfte (Halterungs-Art 3 wie die Fackel: Bewegung, nie am Körper), Messer ohne
#      Bewegung; Trage-Haltung = Paket-Einhand-Satz (AshHaltung 1)
def wz_haltung_einhand(label):
    def fn():
        h = schicht_ai(pawn().get_editor_property("mesh")).get_editor_property("AshHaltung")
        print(f"{TAG} Werkzeug Trage-Haltung {label}: AshHaltung {h}")
        if h != 1:
            err(f"{label}: Trage-Haltung {h} statt 1 (Paket-Einhand)")
    return fn


def chk_keine_montage():
    def c(hp, label):
        anims = {x[1] for x in hp if x[1]}
        if anims:
            err(f"{label}: Zieh-Montage {anims}, erwartet keine")
    return c


if PART == "werkzeug_ziehen_bew":
    STEPS = [(6.0, setup), (6.2, halter_start("Beil greifen")), (6.2, equip("Tool_StoneHatchet"))] + probes(6.2, 1.5) + \
            [(7.75, halter_auswerten(chk_montage("AS_Equip_BH-To-1H_Seq_MH"))), (8.0, wz_haltung_einhand("Beil")),
             (8.2, halter_start("Beil weglegen")), (8.2, reselect("Tool_StoneHatchet"))] + probes(8.2, 1.5) + \
            [(9.75, halter_auswerten(chk_montage("AS_Unequip_1H-To-BH_Seq_MH"))),
             (10.0, halter_start("Messer")), (10.0, equip("Ash_Knife"))] + probes(10.0, 1.5) + \
            [(11.55, halter_auswerten(chk_keine_montage())), (11.8, wz_haltung_einhand("Messer")), (12.0, None)]
    STEPS.sort(key=lambda x: x[0])
# ---- Werkzeuge Task 7: Häuten per E (Messer nur im Inventar), Messer in der Hand während des Häutens, Abbruch durch Bewegen, geduckt
def h_kadaver(label):
    return wz_ziel(label)


def h_e(label):
    def fn():
        pc = unreal.GameplayStatics.get_player_controller(world(), 0)
        h_kadaver(label).call_method("TryInteract_BPI", (True, pc))
    return fn


def h_messer_geben():
    next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater").call_method("DebugGiveItem", ("Ash_Knife", 1))


def h_messer_sichtbar():
    # festes Bauteil AshHaeutenMesser der Figur: beim Häuten mit Messer-Modell an der rechten Hand sichtbar
    c = next((c for c in pawn().get_components_by_class(unreal.StaticMeshComponent) if c.get_name().startswith("AshHaeutenMesser")), None)
    m = c.get_editor_property("static_mesh") if c else None
    return bool(c and c.is_visible() and m and "Knife" in m.get_name())


def h_stand(key, label):
    def fn():
        k = h_kadaver(label)
        st.setdefault("hst", {})[key] = ((anim_log() or "-").split("@")[0], bool(k.get_editor_property("LootFilled")), h_messer_sichtbar())
    return fn


def h_end():
    h = st["hst"]
    print(f"{TAG} Häuten {h}")
    erw = {"ohne": ("Haeuten", False, False, False), "laeuft": ("A_Ash_Tool_Skinning", True, False, True), "fertig": (None, True, True, False),
           "abbruch_laeuft": ("A_Ash_Tool_Skinning", True, False, True), "abbruch": (None, True, False, False),
           "geduckt": ("A_Ash_Tool_Skinning_Crouch", True, False, True)}
    for k, (anim, soll, beute, messer) in erw.items():
        a, filled, sicht = h[k]
        if anim is not None and ((anim in a) != soll):
            err(f"Häuten {k}: Animation {a}")
        if anim is None and "Haeuten" in a:
            err(f"Häuten {k}: läuft noch ({a})")
        if filled != beute:
            err(f"Häuten {k}: Beute {'da' if filled else 'fehlt'}")
        if sicht != messer:
            err(f"Häuten {k}: Messer {'sichtbar' if sicht else 'nicht sichtbar'}")


def h_end2():
    h = st["hst"]
    print(f"{TAG} Häuten Befunde 3/4 {h['haengend']} {h['treffer']}")
    if "Haeuten" not in h["haengend"][0]:
        err(f"hängendes Häuten-Flag blockiert den Kadaver ({h['haengend']})")
    if h["treffer"][1]:
        err("Treffer-Reaktion beim Häuten: trotzdem Beute")
    if h["treffer"][2]:
        err("Treffer-Reaktion beim Häuten: Messer noch sichtbar")
    print(f"{TAG} Häuten Befund 4 {h['wieder']} {h['tot']}")
    if "Haeuten" not in h["wieder"][0]:
        err(f"nach Abbruch lässt sich nicht neu häuten ({h['wieder']})")
    if h["tot"][1]:
        err("beim Häuten gestorben: trotzdem Beute")


if PART == "haeuten_bew":
    # Ash_Test_Kadaver: erst ohne Messer (nichts), dann Messer ins Inventar (Hand leer) -> Häuten, zweiter E-Druck mittendrin wird abgewiesen,
    # Beute erst am Ende; BP_AshCarcass: Abbruch durch Loslaufen (keine Beute); BP_AshCarcass2: geduckt
    STEPS = [(6.0, setup), (7.0, wz_vor("Ash_Test_Kadaver", 100.0)), (7.5, h_e("Ash_Test_Kadaver")), (8.0, h_stand("ohne", "Ash_Test_Kadaver")),
             (8.2, h_messer_geben), (8.5, h_e("Ash_Test_Kadaver")), (9.0, h_stand("laeuft", "Ash_Test_Kadaver")), (9.5, h_e("Ash_Test_Kadaver")),
             (12.5, h_stand("fertig", "Ash_Test_Kadaver")),
             (13.0, wz_vor("BP_AshCarcass", 100.0)), (14.0, h_e("BP_AshCarcass")), (14.5, h_stand("abbruch_laeuft", "BP_AshCarcass")), (14.6, walk_on),
             (15.4, lambda: st.update(walk=False)), (15.8, h_stand("abbruch", "BP_AshCarcass")),
             (16.5, wz_vor("BP_AshCarcass2", 100.0)), (17.3, duck), (18.0, h_e("BP_AshCarcass2")), (18.6, h_stand("geduckt", "BP_AshCarcass2")),
             (21.5, lambda: pawn().un_crouch(False)), (21.6, h_end),
             # Gesamtprüfung Befund 4: Flag hängt (Häuter verschwunden) -> neuer Häuter darf; Befund 3: Treffer-Reaktion (andere Montage) bricht ab
             (22.0, wz_vor("BP_AshCarcass", 100.0)),
             (22.8, h_e("BP_AshCarcass")), (23.3, h_stand("haengend", "BP_AshCarcass")), (23.5, wz_zeile("Attack_Common_A1")),
             (27.0, h_stand("treffer", "BP_AshCarcass")),
             (27.5, h_e("BP_AshCarcass")), (28.0, h_stand("wieder", "BP_AshCarcass")), (28.3, lambda: pawn().call_method("ChangeHealth", (-1000.0, False, None))),
             (31.5, h_stand("tot", "BP_AshCarcass")), (31.7, h_end2), (31.9, None)]
if PART == "halter_werkzeug_bew":   # Task 3: Schwert (Hüfte; Werkzeuge seit 15.10. nie am Körper) und Bogen (Rücken) bekommen die Zieh-Bewegung
    STEPS = [(6.0, setup), (6.2, halter_start("Schwert ziehen")), (6.2, equip("Weapon_Sword"))] + probes(6.2, 1.5) + [(7.75, halter_auswerten(chk_montage("AS_Equip_BH-To-1H_Seq_MH"))),
             (7.8, reselect("Weapon_Sword")), (9.4, halter_start("Bogen ziehen")), (9.4, equip("Weapon_Bow"))] + probes(9.4, 1.5) + \
            [(10.95, halter_auswerten(chk_montage("A_Ash_BowMove_IP_Equip_Quick"))), (11.1, None)]   # Archer 18.10.: Equip_Quick statt TakeUp
    STEPS.sort(key=lambda x: x[0])
if PART == "halter_doppelt_bew":   # Review Focus: Wechsel während eines Wechsels; Rolle mitten im Ziehen -> Waffe am Ende sichtbar
    STEPS = [(6.0, setup), (6.2, equip("Weapon_WoodenSpear")), (6.3, equip("Weapon_Torch")), (6.5, equip("Weapon_Sword")), (8.0, halter_start("schnell hintereinander")),
             (8.0, reselect("Weapon_WoodenSpear")), (8.3, reselect("Weapon_Torch"))] + probes(8.0, 2.6) + [(10.65, halter_auswerten(chk_ende_sichtbar("BP_AshTorch_C"))),
             (10.7, reselect("Weapon_Torch")), (12.3, halter_start("Rolle beim Ziehen")), (12.3, reselect("Weapon_Sword")), (12.5, roll)] + probes(12.3, 2.4) + \
            [(14.75, halter_auswerten(chk_ende_sichtbar("BP_AshSword_C"))), (14.9, None)]
    STEPS.sort(key=lambda x: x[0])

def ik_probe(slot):
    # Abstand rechte Hand -> gedachte Hand des Platzes (Becken × SlotPose) und IK-Alpha im ABP
    def fn():
        p = pawn()
        m = p.get_editor_property("mesh")
        ziel = m.get_socket_location(["AshHalter_HuefteL", "AshHalter_HuefteR"][slot])   # 13.10.: Sockel statt berechneter Pose
        st.setdefault("ik", []).append((round(st["t"] - st.get("ht0", 0), 3), round((m.get_socket_location("hand_r") - ziel).length(), 1),
                                       round(m.get_anim_instance().get_editor_property("AshIKAlpha"), 2)))
    return fn


def ik_end(label):
    def fn():
        ik = st.pop("ik", [])
        win = [x for x in ik if 0.25 <= x[0] <= 0.6]
        dmin = min((x[1] for x in win), default=999)
        print(f"{TAG} {label}: Hand–Halterung min {dmin} cm, Alpha max {max((x[2] for x in ik), default=0)} | " + " ".join(f"{x[0]:.2f}:{x[1]:.0f}/{x[2]}" for x in ik[::4]))
        if dmin > 15:
            err(f"{label}: Hand {dmin} cm von der Halterung im Griff-Moment (höchstens 15)")
    return fn


def halter_bild(label, yaw):
    # Kontrollbild der Halterungen: Kamera um die Figur drehen (Steuer-Drehung), Bild Saved/Screenshots/WindowsEditor/
    def fn():
        pc = pawn().get_controller()
        y = pawn().get_actor_rotation().yaw + yaw
        pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-10.0, yaw=y))
        st["bild_label"] = label
    return fn


def halter_schuss():
    unreal.SystemLibrary.execute_console_command(world(), "HighResShot 1280x720")
    print(f"{TAG} Bild {st.get('bild_label')}")


if PART == "halter_bild_bew":   # 13.10.: wie hängen Schwert/Beil (Hüfte) und Speer/Bogen (Rücken) – Kontrollbilder
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, reselect("Weapon_Sword")), (9.6, equip("Weapon_Sword_Gut")), (11.1, reselect("Weapon_Sword_Gut")),
             (12.7, equip("Weapon_WoodenSpear")), (14.2, reselect("Weapon_WoodenSpear")),
             (15.8, halter_bild("hinten", 0.0)), (16.4, halter_schuss), (16.8, halter_bild("links", 90.0)), (17.4, halter_schuss),
             (17.8, halter_bild("vorn", 180.0)), (18.4, halter_schuss), (18.8, halter_bild("rechts", -90.0)), (19.4, halter_schuss),
             (19.8, equip("Weapon_Bow")), (21.3, reselect("Weapon_Bow")), (22.9, halter_bild("bogen hinten", 0.0)), (23.5, halter_schuss),
             (23.9, halter_bild("bogen links", 90.0)), (24.5, halter_schuss), (25.0, None)]
def halter_drei():
    # alle drei Plätze belegen: Schwert (wandert nach rechts), gutes Schwert (links; Werkzeuge seit 15.10. nie am Körper), Speer (Rücken)
    return [(6.5, equip("Weapon_Sword")), (8.0, reselect("Weapon_Sword")), (9.6, equip("Weapon_Sword_Gut")), (11.1, reselect("Weapon_Sword_Gut")),
            (12.7, equip("Weapon_WoodenSpear")), (14.2, reselect("Weapon_WoodenSpear"))]


def bilder(t, name):
    # Seite (links), hinten, Seite (rechts) – je Haltung
    return [(t, halter_bild(f"{name} links", 90.0)), (t + 0.4, halter_schuss), (t + 0.5, halter_bild(f"{name} hinten", 0.0)), (t + 0.9, halter_schuss),
            (t + 1.0, halter_bild(f"{name} rechts", -90.0)), (t + 1.4, halter_schuss)]


def nah_bild(label, yaw_off, dist=150.0, hoehe=0.0, ziel="pelvis"):
    # Nahaufnahme: Kamera „_Halter_Cam“ (CameraActor, per bewegung_setup.py halter_kamera_setzen in die Editor-Karte gestellt, nicht
    # gespeichert) um die Figur stellen, Spielansicht kurz auf sie umschalten (gleiche Belichtung wie im Spiel), HighResShot
    def fn():
        import math
        w = world()
        cam = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor) if a.get_actor_label() == "_Halter_Cam"), None)
        if cam is None:
            err("Nahaufnahme: _Halter_Cam fehlt (bewegung_setup.py halter_kamera_setzen)")
            return
        p = pawn()
        z = p.get_editor_property("mesh").get_socket_location(ziel) + unreal.Vector(0, 0, hoehe)
        y = math.radians(p.get_actor_rotation().yaw + yaw_off)
        pos = z + unreal.Vector(math.cos(y) * dist, math.sin(y) * dist, 30.0)
        v = z - pos
        cam.set_actor_location_and_rotation(pos, unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x))), False, False)
        p.get_controller().set_view_target_with_blend(cam, 0.0)
        st["nah_label"] = label
    return fn


def nah_schuss():
    unreal.SystemLibrary.execute_console_command(world(), "HighResShot 1280x960")
    print(f"{TAG} Nahbild {st.get('nah_label')}")


def nah_zurueck():
    p = pawn()
    p.get_controller().set_view_target_with_blend(p, 0.0)


def nah_runde(t, name, ziel="pelvis"):
    # vier Seiten: links (90), hinten (180), rechts (-90), vorn (0); je Bild 0,5 s Zeit für Belichtung und Aufnahme
    out = []
    for k, (seite, yaw) in enumerate((("links", 90.0), ("hinten", 180.0), ("rechts", -90.0), ("vorn", 0.0))):
        out += [(t + k * 0.7, nah_bild(f"{name}_{seite}", yaw, ziel=ziel)), (t + k * 0.7 + 0.5, nah_schuss)]
    return out + [(t + 2.9, nah_zurueck)]


if PART == "halter_nah_bew":   # Nahaufnahmen zum Einstellen: Schwert R + Steinbeil L + Speer Rücken; dann Bogen Rücken; geduckt
    STEPS = [(6.0, setup)] + halter_drei() + nah_runde(15.8, "stehen") + [(17.0, equip("Weapon_Bow")), (18.5, reselect("Weapon_Bow"))] + \
            nah_runde(20.1, "bogen", "spine_03") + [(21.3, duck)] + nah_runde(22.8, "geduckt") + [(24.0, None)]
    STEPS.sort(key=lambda x: x[0])
def serie_schuss(name, k):
    # Bild k einer Zieh-Serie + Montage-Zeit (welches Bild zu welchem Moment der Animation gehört)
    def fn():
        mesh = pawn().get_editor_property("mesh")
        ai = mesh.get_anim_instance()
        m = ai.get_current_active_montage() if ai else None
        print(f"{TAG} Serie {name} {k:02d}: {zieh_montage(ai)} t={ai.montage_get_position(m) if m else -1:.2f} Zeitlupe {unreal.GameplayStatics.get_global_time_dilation(world()):.2f}")
        unreal.SystemLibrary.execute_console_command(world(), "HighResShot 960x720")
    return fn


def zieh_serie(t, name, item, n=18, takt=0.06, yaw=45.0):
    # Zeitlupe 0,25 (die Prüf-Uhr läuft in Spielzeit mit): alle 0,06 s Spielzeit ein Bild = alle 0,24 s echt; Kamera schräg vorn links (Schwert an der linken Hüfte, rechte Hand greift quer)
    # slomo ist ein Schummel-Befehl: nur über den Spieler-Controller (ohne ihn und mit set_global_time_dilation lief die Montage in Echtzeit)
    slomo = lambda f: (lambda: unreal.SystemLibrary.execute_console_command(world(), f"slomo {f}", unreal.GameplayStatics.get_player_controller(world(), 0)))
    return [(t, nah_bild(name, yaw, dist=190.0, hoehe=20.0)), (t + 0.3, slomo(0.25)), (t + 0.4, reselect(item))] + \
           [(t + 0.4 + k * takt, serie_schuss(name, k)) for k in range(n)] + [(t + 0.5 + n * takt, slomo(1.0))]


if PART == "zieh_serie_bogen_bew":   # Bogen Task 7: Ziehen/Wegstecken vom Rücken (TakeUp/HideUp), Kamera schräg hinten rechts
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, reselect("Weapon_Bow"))] + zieh_serie(10.0, "bogen_ziehen", "Weapon_Bow", n=24, yaw=140.0) +             zieh_serie(16.0, "bogen_wegstecken", "Weapon_Bow", n=30, yaw=140.0) + [(22.0, nah_zurueck), (22.5, None)]
    STEPS.sort(key=lambda x: x[0])
if PART == "zieh_serie_bew":   # Schritt 2 Halterungen: Ziehen und Wegstecken des Schwerts (linke Hüfte) als Bildserie
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, reselect("Weapon_Sword"))] + zieh_serie(10.0, "ziehen", "Weapon_Sword") + \
            zieh_serie(16.0, "wegstecken", "Weapon_Sword") + [(22.0, nah_zurueck), (22.5, None)]
    STEPS.sort(key=lambda x: x[0])
# ---- Schwert Teil 2, Überarbeitung (S7even 23.10.: „das passt alles noch nicht so“): Bildserien von Haltung, Ziehen, Kombo, schwerem Schlag,
# Block und Konter mit Schwert (Zeitlupe 0,25, Nahkamera _Halter_Cam – vorher bewegung_setup.py halter_kamera_setzen; Bilder Saved/Screenshots)
def slomo_f(f):
    return lambda: unreal.SystemLibrary.execute_console_command(world(), f"slomo {f}", unreal.GameplayStatics.get_player_controller(world(), 0))


def aktion_serie(t, name, aktionen, n=24, takt=0.06, yaw=90.0, dist=280.0, hoehe=30.0):
    # aktionen: [(Versatz in Spielzeit, fn)] ab Serienbeginn; Kamera seitlich (yaw 90 = links der Figur)
    out = [(t, nah_bild(name, yaw, dist=dist, hoehe=hoehe)), (t + 0.3, slomo_f(0.25))]
    out += [(t + 0.4 + dt, fn) for dt, fn in aktionen]
    out += [(t + 0.4 + k * takt, serie_schuss(name, k)) for k in range(n)] + [(t + 0.5 + n * takt, slomo_f(1.0))]
    return out


def stand_bilder(t, name):
    return [(t, nah_bild(f"{name}_links", 90.0, dist=260.0, hoehe=30.0)), (t + 0.5, nah_schuss),
            (t + 0.7, nah_bild(f"{name}_vorn", 0.0, dist=260.0, hoehe=30.0)), (t + 1.2, nah_schuss)]


if PART == "schwert_serie_bew":
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, reselect("Weapon_Sword"))] + stand_bilder(9.0, "stand_weggesteckt") +             zieh_serie(11.0, "ziehen", "Weapon_Sword", n=30, yaw=60.0) + stand_bilder(15.0, "stand_gezogen") +             [(16.8, k_vor_puppe)] + aktion_serie(17.0, "kombo", [(0.0, k_ruf("Leicht")), (0.5, k_ruf("Leicht")), (1.4, k_ruf("Leicht"))], n=48) +             [(21.3, k_vor_puppe)] + aktion_serie(21.5, "schwer", [(0.0, k_ruf("Schwer"))], n=40) +             [(25.0, k_vor_puppe)] + aktion_serie(25.2, "block", [(0.0, k_block(True)), (1.0, k_block(False))], n=24) +             [(28.0, k_vor_puppe)] + aktion_serie(28.2, "konter", [(0.0, k_block(True)), (0.06, k_treffer), (0.15, k_ruf("Leicht")), (0.6, k_block(False))], n=36) +             zieh_serie(32.0, "wegstecken", "Weapon_Sword", n=30, yaw=60.0) + [(36.0, nah_zurueck), (36.5, None)]
    STEPS.sort(key=lambda x: x[0])
def at_bild_satz(t, s):
    # Satz s (vom vorigen aus einen weiter): Stand-Bild schräg von vorn rechts, dann leichter Hieb, Bild mitten im Hieb
    # auf der freien Wiese der Test-Ecke (neben dem Tor), Blick nach Norden, Kamera seitlich links
    platz = lambda: pawn().set_actor_location_and_rotation(unreal.Vector(4500, 2300, 120), unreal.Rotator(0, 0, 0), False, True)
    out = [(t, at_wechsel(1 if s else 0)), (t + 0.05, platz), (t + 0.3, nah_bild(f"S{s + 1:02d}_stand", 90.0, dist=230.0, hoehe=40.0)), (t + 0.8, nah_schuss),
           (t + 1.0, k_ruf("Leicht")), (t + 1.33, nah_schuss), (t + 1.5, nah_zurueck)]
    return out


if PART == "animtest_bild_bew":   # je Satz ein Stand- und ein Hieb-Bild (Griff, Haltung, Umrechnung); Kamera _Halter_Cam (bewegung_setup.py halter_kamera_setzen)
    STEPS = [(6.0, setup), (6.2, lambda: s_gegner_weg()), (6.5, equip("Weapon_Sword"))]
    for s_ in range(18):
        STEPS += at_bild_satz(9.0 + s_ * 2.4, s_)
    STEPS += [(9.0 + 18 * 2.4 + 0.5, None)]


AT_NUR = [int(x) - 1 for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else list(range(19))   # optional: nur diese Sätze (1-basiert); 25.10.: Satz 19 = PS
if PART == "animtest_alle_bew":   # S7even 24.10.: „Beine und Oberkörper bewegen sich anders“ – alle 18 Sätze: Stehen und Laufen gegen den Clip, Laufbilder
    STEPS = [(6.0, setup), (6.2, lambda: s_gegner_weg()), (6.5, equip("Weapon_Sword"))]
    for i, s_ in enumerate(AT_NUR):
        STEPS += at_lauf_satz(9.0 + i * 4.8, s_)
    STEPS += [(9.0 + len(AT_NUR) * 4.8 + 0.5, None)]
    STEPS.sort(key=lambda x: x[0])


# ---- Griff der 9CG-Clips in der echten Figur (24.10., S7even: „repariere den Griff von Sprint und Block“): Kurve AshGriff9CG in Sprint/Block,
# AC_AshKampf.GriffKurve versetzt das Schwert (schwert_kampf.py griffkurve, add_kampf.mjs griff9cg). Erwartet: Joggen 0, Sprint/Block voll
# (Eisenschwert 10,7 cm, seit dem PS-Griff 25.10. 8,4 cm), Übergang weich (Zwischenwerte statt Sprung).
def g9_messen(label, soll=None):
    def fn():
        p = pawn()
        w = [a for a in p.get_attached_actors() if str(a.get_attach_parent_socket_name()).startswith("AshGrip_Sword")]
        d = w[0].get_editor_property("root_component").get_editor_property("relative_location").length() if w else -1.0
        k = p.get_editor_property("mesh").get_anim_instance().get_curve_value("AshGriff9CG")
        st.setdefault("g9", []).append(d)
        print(f"{TAG} Griff {label}: Kurve {k:.2f}, Versatz {d:.1f} cm, Tempo {p.get_velocity().length():.0f}")
        if soll is not None and abs(d - soll) > 1.0:
            err(f"Griff {label}: Versatz {d:.1f} cm statt {soll}")
    return fn


def g9_platz():
    p = pawn()
    p.set_actor_location_and_rotation(unreal.Vector(4500, 1500, 120), unreal.Rotator(0, 0, 90), False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(0, 0, 90))


def g9_hand(label):
    # Schwert nach dem Sprint noch in der Hand? (24.10.: es schien weg – die Prüfung lief bis ins Tor der Test-Ecke bei y 27,5 m, das die
    # Karte neu lädt; deshalb jetzt kürzer laufen und die Figur-Klasse mitprüfen)
    def fn():
        p = pawn()
        w = [str(a.get_attach_parent_socket_name()) for a in p.get_attached_actors() if str(a.get_attach_parent_socket_name()).startswith("AshGrip_Sword")]
        print(f"{TAG} Griff {label}: Figur {p.get_class().get_name()} bei y {p.get_actor_location().y:.0f}, Schwert in der Hand {w}, "
              f"Haltung {str(p.get_editor_property('Stance')).split('.')[-1]}")
        if p.get_class().get_name() != "BP_AshPlayerCharacter_C" or not w:
            err(f"Griff {label}: Schwert nicht mehr in der Hand ({p.get_class().get_name()})")
    return fn


if PART == "schwert_griff_bew":   # erst Block, dann Sprint; Laufweg endet vor dem Tor der Test-Ecke (y 27,5 m)
    STEPS = [(6.0, setup), (6.2, lambda: s_gegner_weg()), (6.5, equip("Weapon_Sword")), (9.0, g9_platz), (9.5, g9_messen("Stehen", 0.0)),
             (9.6, k_block(True))] + [(9.65 + i * 0.05, g9_messen(f"Block an {i * 0.05:.2f} s")) for i in range(6)] +             [(10.3, g9_messen("Block", 8.4)), (10.35, nah_bild("griff9_block", 90.0, dist=260.0, hoehe=30.0)), (10.8, nah_schuss),
             (11.0, nah_zurueck), (11.1, k_block(False)), (11.8, g9_messen("Block aus", 0.0)),
             (12.0, g9_platz), (12.1, walk_on), (12.6, g9_messen("Joggen", 0.0)), (12.7, lambda: pawn().call_method("SetShouldSprint_BPI", (True,))),
             (12.72, lambda: st.update(walk=False, sprint=True))] +             [(12.75 + i * 0.05, g9_messen(f"Übergang {i * 0.05:.2f} s")) for i in range(10)] +             [(13.3, g9_messen("Sprint", 8.4)), (13.32, slomo_f(0.25)), (13.35, nah_bild("griff9_sprint", 90.0, dist=280.0, hoehe=30.0)),
             (13.355, serie_schuss("griff9_sprint", 0)), (13.4, slomo_f(1.0)), (13.45, lambda: pawn().call_method("SetShouldSprint_BPI", (False,))),
             # 25.10.: Sprint 0,2 s kürzer – mit der PS-Steuerung (Bremsen 1000, Bremsreibung 0) rollt die Figur ~2,8 m aus und lief ins Tor (y 27,5 m)
             (13.47, lambda: st.update(sprint=False)), (13.5, nah_zurueck)] +             [(13.8 + i * 0.4, g9_hand(f"nach Sprint {i * 0.4:.1f} s")) for i in range(4)] + [(15.5, g9_messen("Stehen nach Sprint", 0.0)), (15.7, None)]


# ---- Steh-Bild mit Schwert (24.10., S7even: „die idle sieht aus als hat der typ einen riesen bauch“): seitlich und schräg vorn, für vorher/nachher
def profil_bild(label, dist=190.0, seite=1.0):
    # echtes Profil: Kamera senkrecht zur Linie der Hüftgelenke (rechte Körperseite bei seite=1), Höhe Bauch (spine_02)
    def fn():
        import math
        w = world()
        cam = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor) if a.get_actor_label() == "_Halter_Cam"), None)
        m = pawn().get_editor_property("mesh")
        quer = m.get_socket_location("thigh_r") - m.get_socket_location("thigh_l")
        quer = unreal.Vector(quer.x, quer.y, 0.0)
        quer = quer * (seite / max(quer.length(), 1e-3))
        z = m.get_socket_location("spine_02")
        pos = z + quer * dist
        v = z - pos
        cam.set_actor_location_and_rotation(pos, unreal.Rotator(roll=0, pitch=0, yaw=math.degrees(math.atan2(v.y, v.x))), False, False)
        pawn().get_controller().set_view_target_with_blend(cam, 0.0)
        st["nah_label"] = label
    return fn


if PART in ("schwert_stand_bild_bew", "stand_ohne_bild_bew"):   # stand_ohne: dieselben Bilder ohne Waffe (GASP-Stehen, Vergleich)
    STEPS = [(6.0, setup), (6.2, lambda: s_gegner_weg()), (6.5, equip("Weapon_Sword") if PART == "schwert_stand_bild_bew" else unequip), (9.0, g9_platz),
             (9.6, nah_schuss),   # Spielkamera (wie S7evens Bild)
             (10.0, profil_bild("stand_profil_rechts")), (10.5, nah_schuss),
             (10.7, profil_bild("stand_profil_links", seite=-1.0)), (11.2, nah_schuss), (11.4, nah_zurueck), (11.6, None)]


if PART == "animtest_stand_bild_bew":   # 24.10. Steh-Clips aufgerichtet: Profilbilder der Sätze (Argument z. B. 1,6,8,10)
    STEPS = [(6.0, setup), (6.2, lambda: s_gegner_weg()), (6.5, equip("Weapon_Sword"))]
    for i, s_ in enumerate(AT_NUR):
        t = 9.0 + i * 2.2
        STEPS += [(t, (lambda z: lambda: pawn().call_method("SatzWechsel", (z - pawn().get_editor_property("Satz"),)))(s_)), (t + 0.05, g9_platz),
                  (t + 0.9, profil_bild(f"S{s_ + 1:02d}_rechts")), (t + 1.3, nah_schuss), (t + 1.4, profil_bild(f"S{s_ + 1:02d}_links", seite=-1.0)),
                  (t + 1.8, nah_schuss), (t + 2.0, nah_zurueck)]
    STEPS += [(9.0 + len(AT_NUR) * 2.2 + 0.3, None)]


# ---- Schwert-Kampfbewegung (S7even 23.10.: „9CG-Kampfbewegung für die Beine“): mit gezogenem Schwert BS_Ash_Sword_Combat im Stand,
# vorwärts und seitwärts im Block (AshSchwertBeine, AshGASP wahr, AshGASPOben 0); ohne Schwert aus. Bildserien seitlich (Saved/Screenshots)
def s_beine(label, soll, richtung=None):
    def fn():
        ai = pawn().get_editor_property("mesh").get_anim_instance()
        w = {k: ai.get_editor_property(k) for k in ("AshSchwertBeine", "AshGASP", "AshGASPOben", "Direction(Degree)", "GroundSpeed(Length)")}
        pw = pawn()
        print(f"{TAG} Schwert-Beine {label}: " + ", ".join(f"{k} {round(v) if isinstance(v, float) else v}" for k, v in w.items()) +
              f", Tempo {pw.get_velocity().length():.0f} (höchstens {pw.get_movement_component().get_editor_property('max_walk_speed'):.0f}), Montage {ai.get_current_active_montage().get_name() if ai.get_current_active_montage() else None}, "
              f"Beschleunigung {pw.get_movement_component().get_current_acceleration().length():.0f}, Modus {str(pw.get_movement_component().get_editor_property('movement_mode')).split('.')[-1]}, "
              f"Root Motion {pw.is_playing_root_motion()}, Montage-Inhalt {[str(s.get_editor_property('slot_name')) for s in ai.get_current_active_montage().get_editor_property('slot_anim_tracks')] if ai.get_current_active_montage() else None}")
        if w["AshSchwertBeine"] != soll:
            err(f"Schwert-Beine {label}: AshSchwertBeine {w['AshSchwertBeine']} statt {soll}")
        if soll and (not w["AshGASP"] or w["AshGASPOben"] > 0.01):
            err(f"Schwert-Beine {label}: GASP-Zweig {w['AshGASP']}, Oberkörper-Anteil {w['AshGASPOben']} (soll wahr / 0)")
        if richtung is not None and abs((w["Direction(Degree)"] - richtung + 540.0) % 360.0 - 180.0) > 30.0:
            err(f"Schwert-Beine {label}: Richtung {w['Direction(Degree)']:.0f}° statt ~{richtung}°")
    return fn


def s_halt():
    st["walk"] = False
    st["sprint"] = False
    st["hold_right"] = False


def s_gegner_weg():
    # Nahkampf-Banditen laufen im Testgelände während des Ausrüstens heran und stellen sich in den Weg (23.10.: Tempo 0 mit Schwert)
    n = 0
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Character):
        if "Enemy" in a.get_class().get_name():
            a.destroy_actor()
            n += 1
    st["s_start"] = pawn().get_actor_location()
    print(f"{TAG} Gegner entfernt: {n}")


def s_zurueck():
    # zurück an den Startpunkt: der freie Weg vorwärts endete 23.10. mittags in einem Teich (Schwimmen schaltet den Schwert-Satz ab)
    pawn().set_actor_location(st["s_start"], False, True)


def lauf_serie(t, name, n=24, takt=0.06, yaw=90.0):
    # wie aktion_serie, aber die Nahkamera folgt der laufenden Figur (vor jedem Bild neu gestellt)
    out = [(t, slomo_f(0.25))]
    for k in range(n):
        out += [(t + 0.1 + k * takt, nah_bild(name, yaw, dist=300.0, hoehe=30.0)), (t + 0.1 + k * takt + 0.005, serie_schuss(name, k))]
    return out + [(t + 0.2 + n * takt, slomo_f(1.0))]


if PART == "schwert_sprint_bew":   # 24.10.: Sprint mit Schwert = 9CG schnelles Kampf-Laufen im Schwert-Satz (kurz, vor dem Teich)
    STEPS = [(6.0, setup), (6.2, s_gegner_weg), (6.5, equip("Weapon_Sword")), (9.6, sprint_on), (10.3, s_beine("Sprint", True, 0.0)),
             (10.35, lambda: pawn().call_method("SetShouldSprint_BPI", (False,))), (10.4, s_halt), (10.6, None)]
if PART == "schwert_lauf_bew":
    STEPS = [(6.0, setup), (6.2, s_gegner_weg), (6.5, equip("Weapon_Sword")), (9.6, s_beine("Stand gezogen", True)),
             (9.8, frei_on), (10.8, s_beine("vorwärts", True, 0.0))] + lauf_serie(11.0, "lauf_vor", n=24, yaw=90.0) + \
            [(13.0, s_halt), (13.2, s_zurueck), (13.6, k_block(True)), (13.8, lambda: seit_frei()), (14.8, s_beine("seitwärts im Block", True, 90.0))] + \
            lauf_serie(15.0, "lauf_seit", n=24, yaw=180.0) + [(17.0, s_halt), (17.2, k_block(False)), (17.5, nah_zurueck),
            (17.6, reselect("Weapon_Sword")), (19.5, s_beine("weggesteckt", False)), (19.7, None)]
    STEPS.sort(key=lambda x: x[0])


# ---- Schwert-Steuerung aus Powerful Sword (25.10., Plan 2026-10-25-schwert-ps-bewegung, BP_AshPlayerCharacter.AshSchwertSteuer):
# Tempo Joggen 350 / Gehen 150 / Sprint 750, Bremsen von 350 auf 0 in Spielzeit (Ziel ~0,36 s), Drehung zur Kamera (seitwärts ~90° im Raum),
# leichte Kombo W1..W4 und schwere WH..WH4; nach dem Wegstecken die alten Werte (Beschleunigung 800, Bremsreibung zurück, Laufrichtung, 515)
def ps_werte(label, gezogen):
    def fn():
        p = pawn()
        cm = p.get_movement_component()
        w = {k: cm.get_editor_property(k) for k in ("max_acceleration", "braking_deceleration_walking", "braking_friction_factor",
                                                     "use_controller_desired_rotation", "orient_rotation_to_movement", "max_walk_speed")}
        w["SprintSpeed"] = p.get_editor_property("SprintSpeed")
        print(f"{TAG} PS-Werte {label}: " + ", ".join(f"{k} {round(v, 2) if isinstance(v, float) else v}" for k, v in w.items()))
        soll = ({"max_acceleration": 1200.0, "braking_deceleration_walking": 1000.0, "braking_friction_factor": 0.0, "SprintSpeed": 750.0}
                if gezogen else {"max_acceleration": 800.0, "braking_friction_factor": 1.0, "SprintSpeed": 721.0})
        for k, v in soll.items():
            if abs(w[k] - v) > 0.5:
                err(f"PS-Werte {label}: {k} {w[k]:.1f} statt {v}")
        if gezogen and not w["use_controller_desired_rotation"]:
            err(f"PS-Werte {label}: Drehung nicht zur Kamera")
    return fn


def ps_tempo(label, soll, tol=20.0):
    def fn():
        v = pawn().get_velocity().length()
        print(f"{TAG} PS-Tempo {label}: {v:.0f} cm/s (Höchsttempo {pawn().get_movement_component().get_editor_property('max_walk_speed'):.0f})")
        if abs(v - soll) > tol:
            err(f"PS-Tempo {label}: {v:.0f} statt {soll}")
    return fn


def ps_bremsen_los():
    st["sprint"] = False
    st["brems"] = [(unreal.GameplayStatics.get_time_seconds(world()), pawn().get_velocity().length())]


def ps_bremsen_probe():
    st["brems"].append((unreal.GameplayStatics.get_time_seconds(world()), pawn().get_velocity().length()))


def ps_bremsen_urteil():
    t0, v0 = st["brems"][0]
    stand = next((t - t0 for t, v in st["brems"][1:] if v < 10.0), None)
    print(f"{TAG} PS-Bremsen: von {v0:.0f} cm/s bis Stand {stand if stand is None else round(stand, 2)} s (Spielzeit; Lager-Figur 0,36 s)")
    if stand is None or not 0.2 <= stand <= 0.55:
        err(f"PS-Bremsen: {stand} s statt etwa 0,36 s")


def ps_blick():
    p = pawn()
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(st["ps_yaw"])))
    p.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(st["ps_yaw"])), False)


def ps_folge_probe():
    r = k_schlag()
    f = st.setdefault("folge", [])
    if r != "None" and (not f or f[-1] != r):
        f.append(r)


def ps_folge_urteil(label, soll):
    def fn():
        f = st.pop("folge", [])
        print(f"{TAG} PS-Kombo {label}: {f}")
        if f[:len(soll)] != soll:
            err(f"PS-Kombo {label}: {f} statt {soll}")
    return fn


def ps_seit_blick(label):
    def fn():
        p = pawn()
        d = abs((p.get_actor_rotation().yaw - p.get_control_rotation().yaw + 540.0) % 360.0 - 180.0)
        print(f"{TAG} PS-Drehung {label}: Figur {p.get_actor_rotation().yaw:.0f}°, Kamera {p.get_control_rotation().yaw:.0f}°")
        if d > 15.0:
            err(f"PS-Drehung {label}: Figur {d:.0f}° neben der Kamera")
    return fn


def ps_ausdauer():
    print(f"{TAG} PS-Ausdauer: {pawn().get_editor_property('Energy'):.0f}")


def ps_klick(ruf):
    # nur klicken, bis vier Hiebe gelaufen sind: leicht 4 × 8 + schwer 4 × 15 Ausdauer passen in 100 (Energy ist von Python nicht setzbar)
    def fn():
        if len(st.get("folge", [])) < 4:
            k_bt().call_method(ruf)
            if ruf == "Schwer":
                k_bt().call_method("SchwerLos")
    return fn


def ps_seit():
    # seitwärts in die freie Richtung: Kamera 90° links davon, Figur gleich ausgerichtet, dann rechts halten
    p = pawn()
    r = unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(st["ps_yaw"]) - 90.0)
    p.get_controller().set_control_rotation(r)
    p.set_actor_rotation(r, False)
    hold_right()


def ps_kombo(t, ruf, n=26, takt=0.25):
    out = [(t, s_zurueck), (t + 0.05, ps_blick), (t + 0.1, ps_ausdauer)]
    for k in range(n):
        out += [(t + 0.2 + k * takt, ps_klick(ruf))]
    return out + [(t + 0.2 + k * takt / 5.0, ps_folge_probe) for k in range(n * 5)]


if PART == "schwert_ps_bew":
    STEPS = [(6.0, setup), (6.2, s_gegner_weg), (6.5, equip("Weapon_Sword")), (9.3, ps_werte("gezogen, Stand", True)),
             (9.4, frei_on), (9.42, lambda: st.update(ps_yaw=pawn().get_control_rotation().yaw)), (10.8, ps_tempo("Joggen", 350.0)),
             (10.85, ps_bremsen_los)] + [(10.87 + i * 0.02, ps_bremsen_probe) for i in range(40)] + \
            [(11.8, ps_bremsen_urteil), (11.9, s_zurueck), (12.0, lambda: pawn().call_method("AshGehenTaste")), (12.05, ps_blick),
             (12.1, lambda: st.update(sprint=True)), (13.4, ps_tempo("Gehen", 150.0)), (13.45, s_halt),
             (13.5, lambda: pawn().call_method("AshGehenTaste")), (13.6, s_zurueck), (13.7, ps_blick), (13.8, sprint_on),
             (13.85, ps_blick), (15.6, ps_tempo("Sprint", 750.0, 30.0)), (15.65, lambda: pawn().call_method("SetShouldSprint_BPI", (False,))),
             (15.7, s_halt), (15.9, s_zurueck), (16.1, ps_seit), (17.2, s_beine("seitwärts", True, 90.0)),
             (17.25, ps_seit_blick("seitwärts")), (17.3, ps_tempo("seitwärts", 350.0, 25.0)), (17.4, s_halt)] + \
            ps_kombo(17.8, "Leicht") + [(25.0, ps_folge_urteil("Linksklick", ["W1", "W2", "W3", "W4"]))] + \
            ps_kombo(25.5, "Schwer") + [(32.7, ps_folge_urteil("Rechtsklick", ["WH", "WH2", "WH3", "WH4"]))] + \
            [(33.0, s_zurueck), (33.1, reselect("Weapon_Sword")), (35.2, s_beine("weggesteckt", False)), (35.3, ps_werte("weggesteckt", False)),
             (35.4, ps_blick), (35.45, lambda: st.update(sprint=True)), (36.9, ps_tempo("Joggen ohne Schwert", 515.0, 25.0)), (37.0, s_halt), (37.3, None)]
    STEPS.sort(key=lambda x: x[0])
# ---------- Bogen (Plan docs/superpowers/plans/2026-10-13-bogen-animationen.md) ----------
def haltung_ist(label, want):
    def fn():
        h = schicht_ai(pawn().get_editor_property("mesh")).get_editor_property("AshHaltung")
        print(f"{TAG} Haltung {label}: {h}")
        if h != want:
            err(f"Haltung {label} = {h}, erwartet {want}")
    return fn


if PART == "bogen_haltung_bew":   # Task 3: Bogen -> Haltung 4, Schwert -> 1 (Review Focus 1: Wechsel springt sauber zurück)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.2, haltung_ist("Bogen", 4)), (8.5, equip("Weapon_Sword")), (10.2, haltung_ist("Schwert", 1)),
             (10.5, equip("Ash_Bow_Legend")), (12.2, haltung_ist("legendärer Bogen", 4)), (12.5, None)]
def bogen_figur(label):
    def fn():
        ai = pawn().get_editor_property("mesh").get_anim_instance()
        w = {k: ai.get_editor_property(k) for k in ("AshBogen", "AshBogenZiel", "AshBogenSprint", "AshBogenPitch", "AshBogenYaw", "Direction(Degree)", "GroundSpeed(Length)")}
        print(f"{TAG} Bogen-Werte {label}: {w}")
        if not w["AshBogen"]:
            err(f"{label}: AshBogen aus (Bogen-Satz nicht aktiv)")
    return fn


def tempo_ist(label, mindest=None, hoechst=None):
    def fn():
        v = pawn().get_editor_property("character_movement").get_editor_property("max_walk_speed")
        print(f"{TAG} Tempo {label}: MaxWalkSpeed {v:.0f}, AshBogenDreht {pawn().get_editor_property('AshBogenDreht')}")
        if mindest is not None and v < mindest:
            err(f"Tempo {label}: {v:.0f} < {mindest}")
        if hoechst is not None and v > hoechst:
            err(f"Tempo {label}: {v:.0f} > {hoechst}")
    return fn


def dreht_ist(label, want):
    def fn():
        d = pawn().get_editor_property("AshBogenDreht")
        if d != want:
            err(f"{label}: AshBogenDreht {d}, erwartet {want}")
    return fn


def seit_frei():
    # seitwärts (rechts) in die freieste Richtung: Blick 90° links davon (13.10.: side_on lief in einen Banditen)
    frei_on()
    st["sprint"] = False
    p = pawn()
    c = p.get_controller()
    r = c.get_control_rotation()
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=r.yaw - 90.0))
    st["souls_keep_cam"] = True
    side_on()


def gier_merken(key):
    def fn():
        st[key] = pawn().get_actor_rotation().yaw
    return fn


def kamera_drehen(grad):
    def fn():
        c = pawn().get_controller()
        st["ziel_gier"] = c.get_control_rotation().yaw + grad
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=st["ziel_gier"]))
    return fn


def gier_pruefen(label, folgen):
    # folgen=True: Figur muss zur Kamera gedreht sein (≤ 10°); False: Figur bleibt stehen wie gemerkt (≤ 10°)
    def fn():
        y = pawn().get_actor_rotation().yaw
        soll = st["ziel_gier"] if folgen else st["gier0"]
        d = abs((y - soll + 180.0) % 360.0 - 180.0)
        print(f"{TAG} Drehung {label}: Figur {y:.0f}, Soll {soll:.0f}, Abstand {d:.0f}°, AshBogenDreht {pawn().get_editor_property('AshBogenDreht')}")
        if d > 10.0:
            err(f"Drehung {label}: {d:.0f}° daneben")
    return fn


if PART == "bogen_dreh_bew":   # Task 4; Archer 18.10.: mit Bogen folgt die Figur immer der Kamera (alle Richtungen im Paket), Tempo Archer-Lauf vorwärts 316; Schwert -> nicht
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, gier_merken("gier0")), (8.2, kamera_drehen(90.0)), (9.6, gier_pruefen("Bogen gesenkt", True)),
             (9.65, tempo_ist("Bogen gesenkt (Archer-Tempo)", mindest=280, hoechst=350)),
             (9.7, frei_on), (9.8, sprint_on), (10.7, dreht_ist("Sprint mit Bogen", False)), (10.75, tempo_ist("Sprint mit Bogen (Bow_Sprint)", mindest=500, hoechst=640)),
             (10.8, lambda: pawn().call_method("SetShouldSprint_BPI", (False,))), (10.85, lambda: st.update(sprint=False)), (11.6, dreht_ist("nach dem Sprint", True)),
             (11.65, tempo_ist("nach dem Sprint (Archer-Tempo)", mindest=280, hoechst=350)),
             (11.7, lambda: rechte_taste(False)()), (12.0, kamera_drehen(90.0)), (12.8, gier_pruefen("Bogen beim Zielen", True)), (12.85, lambda: rechte_taste(True)()),
             (13.0, equip("Weapon_Sword")), (14.6, gier_merken("gier0")), (14.7, kamera_drehen(90.0)), (15.3, gier_pruefen("Schwert", False)),
             (15.35, tempo_ist("Schwert", mindest=450)), (15.5, None)]
# Prüf-Hilfen der Bogen-Teile (13.10.); beim Umbau bogen_dreh_bew am 17.10. versehentlich mitgelöscht, Abschluss-Prüfer
def rechte_taste(release):
    # wie die rechte Maustaste: Manager-Server-Weg TryHotbarSlotSubInteraction_Server(Release, Slot des gewählten Platzes)
    def fn():
        pc, man = pcm()
        hr = slot_rows(man.get_editor_property("PlayerHotbar"), 12)
        man.call_method("TryHotbarSlotSubInteraction_Server", (release, next(i for i, r in enumerate(hr) if "Bow" in str(r))))
    return fn


def ziel_ist(label, want):
    def fn():
        p = pawn()
        arm = p.get_components_by_class(unreal.SpringArmComponent)[0]
        st.setdefault("arm", {})[label] = arm.get_editor_property("target_arm_length")
        z = p.get_editor_property("ShouldAiming")   # 13.10.: IsAiming bleibt beim Bogen aus, ESRPG zielt über ShouldAiming
        print(f"{TAG} Zielen {label}: ShouldAiming {z}, Kamera-Arm {st['arm'][label]:.0f} cm, geduckt {p.is_crouched}")
        if z != want:
            err(f"Zielen {label}: ShouldAiming {z}, erwartet {want}")
    return fn


def arm_kuerzer(a, b):
    def fn():
        if not st["arm"][b] < st["arm"][a] - 20.0:
            err(f"Kamera kommt beim Zielen nicht näher ({st['arm'][a]:.0f} -> {st['arm'][b]:.0f} cm)")
    return fn


if PART == "bogen_ziel_bew":   # Task 5: rechte Taste halten = zielen, loslassen = aus (2x loslassen bleibt aus), geduckt genauso, Kamera näher
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.2, ziel_ist("vorher", False)), (8.3, rechte_taste(False)), (9.3, ziel_ist("gedrückt", True)),
             (9.4, arm_kuerzer("vorher", "gedrückt")), (9.5, rechte_taste(True)), (10.0, ziel_ist("losgelassen", False)), (10.1, rechte_taste(True)),
             (10.5, ziel_ist("2x losgelassen", False)), (10.6, duck), (11.4, rechte_taste(False)), (12.2, ziel_ist("geduckt gedrückt", True)),
             (12.2, bogen_figur("geduckt zielen")), (12.25, arm_kuerzer("vorher", "geduckt gedrückt")),
             (12.26, lambda: None if pawn().get_editor_property("mesh").get_anim_instance().get_editor_property("AshBogenZiel") else err("geduckt: AshBogenZiel aus")),
             (12.3, rechte_taste(True)), (12.8, ziel_ist("geduckt losgelassen", False)), (13.0, None)]
def montage_anim():
    ai = pawn().get_editor_property("mesh").get_anim_instance()
    m = ai.get_current_active_montage() if ai else None
    try:
        return m.get_editor_property("slot_anim_tracks")[0].get_editor_property("anim_track").get_editor_property("anim_segments")[0].get_editor_property("anim_reference").get_name()
    except Exception:
        return None


def links(release):
    # wie die linke Maustaste (Muster weapons_7c_werte.py): drücken = ItemMainInteraction(False), loslassen = Lade-Ende wie ESRPG
    def fn():
        p = pawn()
        if release:
            p.call_method("SetChargingMode", (False,))
            p.call_method("CheckChargeRelease")
            return
        pc, man = pcm()
        hb = man.get_editor_property("PlayerHotbar")
        p.call_method("ItemMainInteraction", (False, hb, st["slot"]))
    return fn


def montage_ist(label, want):
    def fn():
        a = montage_anim()
        print(f"{TAG} Schuss {label}: Montage {a}")
        if a != want:
            err(f"Schuss {label}: Montage {a}, erwartet {want}")
    return fn


def pfeile_zaehlen(key):
    def fn():
        cls = unreal.load_asset("/Game/Ash/Items/Arrow/BP_AshArrowProjectile").generated_class()
        st[key] = len(unreal.GameplayStatics.get_all_actors_of_class(world(), cls))
    return fn


def pfeil_geflogen():
    pfeile_zaehlen("pf1")()
    print(f"{TAG} Schuss: Pfeile vorher {st['pf0']}, nachher {st['pf1']}")
    if st["pf1"] <= st["pf0"]:
        err("Schuss: kein Pfeil abgeschossen")


if PART == "bogen_schuss_bew":   # Task 6: zielen, spannen, loslassen + Pfeil fliegt; Archer 18.10.: Aim_Pull (Halten = zweite Zeile derselben Animation), nach 2,7 s Spannen starker Schuss Shoot_2_Aim_02
    STEPS = [(6.0, setup), (6.4, lambda: next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater").call_method("DebugGiveItem", ("Ammo_Arrow", 20))),
             (6.5, equip("Weapon_Bow")), (8.2, frei_on), (8.25, lambda: st.update(sprint=False)), (8.3, rechte_taste(False)), (9.0, pfeile_zaehlen("pf0")),
             (9.1, links(False)), (9.6, montage_ist("spannen", "A_Ash_BowMove_IP_Aim_Pull")), (11.8, links(True)), (12.0, montage_ist("loslassen", "A_Ash_BowMove_IP_Shoot_2_Aim_02")),
             (12.05, pfeil_geflogen), (12.5, rechte_taste(True)), (12.8, None)]
def becken_hoehe(key):
    # Becken über dem Fuß der Kapsel (Welt): Rolle mit Bogen muss tief gehen (Review 13.10.: Bogen-Weiche umging DefaultSlot)
    def fn():
        p = pawn()
        z = p.get_editor_property("mesh").get_socket_location("pelvis").z - (p.get_actor_location().z - p.capsule_component.get_scaled_capsule_half_height())
        st.setdefault(key, []).append(z)
    return fn


def rolle_tief():
    ruhe, rolle = min(st["b_ruhe"]), min(st["b_rolle"])
    print(f"{TAG} Rolle mit Bogen: Becken in Ruhe {ruhe:.0f} cm, tiefste in der Rolle {rolle:.0f} cm")
    if rolle > ruhe - 25.0:
        err(f"Rolle mit Bogen nicht sichtbar (Becken {rolle:.0f} statt deutlich unter {ruhe:.0f} cm)")


if PART == "bogen_rolle_bew":   # Review 13.10. kritisch: Ganzkörper-Montagen (DefaultSlot) auch mit Bogen in der Hand
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, frei_on), (8.05, lambda: st.update(sprint=False))] + [(8.2 + i * 0.05, becken_hoehe("b_ruhe")) for i in range(4)] + \
            [(8.5, roll)] + [(8.55 + i / 30.0, becken_hoehe("b_rolle")) for i in range(25)] + [(9.5, rolle_tief), (9.8, None)]


def nah(t, label, yaw, dist, hoehe, ziel):
    # eine Nahaufnahme: Kamera stellen, 0,4 s später Bild
    return [(t, nah_bild(label, yaw, dist=dist, hoehe=hoehe, ziel=ziel)), (t + 0.4, nah_schuss)]


if PART == "bogen_kette_bew":   # S7even 13.10.: Bogen von der Sockelposition bis zur Fingerhaltung aufeinander abstimmen – Nahaufnahmen
    STEPS = [(6.0, setup), (6.4, lambda: next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater").call_method("DebugGiveItem", ("Ammo_Arrow", 20))),
             (6.5, equip("Weapon_Bow")), (8.0, reselect("Weapon_Bow"))] +             nah(10.0, "k1_ruecken_hinten", 180.0, 140.0, 0.0, "spine_03") + nah(10.6, "k1_ruecken_seite", 110.0, 140.0, 0.0, "spine_03") +             [(11.2, nah_zurueck), (11.3, reselect("Weapon_Bow"))] +             nah(13.5, "k3_bereit_vorn", 20.0, 110.0, 0.0, "hand_l") + nah(14.1, "k3_bereit_aussen", 80.0, 90.0, 0.0, "hand_l") +             [(14.7, nah_zurueck), (14.8, rechte_taste(False))] +             nah(16.0, "k4_ziel_bogenhand", 60.0, 90.0, 0.0, "hand_l") + nah(16.6, "k4_ziel_sehnenhand", -60.0, 80.0, 0.0, "hand_r") + nah(17.2, "k4_ziel_seite", 90.0, 220.0, 20.0, "spine_03") +             [(17.8, nah_zurueck), (17.9, links(False))] + nah(19.6, "k5_gespannt", -40.0, 120.0, 10.0, "hand_r") +             [(20.2, nah_zurueck), (20.3, links(True))] + nah(20.35, "k5_schuss", -40.0, 160.0, 10.0, "hand_r") +             [(20.9, nah_zurueck), (21.4, rechte_taste(True)), (22.4, reselect("Weapon_Bow"))] + nah(24.5, "k6_wieder_ruecken", 160.0, 150.0, 0.0, "spine_03") +             [(25.1, nah_zurueck), (25.3, None)]
    STEPS.sort(key=lambda x: x[0])
def bogen_griff_mess(label):
    # Bogenmitte (Mitte der Modellgrenzen = Griff) gegen linke/rechte Handfläche; Anhänge-Sockel des Hand-Gegenstands
    def fn():
        p = pawn()
        a = p.get_editor_property("UsableItemActor")
        body = p.get_editor_property("mesh")
        sm = next((c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "AshMesh"), None)
        o, e, _r = unreal.SystemLibrary.get_component_bounds(sm)
        hl, hr = body.get_socket_location("hand_l"), body.get_socket_location("hand_r")
        print(f"{TAG} Griff {label}: Sockel {a.get_attach_parent_socket_name()}, Bogenmitte zu linker Hand {(o - hl).length():.0f} cm, zu rechter Hand {(o - hr).length():.0f} cm, Hände {(hl - hr).length():.0f} cm")
    return fn


if PART == "bogen_griff_bew":   # Abstimmung 13.10.: sitzt der Bogen in der Bogenhand – bereit, zielen, gespannt
    STEPS = [(6.0, setup), (6.4, lambda: next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater").call_method("DebugGiveItem", ("Ammo_Arrow", 20))),
             (6.5, equip("Weapon_Bow")), (8.5, bogen_griff_mess("bereit")), (8.6, rechte_taste(False)), (9.8, bogen_griff_mess("zielen")),
             (9.9, links(False)), (11.9, bogen_griff_mess("gespannt")), (12.0, links(True)), (12.6, rechte_taste(True)), (13.0, None)]
def bogen_teile(label):
    # Messung (Fehlersuche Video 13.10.): alle Bauteile des Hand-Bogens + Halterungs-Teile – sichtbar, Ort, Abstand zur linken/rechten Hand
    def fn():
        p = pawn()
        body = p.get_editor_property("mesh")
        hl, hr = body.get_socket_location("hand_l"), body.get_socket_location("hand_r")
        a = p.get_editor_property("UsableItemActor")
        zeilen = []
        for c in (a.get_components_by_class(unreal.SceneComponent) if a else []):
            if not isinstance(c, unreal.PrimitiveComponent):
                continue
            o = c.get_world_location()
            zeilen.append(f"{c.get_name()}[{c.get_class().get_name()[:14]}] sichtbar={c.is_visible() and not c.get_editor_property('hidden_in_game')} L{(o - hl).length():.0f} R{(o - hr).length():.0f}")
        # weitere Akteure an der Figur (Pfeil beim Laden?)
        for x in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
            if x is a or x is p:
                continue
            par = x.get_attach_parent_actor()
            if par in (p, a):
                o = x.get_actor_location()
                zeilen.append(f"ANGEHÄNGT {x.get_class().get_name()} Sockel {x.get_attach_parent_socket_name()} L{(o - hl).length():.0f} R{(o - hr).length():.0f}")
        h = holster()
        teile = h.get_editor_property("Teile") if h else []
        sicht = [(t.get_name()[-12:], bool(t.is_visible()), t.get_editor_property("static_mesh").get_name()[:18] if t.get_editor_property("static_mesh") else None) for t in teile]
        print(f"{TAG} Teile {label}: " + " | ".join(zeilen) + f" || Halterung {sicht}")
    return fn


def lauf_log(label):
    def fn():
        p = pawn()
        ai = p.get_editor_property("mesh").get_anim_instance()
        v = p.get_velocity()
        vy = unreal.MathLibrary.make_rot_from_x(v).yaw if v.length() > 5 else 0.0
        st.setdefault("ll", []).append(f"{label}:{p.get_actor_rotation().yaw:.0f}/{p.get_controller().get_control_rotation().yaw:.0f}/v{vy:.0f}/{v.length():.0f}/D{ai.get_editor_property('Direction(Degree)'):.0f}/B{int(ai.get_editor_property('AshBogen'))}")
    return fn


def pfeil_mess(label):
    def fn():
        p = pawn()
        body = p.get_editor_property("mesh")
        hl, hr = body.get_socket_location("hand_l"), body.get_socket_location("hand_r")
        a = p.get_editor_property("UsableItemActor")
        out = []
        for c in a.get_components_by_class(unreal.SceneComponent):
            if not isinstance(c, unreal.PrimitiveComponent):
                continue
            m = c.get_editor_property("static_mesh") if isinstance(c, unreal.StaticMeshComponent) else c.get_editor_property("skeletal_mesh_asset") if isinstance(c, unreal.SkeletalMeshComponent) else None
            par = c.get_attach_parent()
            fw = c.get_forward_vector()
            d = (hl - hr)
            d = d * (1.0 / max(d.length(), 1e-3))
            out.append(f"{c.get_name()} Modell={m.get_name() if m else None} an={par.get_name() if par else None}/{c.get_attach_socket_name()} "
                       f"Hauptbild={c.get_editor_property('render_in_main_pass')} Schatten={c.get_editor_property('cast_shadow')} Vorwärts·(R->L)={fw.dot(d):+.2f}")
        print(f"{TAG} Pfeil {label}: " + " | ".join(out))
    return fn


def pfeil_lage(label):
    # Pfeil beim Laden: Kerbe (hinteres Ende, Modell 87 cm, Mitte = Drehpunkt) an der Sehnenhand, Spitze zur Bogenhand
    def fn():
        p = pawn()
        body = p.get_editor_property("mesh")
        hl, hr = body.get_socket_location("hand_l"), body.get_socket_location("hand_r")
        arr = next(c for c in p.get_editor_property("UsableItemActor").get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "Arrow")
        fw = arr.get_forward_vector()
        kerbe = arr.get_world_location() - fw * 43.5
        d = (hl - hr) * (1.0 / max((hl - hr).length(), 1e-3))
        print(f"{TAG} Pfeil-Lage {label}: Kerbe {(kerbe - hr).length():.0f} cm von der Sehnenhand, Richtung {fw.dot(d):+.2f}")
        if (kerbe - hr).length() > 10.0 or fw.dot(d) < 0.95:
            err(f"Pfeil {label}: Kerbe {(kerbe - hr).length():.0f} cm von der Sehnenhand, Richtung {fw.dot(d):+.2f}")
    return fn


def arm_ist(label, mindest):
    def fn():
        a = pawn().get_components_by_class(unreal.SpringArmComponent)[0].get_editor_property("target_arm_length")
        print(f"{TAG} Zoom {label}: Kamera-Arm {a:.0f} cm")
        if a < mindest:
            err(f"Zoom {label}: Kamera-Arm {a:.0f} cm (zoomt, soll mindestens {mindest})")
    return fn


if PART == "bogen_zoom_bew":   # S7even 13.10.: nur Linksklick (spannen ohne rechte Taste) zoomt nicht; rechte Taste zoomt weiter
    STEPS = [(6.0, setup), (6.4, lambda: next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater").call_method("DebugGiveItem", ("Ammo_Arrow", 20))),
             (6.5, equip("Weapon_Bow")), (8.0, frei_on), (8.05, lambda: st.update(sprint=False)), (8.2, links(False)), (9.5, arm_ist("nur links", 250.0)), (9.6, links(True)),
             (10.5, rechte_taste(False)), (11.5, lambda: None if pawn().get_components_by_class(unreal.SpringArmComponent)[0].get_editor_property("target_arm_length") < 150 else err("rechte Taste zoomt nicht mehr")),
             (11.6, rechte_taste(True)), (12.0, None)]


if PART == "bogen_pfeil_bew":   # Fehlersuche: woran hängt der Pfeil, welche Bogen-Modelle werden gezeichnet
    STEPS = [(6.0, setup), (6.4, lambda: next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater").call_method("DebugGiveItem", ("Ammo_Arrow", 20))),
             (6.5, equip("Weapon_Bow")), (8.0, pfeil_mess("bereit")), (8.1, rechte_taste(False)), (8.9, links(False)), (9.4, pfeil_lage("laden 0,5")), (10.6, pfeil_lage("laden 1,7")),
             (10.7, links(True)), (11.2, rechte_taste(True)), (11.5, None)]


if PART == "bogen_debug_bew":   # Fehlersuche Video S7even 13.10.: Ziehen (doppelter Bogen?), Pfeil beim Laden, Gehen/Schleichen mit Bogen
    STEPS = [(6.0, setup), (6.4, lambda: next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater").call_method("DebugGiveItem", ("Ammo_Arrow", 20))),
             (6.5, equip("Weapon_Bow")), (8.0, reselect("Weapon_Bow")), (9.8, reselect("Weapon_Bow"))] + \
            [(9.8 + i * 0.15, bogen_teile(f"ziehen {i * 0.15:.2f}")) for i in range(12)] + \
            [(12.0, rechte_taste(False)), (12.8, bogen_teile("zielen")), (12.9, links(False)), (13.4, bogen_teile("laden 0,5")), (14.4, bogen_teile("laden 1,5")),
             (14.5, nah_bild("dbg_laden", -40.0, dist=120.0, hoehe=10.0, ziel="hand_r")), (14.9, nah_schuss), (15.0, nah_zurueck),
             (15.1, links(True)), (15.6, rechte_taste(True)), (16.0, frei_on), (16.05, lambda: st.update(sprint=False)), (16.06, walk_on)] + \
            [(16.3 + i * 0.1, lauf_log("gehen")) for i in range(12)] + [(17.6, lambda: st.update(walk=False)), (17.8, duck), (18.4, walk_on)] + \
            [(18.7 + i * 0.1, lauf_log("schleichen")) for i in range(12)] + \
            [(19.9, lambda: (st.update(walk=False), print(f"{TAG} Lauf (Figur/Kamera/Bewegung/Tempo/Richtung/Bogen): " + " ".join(st.pop("ll", []))))), (20.2, None)]
    STEPS.sort(key=lambda x: x[0])
if PART == "bogen_lauf_bew":   # Task 3: mit Bogen seitwärts gehen -> Bogen-Satz aktiv, Standfuß rutscht wenig
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.2, bogen_figur("Stand")), (8.3, seit_frei)] + [(9.0 + i / 30.0, schritt_probe) for i in range(45)] +             [(10.5, bogen_figur("seitwärts")), (10.6, lambda: st.update(hold_right=False)), (10.7, schritt_end("Bogen seitwärts", grenze=0.6)), (11.0, None)]
if PART == "bogen_bild_bew":   # Kontrollbilder: Bogen bereit im Stand und seitwärts gehend (Kamera von vorn-links)
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.2, nah_bild("bogen_stand", 30.0, dist=260.0, hoehe=10.0)), (8.7, nah_schuss), (8.9, nah_zurueck),
             (9.0, seit_frei)] + [(9.8 + k * 0.2, nah_bild(f"bogen_seit_{k}", 0.0, dist=300.0, hoehe=-20.0)) for k in range(4)] +             [(9.8 + k * 0.2 + 0.1, nah_schuss) for k in range(4)] + [(11.4, nah_zurueck), (11.5, lambda: st.update(hold_right=False)), (11.7, None)]
    STEPS.sort(key=lambda x: x[0])
if PART == "halter_haltung_bew":   # Referenz waffen-am-koerper-ohne-durchdringen.md: alle drei Plätze belegt in Stehen/Ducken/Sitzen/Rolle
    STEPS = [(6.0, setup)] + halter_drei() + bilder(15.8, "stehen") + [(17.4, duck)] + bilder(18.6, "geduckt") + \
            [(20.2, lambda: pawn().un_crouch(False)), (21.0, sitz_x)] + bilder(23.4, "sitzen") + \
            [(25.0, lambda: pawn().call_method("AshAufstehen")), (27.0, halter_bild("rolle links", 90.0)), (27.3, roll), (27.75, halter_schuss), (28.5, None)]
    STEPS.sort(key=lambda x: x[0])
if PART == "halter_rechts_bew":   # Task 4: Ziehen von der rechten und linken Hüfte -> Hand per IK an der Halterung
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, reselect("Weapon_Sword")), (9.6, equip("Weapon_Sword_Gut")), (11.1, reselect("Weapon_Sword_Gut")),
             (12.7, halter_start("rechts")), (12.7, reselect("Weapon_Sword"))] + [(12.7 + i / 30.0, ik_probe(1)) for i in range(30)] + [(13.75, ik_end("Ziehen rechte Hüfte")),
             (14.2, reselect("Weapon_Sword")), (15.8, halter_start("links")), (15.8, reselect("Weapon_Sword"))] + [(15.8 + i / 30.0, ik_probe(0)) for i in range(30)] + \
            [(16.85, ik_end("Ziehen linke Hüfte")), (17.0, None)]
    STEPS.sort(key=lambda x: x[0])

def holster_einstellung(on):
    # Einstellung „Waffen am Körper zeigen“ über BFL_AshSettings.SetShowHolster (wie die Menüzeile); ursprünglichen Wert merken
    def fn():
        GS = unreal.GameplayStatics
        s = GS.load_game_from_slot("AshSettings", 0)
        st.setdefault("holster_alt", s.get_editor_property("AshShowHolster") if s else True)
        bfl = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BFL_AshSettings").generated_class())
        bfl.call_method("SetShowHolster", (world(), st["holster_alt"] if on is None else on))
    return fn


def chk_aus(hp, label):
    if any(any(v for v in x[4][:3]) for x in hp):
        err(f"{label}: Modelle am Körper trotz Einstellung aus ({[x[4] for x in hp if any(x[4][:3])][:2]})")
    if not any(x[1] and "Equip_BH-To-1H" in x[1] for x in hp):
        err(f"{label}: Zieh-Bewegung fehlt bei Einstellung aus")


def chk_an(hp, label):
    if not any(x[4][0] == st.get("hm", {}).get("schwert") for x in hp):
        err(f"{label}: Schwert hängt nach Einstellung an nicht wieder an der Hüfte ({hp[-1][4] if hp else None})")


if PART == "halter_einstellung_bew":   # Task 5: Einstellung aus -> nichts am Körper, Bewegung bleibt; wieder an -> sichtbar
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Sword")), (8.0, hand_mesh("schwert")), (8.1, reselect("Weapon_Sword")), (9.8, holster_einstellung(False)),
             (11.4, halter_start("Einstellung aus")), (11.4, reselect("Weapon_Sword"))] + probes(11.4, 1.5) + [(12.95, halter_auswerten(chk_aus)),
             (13.0, reselect("Weapon_Sword")), (14.6, holster_einstellung(None)), (16.2, halter_start("Einstellung wieder an"))] + probes(16.2, 0.3) + \
            [(16.55, halter_auswerten(chk_an)), (16.7, None)]
    STEPS.sort(key=lambda x: x[0])



if PART == "faust_block_bild_bew":   # Handtest 14.10. („Blocken sieht nicht so gut aus“): Faust-Block von vier Seiten, Schwert-Block zum Vergleich
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, k_block(True))] + nah_runde(8.0, "faustblock", ziel="spine_03") +             [(11.2, k_block(False)), (11.5, equip("Weapon_Sword")), (13.0, block_on)] + nah_runde(14.5, "schwertblock", ziel="spine_03") +             [(17.6, lambda: pawn().call_method("SetBlockingMode", (False,))), (18.0, None)]
    STEPS.sort(key=lambda x: x[0])



if PART == "faust_block_voll_bild_bew":   # Vergleich: Block-Schleife als Ganzkörper (Kanal Shooting, Beine aus der Animation) statt Oberkörper
    def k_voll():
        ai = pawn().get_editor_property("mesh").get_anim_instance()
        ai.play_slot_animation_as_dynamic_montage(unreal.load_asset("/Game/Ash/Characters/Animations/Kampf/Faust/A_Ash_Fist_Block_Idle"), "Shooting", 0.15, 0.2, 1.0, 100)
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, k_voll)] + nah_runde(8.0, "faustblock_voll", ziel="spine_03") + [(11.2, None)]
    STEPS.sort(key=lambda x: x[0])



if PART == "faust_block_var_bild_bew":   # Block-Varianten zum Vergleich: Deckung (Arm-Schicht wie gerade eingestellt) + Kampfbereitschaft A_Idle_Active
    def k_haltung_arme():
        ai = pawn().get_editor_property("mesh").get_anim_instance()
        ai.play_slot_animation_as_dynamic_montage(unreal.load_asset("/Game/Ash/Characters/Animations/Kampf/Faust/A_Ash_Fist_Idle"), "KampfArme", 0.15, 0.2, 1.0, 100)
    v = lambda t, name: [(t, nah_bild(f"{name}_rechts", -90.0, dist=190.0, hoehe=-5.0, ziel="spine_03")), (t + 0.5, nah_schuss),
                         (t + 0.7, nah_bild(f"{name}_vorn", 0.0, dist=190.0, hoehe=-5.0, ziel="spine_03")), (t + 1.2, nah_schuss), (t + 1.4, nah_zurueck)]
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, k_block(True))] + v(8.0, "deckung") + [(9.6, k_block(False)), (10.2, k_haltung_arme)] +             v(11.2, "bereitschaft") + [(12.8, None)]
    STEPS.sort(key=lambda x: x[0])



if PART == "faust_haltung_bild_bew":   # Bilder der Ganzkörper-Kampfstellung (R) von vier Seiten
    STEPS = [(6.0, setup), (6.5, unequip), (7.0, k_r_tippen)] + nah_runde(8.0, "kampfstellung", ziel="spine_03") + [(11.2, None)]
    STEPS.sort(key=lambda x: x[0])


# ---- Bäume fällen Task 0 (Plan 2026-10-16-baeume-faellen): wie viele Hiebe mit dem Steinbeil bis zum Fall, was bleibt liegen? (heutiger ESRPG-Stand)
def baum(name):
    return wz_ziel(name)


def baum_leben(b):
    # „Leben“ des Baums = Durability (BP_Tree_Base.HitTree zieht den Schaden dort ab; BP_DamageSystemComponent am Baum kennt nur Widerstände)
    return round(float(b.get_editor_property("Durability")), 1)


def inv_zahl(row):
    pc, _ = pcm()
    inv, n = pc.call_method("GetInventoryContainer_BPI"), 0
    for k in range(40):
        try:
            for r, a in re.findall(r'RowName="([A-Za-z0-9_]+)"\),Amount=(\d+)', inv.call_method("GetItem", (k,)).export_text()):
                n += int(a) if r == row else 0
        except Exception:
            break
    return n


def boden_beute(b, radius=700.0):
    # Boden-Gegenstände (BP_Item) im Umkreis des Baums: {Zeile: Menge}
    out, mitte = {}, b.get_actor_location()
    for it in unreal.GameplayStatics.get_all_actors_of_class(world(), BP_ITEM):
        if (it.get_actor_location() - mitte).length() <= radius:
            z = str(it.get_editor_property("ItemHandle").row_name)
            out[z] = out.get(z, 0) + int(it.get_editor_property("Amount"))
    return out


BP_ITEM = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item").generated_class()


def baum_hieb():
    b = baum("Ash_Test_Eiche")
    st["bm_hieb"] = not b.get_editor_property("FullyDestructed")   # Stumpf weg: nicht weiter schlagen
    if st["bm_hieb"]:
        # Ausdauer + Stand je Hieb auffüllen (nach 4 Hieben war die Ausdauer leer); am gefällten Stumpf (nur 41 cm hoch) näher heran
        wz_vor("Ash_Test_Eiche", 60.0 if b.get_editor_property("Destructed") else 120.0)()
        swing()


def baum_anim():
    st.setdefault("bm_anim", []).append((round(unreal.GameplayStatics.get_time_seconds(world()), 1), int(baum("Ash_Test_Eiche").get_editor_property("Destructed")), (anim_log() or "-").split("@")[0]))


def baum_los():
    if st.get("bm_hieb"):
        swing_release()


def baum_mess_probe():
    b = baum("Ash_Test_Eiche")
    st.setdefault("bm", []).append((round(unreal.GameplayStatics.get_time_seconds(world()), 2), baum_leben(b), int(b.get_editor_property("Destructed")), int(b.get_editor_property("FullyDestructed")),
                                    inv_zahl("Component_Wood"), inv_zahl("Ash_Wood_Oak"), boden_beute(b)))


def baum_mess_end():
    bm = st.pop("bm", [])
    print(f"{TAG} Baum-Messung (Zeit, Leben, Destructed, FullyDestructed, Inventar Component_Wood, Inventar Ash_Wood_Oak, Boden-Beute):")
    for i, x in enumerate(bm):
        print(f"{TAG}   Hieb {i + 1}: {x}")
    print(f"{TAG} gespielte Animation 0,35 s nach jedem Hieb (Zeit, Destructed, Animation): {st.pop('bm_anim', [])}")
    fall = next((i + 1 for i, x in enumerate(bm) if x[2]), None)
    ganz = next((i + 1 for i, x in enumerate(bm) if x[3]), None)
    print(f"{TAG} Baum fällt mit Hieb {fall}, Stumpf weg mit Hieb {ganz}, Hiebe gemessen {len(bm)}")
    if fall is None:
        err("Baum ist nach allen Hieben nie Destructed geworden")


if PART == "baum_mess_bew":
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, wz_vor("Ash_Test_Eiche"))] + \
            [(t, f) for i in range(40) for t, f in ((8.5 + i * 1.2, baum_hieb), (8.65 + i * 1.2, baum_los), (8.85 + i * 1.2, baum_anim), (9.4 + i * 1.2, baum_mess_probe))] + [(57.5, baum_mess_end), (57.8, None)]
    STEPS.sort(key=lambda x: x[0])


# ---- Bäume fällen Task 1: Kerbe wächst je Hieb, Decal sichtbar, Baum zittert kurz und steht danach wieder still
def baum_stamm(b):
    return next(c for c in b.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "StaticMesh")


def blaetter_aktiv(b, welt_auch=True):
    # aktive Niagara-Komponenten am Baum (Blätter hängen am Stamm) + alle aktiven NS_FallingLeaves in der Play-Welt
    am_baum = sum(1 for c in b.get_components_by_class(unreal.NiagaraComponent) if c.is_active())
    if not welt_auch:   # je Probe nur am Baum (der Durchlauf über alle Objekte ist zu teuer für 20 Proben/s)
        return am_baum, 0
    w = world()
    welt = sum(1 for c in unreal.ObjectIterator(unreal.NiagaraComponent) if c.get_world() == w and c.is_active() and c.get_asset() and c.get_asset().get_name() == "NS_FallingLeaves")
    return am_baum, welt


def baum_kerbe_probe():
    b = baum("Ash_Test_Eiche")
    r = baum_stamm(b).get_editor_property("relative_rotation")
    kerbe = next((c for c in b.get_components_by_class(unreal.DecalComponent) if c.get_name() == "Kerbe"), None)
    st.setdefault("bk", []).append((unreal.GameplayStatics.get_time_seconds(world()), float(b.get_editor_property("Durability")), float(b.get_editor_property("MaxDurability")),
                                    int(b.get_editor_property("KerbeStufe")), int(b.get_editor_property("KerbeStufen")), bool(kerbe and kerbe.is_visible()),
                                    max(abs(r.pitch), abs(r.roll)), float(b.get_editor_property("KerbeYaw")), blaetter_aktiv(b, False)[0]))


def baum_kerbe_end():
    import math
    bk = st.pop("bk", [])
    treffer = [i for i in range(1, len(bk)) if bk[i][1] < bk[i - 1][1] - 0.01]
    print(f"{TAG} Kerbe: {len(treffer)} Treffer bei Proben {treffer} (Proben {len(bk)}), KerbeYaw {bk[-1][7] if bk else None}")
    if len(treffer) < 6:
        err(f"nur {len(treffer)} wirksame Hiebe statt 6")
    alt = 0
    for n, i in enumerate(treffer[:6]):
        t0 = bk[i][0]
        nach = [x for x in bk if t0 <= x[0] <= t0 + 0.35]
        spaeter = next((x for x in bk if x[0] >= t0 + 1.0), None)
        x = next((y for y in bk if y[0] >= t0 + 0.2), bk[i])   # 0,2 s nach dem Treffer (Wiederholung/OnRep durch)
        _, leben, maxl, stufe, stufen, sichtbar = x[:6]
        soll = min(stufen, math.ceil((1.0 - leben / maxl) * stufen))
        zittern = max(y[6] for y in nach)
        print(f"{TAG} Hieb {n + 1}: Leben {leben:.1f}/{maxl:g}, KerbeStufe {stufe} (Soll {soll}), Kerbe sichtbar {sichtbar}, Zittern max {zittern:.2f}° in 0,35 s, "
              f"nach 1 s {spaeter[6] if spaeter else None}")
        if stufe != soll or stufe < 1 or stufe < alt:
            err(f"Hieb {n + 1}: KerbeStufe {stufe}, Soll {soll} (vorher {alt})")
        if not sichtbar:
            err(f"Hieb {n + 1}: Kerbe-Decal nicht sichtbar")
        if not any(y[8] for y in nach):
            err(f"Hieb {n + 1}: keine aktiven Blätter am Baum in 0,35 s")
        if zittern <= 0.3:
            err(f"Hieb {n + 1}: Baum zittert nicht (max {zittern:.2f}°)")
        if spaeter is None or spaeter[6] > 0.05:
            err(f"Hieb {n + 1}: Baum steht nach 1 s nicht wieder still ({spaeter[6] if spaeter else 'keine Probe'})")
        alt = stufe
    # Eiche 225 Leben, ~16,5 je Hieb: Stufe 2 ab dem 4. Hieb – die Kerbe muss in 6 Hieben sichtbar tiefer werden
    if alt < 2:
        err(f"Kerbe wächst nicht: nach 6 Hieben Stufe {alt}")
    if bk and abs(((bk[-1][7] + 180.0) % 360.0) - 180.0) > 10.0:
        err(f"KerbeYaw {bk[-1][7]:.1f}°, erwartet ≈ 0° (Schläger steht in −X vor dem Stamm)")


def baum_kerbe_blick():
    # Kontrollbild der Kerbe: Ich-Sicht, 2,2 m vor dem Stamm, Blick schräg nach unten auf 60 cm Höhe
    fp(True)()
    p, tl = pawn(), baum("Ash_Test_Eiche").get_actor_location()
    p.set_actor_location(unreal.Vector(tl.x - 220.0, tl.y + 40.0, p.get_actor_location().z), False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=-22.0, yaw=-8.0))


def baum_blaetter_fx(label):
    # zwei Effekt-Aufrufe 0,8 s nacheinander (schneller als der Hieb-Takt von 2,4 s): BaumHiebFxSpielen direkt – das ist, was das
    # Multicast BaumHiebFx auf jedem Rechner ausführt (Multicasts aus Python laufen nicht, Lehre 04.10.)
    def fn():
        baum("Ash_Test_Eiche").call_method("BaumHiebFxSpielen")
        st.setdefault("bl", []).append((label, blaetter_aktiv(baum("Ash_Test_Eiche"))))
    return fn


def baum_blaetter_mitte():
    # 3 s nach dem letzten Aufruf: höchstens EINE Blätter-Komponente in der Welt (die schnellen Aufrufe legen keine zweite an).
    # Sie darf noch aktiv sein: abgestellt wird 1,5 s nach dem letzten Hieb, die schon fallenden Blätter leben dann noch bis ~10 s
    # (Messung 16.10.: nach 5 und 8 s aktiv, nach 12 s fertig)
    st["bl3"] = blaetter_aktiv(baum("Ash_Test_Eiche"))


def baum_blaetter_end():
    am_baum, welt = blaetter_aktiv(baum("Ash_Test_Eiche"))
    bl, bl3 = st.pop("bl", []), st.pop("bl3", (0, 0))
    print(f"{TAG} Blätter: direkt nach den schnellen Aufrufen {bl}; 3 s nach dem letzten (am Baum, Welt) {bl3}; 12 s danach: am Baum aktiv {am_baum}, NS_FallingLeaves aktiv in der Welt {welt}")
    if not bl or not bl[-1][1][0]:
        err("schnelle Effekt-Aufrufe: keine aktiven Blätter am Baum")
    if bl3[1] > 1 or any(x[1][1] > 1 for x in bl):
        err(f"mehr als eine Blätter-Komponente aktiv ({bl}, nach 3 s {bl3})")
    if am_baum or welt:
        err(f"Blätter laufen 12 s nach dem letzten Hieb noch (am Baum {am_baum}, Welt {welt}) – Effekt endet nicht von selbst")


if PART == "baum_kerbe_bew":
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, wz_vor("Ash_Test_Eiche"))] + \
            [(t, f) for i in range(6) for t, f in ((8.5 + i * 2.4, baum_hieb), (8.65 + i * 2.4, baum_los))] + \
            [(8.4 + i * 0.05, baum_kerbe_probe) for i in range(320)] + [(22.6, baum_kerbe_blick), (23.4, nah_schuss), (24.6, baum_kerbe_end),
                                                                      (25.0, baum_blaetter_fx("1")), (25.8, baum_blaetter_fx("2")), (28.8, baum_blaetter_mitte), (37.8, baum_blaetter_end), (38.1, None)]
    STEPS.sort(key=lambda x: x[0])


# ---- Bäume fällen Task 2: Knarzen, Fall vom Schläger weg, Hindernis, Fallschaden + Umwerfen, Aufschlag, Krone weg, Beute der Krone.
# Durchläufe in einer Play-Sitzung (L_AshTests_V2 wird nie gespeichert, Hilfsobjekte nur in der Play-Kopie):
#  1. Fels + Skalierung: Ash_Test_Fichte in der Play-Kopie auf 1,5 skaliert (Foliage-Bäume sind skaliert, Review 16.10.),
#     Ash_Test_Kupfer 10 m nördlich (Vorderkante) – jenseits der unskalierten Stammlänge (9,15 m), innerhalb der skalierten (13,7 m)
#     -> Fall stoppt (FallWinkel < 86; Fels 1,6 m hoch, erster Treffer ~84°) und der Stamm steckt nicht im Fels (unskaliert fiel er
#     auf 90° durch den Fels). Der Fels-4-m-Fall (< 80) war Task 2 Runde 0 (69°).
#  2. Eiche (auf 1,1 skaliert) + Wolf: Wolf (DebugSpawner) 22 m nördlich, also nahe der skalierten Spitze (23 m; unskaliert endet der
#     Stamm bei 21 m), Spieler südlich -> Eiche liegt nach Norden, Wolf verliert 20–30 % und wird umgeworfen, Spieler behält volles
#     Leben, Stumpf sichtbar, Krone ausgeblendet, Beute der Krone liegt an der Krone.
# Die Foliage-Eiche 14 m nördlich (Raum „Foliage“) bekommt in der Play-Kopie keine Kollision – sonst stoppt sie den Fall (richtig so,
# aber nicht dieser Durchlauf). Leben der Bäume wird auf 1 gesetzt (ein Hieb fällt).
def bf_stamm(b):
    return next((c for c in b.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "Stamm"), None)


def bf_kapsel(b):
    # Kollision des liegenden Stamms: Kapsel „StammKollision“ entlang der Stammachse (Abschluss-Review: Modell-Kollision bleibt aus)
    return next((c for c in b.get_components_by_class(unreal.CapsuleComponent) if c.get_name() == "StammKollision"), None)


def bf_log(b):
    # astloser liegender Stamm (Task 6 Fix 2): Instanzen-Bauteil „StammLog“, Kind von Stamm
    return next((c for c in b.get_components_by_class(unreal.InstancedStaticMeshComponent) if c.get_name() == "StammLog"), None)


def bf_log_pruef(b, label):
    # hat der Baum ein Stamm-Modell (StammLiegendMesh): StammLog sichtbar, alle Stücke da, liegt genau wie die Kapsel StammKollision
    # (Mitte und Länge), der ganze Baum im Stamm ausgeblendet. Ohne Modell (Fichte): StammLog unsichtbar
    lg, mesh = bf_log(b), b.get_editor_property("StammLiegendMesh")
    if not mesh:
        if lg and lg.is_visible():
            err(f"{label}: StammLog sichtbar ohne StammLiegendMesh")
        return
    soll, k, s = len(b.get_editor_property("StammLiegendTeile")), bf_kapsel(b), bf_stamm(b)
    n = lg.get_instance_count() if lg else 0
    mats = [s.get_material(i).get_name() if s.get_material(i) else None for i in range(s.get_num_materials())]
    o, ext, _ = unreal.SystemLibrary.get_component_bounds(lg) if lg else (unreal.Vector(), unreal.Vector(), 0.0)
    u, kl = k.get_up_vector(), 2.0 * k.get_scaled_capsule_half_height()
    log_l = 2.0 * (abs(u.x) * ext.x + abs(u.y) * ext.y + abs(u.z) * ext.z)
    abw = (o - k.get_world_location()).length()
    print(f"{TAG} {label}: liegender Stamm {mesh.get_name()} sichtbar {bool(lg and lg.is_visible())}, Stücke {n}/{soll}, Länge {log_l:.0f} cm (Kapsel {kl:.0f}), "
          f"Mitte {abw:.0f} cm neben der Kapsel, Baum-Plätze ausgeblendet {sum(m == 'M_AshUnsichtbar' for m in mats)}/{len(mats)}")
    if not lg or not lg.is_visible() or n != soll or n < 1:
        err(f"{label}: astloser Stamm fehlt (sichtbar {bool(lg and lg.is_visible())}, Stücke {n}/{soll})")
    elif not 0.85 <= log_l / max(kl, 1.0) <= 1.25 or abw > 0.1 * kl + 50.0:
        err(f"{label}: astloser Stamm liegt nicht wie die Kapsel (Länge {log_l:.0f}/{kl:.0f} cm, Mitte {abw:.0f} cm daneben)")
    if any(m != "M_AshUnsichtbar" for m in mats):
        err(f"{label}: Baum-Modell (Äste) noch sichtbar ({mats})")
    if lg and lg.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION:
        err(f"{label}: StammLog kollidiert (fest sein soll nur die Kapsel StammKollision)")


def bf_kollidiert(b):
    return any(c and c.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION for c in (bf_stamm(b), bf_kapsel(b)))


def bf_lage(b):
    # Neigung des Stamms aus der Senkrechten (Grad) und Himmelsrichtung, in die die Spitze zeigt
    import math
    s = bf_stamm(b)
    if not s or not s.is_visible():
        return 0.0, None
    u = s.get_up_vector()
    return math.degrees(math.acos(max(-1.0, min(1.0, u.z)))), math.degrees(math.atan2(u.y, u.x))


def bf_leben(b, ziel):
    # Leben (Durability, an Instanzen nicht setzbar) per HitTree mit dem Controller des Spielers auf `ziel` bringen
    b.call_method("HitTree", (b.get_actor_location() + unreal.Vector(-40.0, 0.0, 100.0), float(b.get_editor_property("Durability")) - ziel, pawn().get_controller()))


def bf_vorbereiten():
    w = world()
    for f in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
        f.set_actor_enable_collision(False)
    baum("Ash_Test_Fichte").set_actor_scale3d(unreal.Vector(1.5, 1.5, 1.5))
    baum("Ash_Test_Eiche").set_actor_scale3d(unreal.Vector(1.1, 1.1, 1.1))
    fi = baum("Ash_Test_Fichte").get_actor_location()
    # Kupfer: Mitte 172 cm hinter der Vorderkante (Ausmaß ±172 cm, Fels 1,6 m hoch)
    baum("Ash_Test_Kupfer").set_actor_location(unreal.Vector(fi.x + 1172.0, fi.y, fi.z), False, True)
    sp = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name() == "BP_AshDebugSpawner_C")
    ei = baum("Ash_Test_Eiche").get_actor_location()
    r = sp.call_method("DebugSpawn", (0, unreal.Vector(ei.x + 2200.0, ei.y, ei.z + 100.0)))
    wolf = r[0] if isinstance(r, tuple) else r
    # Wolf soll stehen bleiben (nicht zum Spieler laufen): Verhaltensbaum anhalten. Der Controller bleibt – ohne ihn bewegt die
    # Figuren-Bewegung nichts, auch kein Umwerfen (CanAttack lässt sich an Instanzen nicht setzen)
    br = wolf.get_controller().get_editor_property("brain_component")
    if br:
        br.stop_logic("Prüfung Baum")
    st["bf_wolf"], st["bf_wolf_ort"] = wolf, wolf.get_actor_location()
    for n in ("Ash_Test_Fichte", "Ash_Test_Eiche"):
        b = baum(n)
        wz_vor(n)()   # Kerbe auf der Spielerseite (erster Treffer legt KerbeYaw fest)
        bf_leben(b, 1.0)
    p = pawn()
    st["bf_spieler"] = (p.get_editor_property("Health"), p.get_editor_property("MaxHealth"))
    print(f"{TAG} vorbereitet: Kupfer vor der Fichte, Wolf {wolf.get_name()} bei {wolf.get_actor_location()}, Leben Wolf {wolf.get_editor_property('Health')}/{wolf.get_editor_property('MaxHealth')}, Spieler {st['bf_spieler']}")


def bf_probe(name):
    def fn():
        b = baum(name)
        neig, yaw = bf_lage(b)
        wolf = st.get("bf_wolf")
        # Wolf bis zum Aufschlag der Eiche an seinem Platz unter dem Baum halten (seine KI läuft sonst zum Spieler oder streunt)
        if wolf and not baum("Ash_Test_Eiche").get_editor_property("Liegt"):
            wolf.set_actor_location(st["bf_wolf_ort"], False, True)
            wolf.get_movement_component().stop_movement_immediately()
        st.setdefault("bf_" + name, []).append((unreal.GameplayStatics.get_time_seconds(world()), float(b.get_editor_property("FallStart")), bool(b.get_editor_property("Liegt")),
                                                float(b.get_editor_property("FallWinkel")), neig, yaw, bool(b.get_editor_property("Destructed")),
                                                wolf.get_velocity().z if wolf else 0.0, wolf.get_editor_property("Health") if wolf else 0.0, wolf.get_actor_location() if wolf else None,
                                                pawn().get_editor_property("Health")))
    return fn


def bf_fels_end():
    b, pr = baum("Ash_Test_Fichte"), st.get("bf_Ash_Test_Fichte", [])
    liegt = [x for x in pr if x[2]]
    print(f"{TAG} Fels: FallStart {pr[-1][1] if pr else None}, Liegt ab Probe {pr.index(liegt[0]) if liegt else None}, FallWinkel {pr[-1][3] if pr else None}, Neigung {pr[-1][4] if pr else None}")
    if not liegt:
        return err("Fichte liegt nicht (Liegt nie true)")
    fw, neig = liegt[-1][3], liegt[-1][4]
    if not fw < 86.0:
        err(f"Fels: FallWinkel {fw:.1f}, erwartet < 86 (Kupfer 10 m vor der auf 1,5 skalierten Fichte)")
    if abs(neig - fw) > 3.0:
        err(f"Fels: Stamm-Neigung {neig:.1f}° passt nicht zum FallWinkel {fw:.1f}°")
    # Stamm durchdringt den Fels nicht: dünne Kugel (20 cm) entlang der Stammachse vom Fuß bis zur Spitze darf den Fels nicht treffen
    s, sk = bf_stamm(b), b.get_actor_scale3d().z
    kh = float(b.get_editor_property("KerbeHoehe"))
    fuss = b.get_actor_location() + unreal.Vector(0.0, 0.0, kh * sk)
    u = s.get_up_vector()
    laenge = (b.get_editor_property("DefaultMesh").get_bounding_box().max.z - kh) * sk
    hit = unreal.SystemLibrary.sphere_trace_single(world(), fuss + u * 150.0, fuss + u * laenge, 20.0, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [b], unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    print(f"{TAG} Fels: Achse frei? {'Treffer ' + t[9].get_actor_label() if t and t[9] else 'frei'} (Skalierung {sk:g}, Stammlänge ab Fuß {laenge:.0f} cm)")
    if t and t[9] and t[9].get_actor_label() == "Ash_Test_Kupfer":
        err("Fels: Stamm steckt im Kupfer")


def bf_beute(b, griff, mitte, label, radius=600.0):
    # Boden-Gegenstände dieser Beute-Zeile im waagerechten Umkreis um `mitte`. Pflicht nur, wenn die Zeile einen 100-%-Eintrag hat
    # (heute: _DestructTop der Eiche nur 75 %/50 % -> Zufall; Task 3 stellt _DestructTop auf Ash_Stick 100 %, leert _Destruct)
    zeile = str(b.get_editor_property(griff).row_name)
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
    r = next((x for x in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt)) if x["Name"] == zeile), None)
    teile = {}
    for i in (r["LootItems"] if r else []):
        teile[i["ItemHandle"]["RowName"]] = max(teile.get(i["ItemHandle"]["RowName"], 0.0), i["LootChance"])
    beute = {}
    for it in unreal.GameplayStatics.get_all_actors_of_class(world(), BP_ITEM):
        d = it.get_actor_location() - mitte
        z = str(it.get_editor_property("ItemHandle").row_name)
        if (d.x * d.x + d.y * d.y) ** 0.5 <= radius and z in teile:
            beute[z] = beute.get(z, 0) + int(it.get_editor_property("Amount"))
    sicher = any(c >= 1.0 for c in teile.values())
    print(f"{TAG} Beute {label} ({zeile} {teile}) um {mitte}: {beute}{'' if sicher else ' (nur Zufallsanteile, nicht Pflicht)'}")
    if sicher and not beute:
        err(f"keine Beute an {label} ({zeile})")


def bf_eiche_end():
    b, pr = baum("Ash_Test_Eiche"), st.get("bf_Ash_Test_Eiche", [])
    liegt = [i for i, x in enumerate(pr) if x[2]]
    fall = [x for x in pr if x[1] > 0.0]
    print(f"{TAG} Eiche: Proben {len(pr)}, Fall ab {fall[0][0] if fall else None} (FallStart {fall[0][1] if fall else None}), Liegt ab {pr[liegt[0]][0] if liegt else None}")
    if not liegt:
        return err("Eiche liegt nicht (Liegt nie true)")
    x = pr[liegt[-1]]
    neig, yaw = x[4], x[5]
    print(f"{TAG} Eiche: Neigung {neig:.1f}°, Richtung {yaw}, FallWinkel {x[3]:.1f}, Zeit Fall-Start -> Liegt {pr[liegt[0]][0] - fall[0][1]:.2f} s")
    if not 80.0 <= neig <= 95.0:
        err(f"Eiche: Neigung {neig:.1f}°, erwartet 80–95")
    if yaw is None or abs(((yaw + 180.0) % 360.0) - 180.0) > 20.0:
        err(f"Eiche: Fallrichtung {yaw}°, erwartet Norden (0 ± 20°, vom Spieler im Süden weg)")
    if pr[liegt[0]][0] - fall[0][1] > float(b.get_editor_property("FallDauer")) + 0.3 + 0.15:
        err("Eiche: liegt nicht nach FallDauer + 0,3 s")
    sm = baum_stamm(b)
    if sm.get_editor_property("static_mesh") != b.get_editor_property("CuttedMesh") or not sm.is_visible():
        err(f"Stumpf nicht sichtbar (StaticMesh {sm.get_editor_property('static_mesh')})")
    s = bf_stamm(b)
    slots = list(b.get_editor_property("KroneSlots"))
    mats = [s.get_material(i).get_name() if s.get_material(i) else None for i in range(s.get_num_materials())]
    print(f"{TAG} Krone: Slots {slots}, Materialien Stamm {mats}")
    if not slots or any(mats[i] != "M_AshUnsichtbar" for i in slots):
        err(f"Krone nicht ausgeblendet ({mats})")
    if any(mats[i] == "M_AshUnsichtbar" for i in range(len(mats)) if i not in slots):
        err("Stamm-Material ausgeblendet")
    bf_log_pruef(b, "Eiche")
    # Beute am liegenden Baum: Krone (_DestructTop, Kronenmitte = 3/4 der Höhe) und Stamm (_Destruct, Stammmitte = 0,35 der Höhe)
    u, h = s.get_up_vector(), b.get_editor_property("DefaultMesh").get_bounding_box().max.z * b.get_actor_scale3d().z
    bf_beute(b, "DestructTopLootHandle", b.get_actor_location() + u * (0.75 * h), "Krone")
    bf_beute(b, "DestructLootHandle", b.get_actor_location() + u * (0.35 * h), "Stamm")
    wolf = st.get("bf_wolf")
    w0 = next((y for y in pr if y[8]), None)
    hp0, mx = (w0[8] if w0 else 0.0), wolf.get_editor_property("MaxHealth")
    weg = (hp0 - wolf.get_editor_property("Health")) / mx if mx else 0.0
    wz = [y[7] for y in pr[liegt[0]:liegt[0] + 6]]
    print(f"{TAG} Wolf: Leben {hp0:.0f} -> {wolf.get_editor_property('Health'):.0f} / {mx:.0f} ({weg * 100:.0f} %), Z-Tempo nach dem Aufschlag {[round(v) for v in wz]}")
    if not 0.2 <= weg <= 0.3:
        err(f"Wolf verliert {weg * 100:.0f} % statt 20–30 %")
    if max(wz, default=0.0) < 100.0:
        err("Wolf wird nicht umgeworfen (kein Aufwärts-Tempo nach dem Aufschlag)")
    verlauf = [(round(y[0], 1), y[10]) for z in (st.get("bf_Ash_Test_Fichte", []), pr) for i, y in enumerate(z) if i == 0 or y[10] != z[i - 1][10]]
    print(f"{TAG} Spieler-Leben (Zeit, Leben) bei Änderung: {verlauf}")
    hp, mxp = pawn().get_editor_property("Health"), pawn().get_editor_property("MaxHealth")
    print(f"{TAG} Spieler: Leben {hp:.0f}/{mxp:.0f} (vorher {st['bf_spieler']})")
    if hp < st["bf_spieler"][0] - 0.5:
        err(f"Spieler (südlich) verliert Leben: {st['bf_spieler'][0]:.0f} -> {hp:.0f}")


def bf_krone_frei():
    # Abschluss-Review: die ausgeblendete Krone darf keine unsichtbare Wand sein. Die Spielerkapsel (Profil Pawn, wie beim Laufen) geht
    # 1,5 m neben dem liegenden Stamm parallel von der Stammmitte bis 2 m über die Spitze – durch die Fläche, wo die Krone lag – und darf
    # die Eiche nicht treffen; quer über den Stamm bei 30 % der Länge muss sie anstoßen (Stamm bleibt fest). Dazu: Modell-Kollision des
    # Stamms aus, Kapsel StammKollision an
    b, p = baum("Ash_Test_Eiche"), pawn()
    s, k = bf_stamm(b), bf_kapsel(b)
    print(f"{TAG} Kollision liegende Eiche: Stamm {s.get_collision_enabled() if s else None}, Kapsel {k.get_collision_enabled() if k else None} "
          f"{k.get_collision_profile_name() if k else ''} Halbmesser {k.get_scaled_capsule_radius() if k else 0:.0f} halbe Länge {k.get_scaled_capsule_half_height() if k else 0:.0f}")
    if not s or s.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION:
        err("Krone: Modell-Kollision des liegenden Stamms an (ausgeblendete Krone = unsichtbare Wand)")
    if not k or k.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION:
        return err("Krone: Kapsel StammKollision fehlt oder ohne Kollision (Stamm nicht fest)")
    cap = p.get_component_by_class(unreal.CapsuleComponent)
    r, hh = cap.get_scaled_capsule_radius(), cap.get_scaled_capsule_half_height()
    sk, kh = b.get_actor_scale3d().z, float(b.get_editor_property("KerbeHoehe"))
    u = s.get_up_vector()
    u = unreal.Vector(u.x, u.y, 0.0) * (1.0 / max((u.x * u.x + u.y * u.y) ** 0.5, 0.001))
    seite = unreal.Vector(-u.y, u.x, 0.0)
    fuss = b.get_actor_location() + unreal.Vector(0.0, 0.0, hh + 5.0)
    laenge = (b.get_editor_property("DefaultMesh").get_bounding_box().max.z - kh) * sk
    ign = [p] + ([st["bf_wolf"]] if st.get("bf_wolf") else [])

    def eiche_im_weg(a, e):
        res = unreal.SystemLibrary.capsule_trace_multi_by_profile(world(), a, e, r, hh, "Pawn", False, ign, unreal.DrawDebugTrace.NONE, True)
        hits = (res[1] if isinstance(res, tuple) else res) or []
        return [h.to_tuple()[10].get_name() for h in hits if h.to_tuple()[9] == b and h.to_tuple()[10]]
    krone = eiche_im_weg(fuss + u * (0.5 * laenge) + seite * 150.0, fuss + u * (laenge + 200.0) + seite * 150.0)
    quer = eiche_im_weg(fuss + u * (0.3 * laenge) + seite * 300.0, fuss + u * (0.3 * laenge) - seite * 300.0)
    print(f"{TAG} Krone: Gang durch die Kronenfläche trifft {krone or 'nichts'}; Gang quer über den Stamm trifft {quer or 'nichts'}")
    if krone:
        err(f"Krone: unsichtbare Wand – Gang durch die Kronenfläche stößt an {krone}")
    if "StammKollision" not in quer:
        err(f"Krone: Gang quer über den liegenden Stamm stößt nicht an der Kapsel an ({quer})")


def bf_blick():
    # Kontrollbild: liegende Eiche von der Seite (Spieler 2 m südlich, 6 m westlich des Stumpfs, Blick nach Nordost auf Stumpf + Stamm)
    p, tl = pawn(), baum("Ash_Test_Eiche").get_actor_location()
    p.set_actor_location(unreal.Vector(tl.x - 200.0, tl.y - 600.0, p.get_actor_location().z), False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=-10.0, yaw=35.0))


if PART == "baum_fall_bew":
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (7.5, bf_vorbereiten), (8.0, wz_vor("Ash_Test_Fichte")), (8.5, swing), (8.65, swing_release)] + \
            [(8.6 + i * 0.1, bf_probe("Ash_Test_Fichte")) for i in range(44)] + [(13.1, bf_fels_end),
             (13.3, wz_vor("Ash_Test_Eiche")), (13.6, swing), (13.75, swing_release)] + \
            [(13.7 + i * 0.1, bf_probe("Ash_Test_Eiche")) for i in range(50)] + [(18.8, bf_eiche_end), (18.9, bf_krone_frei), (19.0, bf_blick), (19.8, nah_schuss), (20.6, None)]
    STEPS.sort(key=lambda x: x[0])


# ---- Task 2 Mehrspieler (Review Focus 1; ListenServer, 2 Fenster, nur mit Bildschirm an, ≤ 1 Lauf je Sitzung): der Wirt hackt von
# Westen (echter Beil-Hieb), dann trifft der Gast von Süden (HitTree mit seinem Controller auf dem Server – Python-Aufrufketten senden
# keine RPCs, Lehre 7e; der Fall selbst läuft über replizierte Werte und BP-Takte). Erwartet: jeder Treffer zählt einmal, Fall genau
# einmal, Richtung vom letzten Schläger (Gast, Süden -> Norden), Gast sieht den liegenden Stamm, Stumpf und die ausgeblendete Krone.
def bk_vor():
    w = world()
    for f in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
        f.set_actor_enable_collision(False)
    b = baum("Ash_Test_Eiche")
    tl = b.get_actor_location()
    p = pawn()
    p.set_actor_location(unreal.Vector(tl.x, tl.y - 120.0, p.get_actor_location().z), False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0))
    p.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0), False)
    p.call_method("ChangeEnergy", (1000.0, False))
    gpc = unreal.GameplayStatics.get_player_controller(w, 1)
    gp = gpc.get_controlled_pawn()
    gp.set_actor_location(unreal.Vector(tl.x - 200.0, tl.y, p.get_actor_location().z), False, True)
    st["bk_gast"] = gpc
    bf_leben(b, 25.0)
    st["bk"] = [("vorher", round(float(b.get_editor_property("Durability")), 1))]


def bk_merk(label):
    def fn():
        b = baum("Ash_Test_Eiche")
        st["bk"].append((label, round(float(b.get_editor_property("Durability")), 1), bool(b.get_editor_property("Destructed")), round(float(b.get_editor_property("FallStart")), 2),
                         round(float(b.get_editor_property("FallYaw")), 1), int(b.get_editor_property("KerbeStufe"))))
    return fn


def bk_gast_hieb(schaden):
    def fn():
        b = baum("Ash_Test_Eiche")
        b.call_method("HitTree", (b.get_actor_location() + unreal.Vector(-40.0, 0.0, 100.0), schaden, st["bk_gast"]))
    return fn


def bk_end():
    rows = st.pop("bk", [])
    print(f"{TAG} koop Baum: {rows}")
    d = {r[0]: r for r in rows}
    wirt, gast, danach = d.get("wirt"), d.get("gast"), d.get("danach")
    if not wirt or not 25.0 - 19.5 <= wirt[1] <= 25.0 - 13.0 or wirt[2]:
        err(f"Wirt-Hieb zählt nicht genau einmal (Leben {wirt[1] if wirt else None}, erwartet 25 − 13..19)")
    if not gast or not gast[2] or gast[3] <= 0.0:
        return err("Gast-Hieb fällt den Baum nicht")
    if abs(((gast[4] + 180.0) % 360.0) - 180.0) > 20.0:
        err(f"Fallrichtung {gast[4]}° – erwartet vom letzten Schläger (Gast im Süden) weg nach Norden (0°), nicht vom Wirt (90°)")
    if not danach or danach[3] != gast[3]:
        err(f"Fall nicht genau einmal: FallStart {gast[3]} -> {danach[3] if danach else None}")
    gw = guest_world()
    gb = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor) if a.get_actor_label() == "Ash_Test_Eiche"), None) if gw else None
    if not gb:
        return err("Eiche im Gast-Fenster nicht gefunden")
    neig, yaw = bf_lage(gb)
    s, sm = bf_stamm(gb), baum_stamm(gb)
    slots = list(gb.get_editor_property("KroneSlots"))
    mats = [s.get_material(i).get_name() if s.get_material(i) else None for i in range(s.get_num_materials())]
    print(f"{TAG} Gast sieht: Liegt {gb.get_editor_property('Liegt')}, Neigung {neig:.1f}°, Richtung {yaw}, Stumpf {sm.get_editor_property('static_mesh').get_name() if sm.get_editor_property('static_mesh') else None}, Krone {mats}")
    if not gb.get_editor_property("Liegt") or not 80.0 <= neig <= 95.0 or yaw is None or abs(((yaw + 180.0) % 360.0) - 180.0) > 20.0:
        err(f"Gast: Stamm liegt nicht richtig (Liegt {gb.get_editor_property('Liegt')}, Neigung {neig:.1f}, Richtung {yaw})")
    if sm.get_editor_property("static_mesh") != gb.get_editor_property("CuttedMesh"):
        err("Gast: Stumpf fehlt")
    if not slots or any(mats[i] != "M_AshUnsichtbar" for i in slots):
        err("Gast: Krone nicht ausgeblendet")


if PART == "baum_fall_koop_bew":
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (7.5, bk_vor), (8.0, swing), (8.15, swing_release), (9.6, bk_merk("wirt")),
             (9.8, bk_gast_hieb(30.0)), (9.9, bk_merk("gast")), (14.0, bk_gast_hieb(5.0)), (14.1, bk_merk("danach")), (14.5, bk_end), (15.0, None)]


# ---- Bäume fällen Task 3: liegenden Stamm mit echten Beil-Hieben in Stücke hacken, Holz fällt auf den Boden, besseres Beil = mehr Holz.
# Eiche und Fichte werden per HitTree (Controller des Spielers, Spieler südlich) gefällt und liegen nach Norden. Eiche: Steinbeil,
# Fichte: Stahlbeil (Tool_SteelHatchet). Der Spieler steht 1 m neben dem liegenden Stamm (2,5 m vom Fuß), Blick schräg nach unten.
# Je Hieb wird ESRPGs Treffer-Strahl (TraceDealDamage: Kasten 0/30/10 von der Kapselmitte zum Blickpunkt + 10 m, Kanal Sicht; zählt nur
# bis Nahkampf-Reichweite waagerecht und 80 cm Höhenunterschied) nachgerechnet und geloggt – Beleg, was der Schlag trifft.
# Erwartet: RestStuecke Stuecke -> 0 (nach Stammlänge: Eiche groß 4, Fichte mittel 3), nach jedem Stück neues Holz am Boden (Inventar unverändert), am Ende Stamm unsichtbar ohne Kollision,
# Stumpf bleibt (auch nach Riesen-Treffern, kein FullyDestructed); Stahlbeil: Faktor > 1 und weniger Hiebe je Stück als das Steinbeil.
ZL_HOLZ = {"Ash_Test_Eiche": "Ash_Wood_Oak", "Ash_Test_Fichte": "Component_Wood"}


def zl_wert(b, n):
    try:
        return b.get_editor_property(n)
    except Exception:
        return None   # vor dem Bau (TDD rot) gibt es die Variablen noch nicht


def zl_holz_boden(row):
    return sum(int(it.get_editor_property("Amount")) for it in unreal.GameplayStatics.get_all_actors_of_class(world(), BP_ITEM)
               if str(it.get_editor_property("ItemHandle").row_name) == row)


def zl_vor():
    for f in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.InstancedFoliageActor):
        f.set_actor_enable_collision(False)   # Foliage-Eiche 14 m nördlich würde den Fall stoppen (wie baum_fall_bew)
    st["zl_inv"] = {r: inv_zahl(r) for r in ZL_HOLZ.values()}
    for n in ZL_HOLZ:
        wz_vor(n)()
        bf_leben(baum(n), 0.0)
    print(f"{TAG} gefällt (Destructed, FallWinkel): {[(n, bool(baum(n).get_editor_property('Destructed')), baum(n).get_editor_property('FallWinkel')) for n in ZL_HOLZ]}, Inventar {st['zl_inv']}")


def zl_stand(name, pitch=-55.0):
    # wie ein Spieler, der an den Stamm herangeht: 2 m neben der liegenden Stammachse (2,5 m vom Fuß) hinstellen und quer auf die Achse
    # zuschieben, bis die Kapsel am Stamm anstößt (Abfrage mit Kollision); Blick quer und schräg nach unten auf den Stamm.
    # Steil nach unten (-55°): ESRPGs Strahl startet in der Kapselmitte (~92 cm hoch); die liegende Test-Fichte hat eine Kollisionskapsel
    # von nur 15 cm Halbmesser, 21 cm unter der Stammachse (Modell) -> liegt 24–54 cm hoch; bei -35° ging der Strahl darüber weg (16.10.)
    import math
    b, p = baum(name), pawn()
    u = bf_stamm(b).get_up_vector()
    sk = b.get_actor_scale3d().z
    fuss = b.get_actor_location() + unreal.Vector(0.0, 0.0, float(b.get_editor_property("KerbeHoehe")) * sk)
    seite = unreal.Vector(-u.y, u.x, 0.0)
    seite = seite * (1.0 / max(seite.length(), 0.001))
    ort, z = fuss + u * 250.0, p.get_actor_location().z
    p.set_actor_location(unreal.Vector(ort.x - seite.x * 200.0, ort.y - seite.y * 200.0, z), False, True)
    p.set_actor_location(unreal.Vector(ort.x, ort.y, z), True, False)
    st["zl_abstand"] = round(abs((p.get_actor_location() - fuss).dot(seite)))   # Kapselmitte–Stammachse nach dem Anstoßen
    yaw = math.degrees(math.atan2(seite.y, seite.x))
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    p.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False)
    p.call_method("ChangeEnergy", (1000.0, False))


def zl_strahl(name):
    # ESRPG TraceDealDamage nachgerechnet: was träfe der Schlag jetzt?
    p = pawn()
    pcm = unreal.GameplayStatics.get_player_camera_manager(world(), 0)
    rot = pcm.get_camera_rotation()
    start, end = p.get_actor_location(), pcm.get_camera_location() + unreal.MathLibrary.get_forward_vector(rot) * 1000.0
    hit = unreal.SystemLibrary.box_trace_single(world(), start, end, unreal.Vector(0.0, 30.0, 10.0), rot, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [p], unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    hand = zl_wert(p, "UsableItemActor")
    if "zl_reichweite" not in st:
        try:
            st["zl_reichweite"] = p.call_method("GetMeleeAttackRange")
        except Exception as e:
            st["zl_reichweite"] = f"nicht lesbar ({e})"
        print(f"{TAG} Nahkampf-Reichweite (ESRPG GetMeleeAttackRange) {st['zl_reichweite']}")
    if not t or not t[9]:
        return (name, "nichts", hand.get_class().get_name() if hand else None)
    d = t[4] - start   # Location
    return (name, t[9].get_actor_label(), t[10].get_name() if t[10] else None, round((d.x * d.x + d.y * d.y) ** 0.5), round(d.z), hand.get_class().get_name() if hand else None)


def zl_hieb(name):
    def fn():
        b = baum(name)
        st["zl_los"] = bool(b.get_editor_property("Liegt")) and (zl_wert(b, "RestStuecke") or 0) > 0 or zl_wert(b, "RestStuecke") is None
        if st["zl_los"]:
            zl_stand(name)
            st.setdefault("zl_strahl", []).append(zl_strahl(name) + (st.pop("zl_abstand", None),))
            swing()
    return fn


def zl_los():
    if st.get("zl_los"):
        swing_release()


def zl_neu_lage(name):
    # neu aufgetauchte Holz-Gegenstände: Lage entlang des liegenden Stamms als Anteil der Stammlänge (0 = Fuß, 1 = Spitze)
    b = baum(name)
    items = [it for it in unreal.GameplayStatics.get_all_actors_of_class(world(), BP_ITEM) if str(it.get_editor_property("ItemHandle").row_name) == ZL_HOLZ[name]]
    alt = st.get("zl_seen_" + name, set())
    st["zl_seen_" + name] = {it.get_name() for it in items}
    s, sk = bf_stamm(b), b.get_actor_scale3d().z
    kh = float(b.get_editor_property("KerbeHoehe"))
    fuss = b.get_actor_location() + unreal.Vector(0.0, 0.0, kh * sk)
    laenge = (b.get_editor_property("DefaultMesh").get_bounding_box().max.z - kh) * sk
    return [round((it.get_actor_location() - fuss).dot(s.get_up_vector()) / laenge, 2) for it in items if it.get_name() not in alt]


def zl_probe(name):
    def fn():
        b = baum(name)
        holz = zl_holz_boden(ZL_HOLZ[name])
        st.setdefault("zl_" + name, []).append((round(unreal.GameplayStatics.get_time_seconds(world()), 2), zl_wert(b, "RestStuecke"), zl_wert(b, "StueckLeben"),
                                                zl_wert(b, "LetzterFaktor"), holz, round(float(b.get_editor_property("Durability")), 1), zl_neu_lage(name)))
    return fn


def zl_auswerten(name):
    # -> Hiebe je Stück (Liste) oder None
    pr = st.get("zl_" + name, [])
    pr = pr[next((i for i, x in enumerate(pr) if x[1]), 0):]   # ab dem Aufschlag (RestStuecke gesetzt)
    print(f"{TAG} {name}: Proben (Zeit, RestStuecke, StueckLeben, Faktor, Holz am Boden, Durability) Anfang {pr[:1]}, Ende {pr[-1:]}")
    if not pr or pr[0][1] is None:
        dur = sorted({x[5] for x in pr})
        err(f"{name}: RestStuecke fehlt (nicht gebaut); Durability am liegenden Stamm während der Hiebe {dur}")
        return None
    folge, hiebe, je_stueck = [pr[0][1]], 0, []
    for i in range(1, len(pr)):
        a, x = pr[i - 1], pr[i]
        if x[1] < a[1]:
            hiebe += 1
            je_stueck.append(hiebe)
            hiebe = 0
            folge.append(x[1])
            nach = max(y[4] for y in pr[i:i + 10])
            lage, soll = x[6], (a[1] - 0.5) / pr[0][1]   # Mitte des Abschnitts, oberster zuerst
            print(f"{TAG} {name}: Stück fertig bei {x[0]} s ({a[1]} -> {x[1]}), Holz am Boden {a[4]} -> {nach}, Faktor {x[3]}, neues Holz bei {lage} der Stammlänge (Soll {soll:.2f})")
            if nach <= a[4]:
                err(f"{name}: nach Stück {len(je_stueck)} kein neues {ZL_HOLZ[name]} am Boden")
            elif not lage or abs(sum(lage) / len(lage) - soll) > 0.15:
                err(f"{name}: Holz von Stück {len(je_stueck)} nicht an der Stückmitte ({lage}, Soll {soll:.2f})")
        elif x[2] < a[2] - 0.01:
            hiebe += 1
    print(f"{TAG} {name}: RestStuecke {folge}, Hiebe je Stück {je_stueck}, Faktor max {max((y[3] or 0.0) for y in pr):.2f}")
    b = baum(name)
    # Stückzahl nach Stammlänge (Abschluss-Review): Größe wie das Leben in baum_setup.py werte (Modellhöhe < 10 m jung, < 20 m mittel)
    bb = b.get_editor_property("DefaultMesh").get_bounding_box()
    h = bb.max.z - bb.min.z
    soll = 2 if h < 1000.0 else 3 if h < 2000.0 else 4
    print(f"{TAG} {name}: Modellhöhe {h:.0f} cm -> Stuecke soll {soll}, ist {zl_wert(b, 'Stuecke')}")
    if zl_wert(b, "Stuecke") != soll or folge != list(range(soll, -1, -1)):
        err(f"{name}: Stuecke {zl_wert(b, 'Stuecke')}, RestStuecke {folge}, erwartet {soll} -> 0 (nach Stammlänge)")
    s, sm = bf_stamm(b), baum_stamm(b)
    if s.is_visible() or bf_kollidiert(b):
        err(f"{name}: Stamm nach dem letzten Stück noch sichtbar/kollidierend")
    if bf_log(b) and bf_log(b).is_visible():
        err(f"{name}: astloser Stamm (StammLog) nach dem letzten Stück noch sichtbar")
    if sm.get_editor_property("static_mesh") != b.get_editor_property("CuttedMesh") or not sm.is_visible():
        err(f"{name}: Stumpf weg")
    return je_stueck


def zl_end():
    rows = {r: inv_zahl(r) for r in ZL_HOLZ.values()}
    print(f"{TAG} Strahl je Hieb (Baum, getroffen, Bauteil, waagerecht cm, Höhe cm, Hand, Abstand zur Stammachse cm): {st.pop('zl_strahl', [])}")
    stein, stahl = zl_auswerten("Ash_Test_Eiche"), zl_auswerten("Ash_Test_Fichte")
    if stein and stahl:
        ms, mt = sum(stein) / len(stein), sum(stahl) / len(stahl)
        fk = max((y[3] or 0.0) for y in st["zl_Ash_Test_Fichte"])
        print(f"{TAG} Hiebe je Stück: Steinbeil {ms:.2f}, Stahlbeil {mt:.2f}; Faktor Stahlbeil {fk:.2f}")
        if not fk > 1.0:
            err(f"Stahlbeil: Faktor {fk:.2f}, erwartet > 1")
        if not mt < ms:
            err("Stahlbeil braucht nicht weniger Hiebe je Stück als das Steinbeil")
    if rows != st["zl_inv"]:
        err(f"Inventar verändert: {st['zl_inv']} -> {rows}")
    # Stumpf bleibt immer: Riesen-Treffer und Ausgraben am Stumpf wirken nicht (ESRPG FullyDestructTree würde den Actor zerstören)
    b = baum("Ash_Test_Eiche")
    for _ in range(2):
        bf_leben(b, -10000.0)
    try:
        b.call_method("TryToDig_BPI", (pawn().get_controller(), 100.0))
    except Exception as e:
        print(f"{TAG} TryToDig_BPI nicht aufrufbar: {e}")
    st["zl_stumpf"] = b


def zl_stumpf_da():
    # einen Takt später: DestroyActor aus FullyDestructTree wäre jetzt durch
    b = st.pop("zl_stumpf", None)
    if not b or not unreal.SystemLibrary.is_valid(b) or b.is_actor_being_destroyed():
        return err("Eiche (Stumpf) nach Riesen-Treffern/Ausgraben zerstört (FullyDestructTree wirkt)")
    print(f"{TAG} Stumpf nach Riesen-Treffern + Ausgraben: FullyDestructed {b.get_editor_property('FullyDestructed')}, Stumpf {baum_stamm(b).get_editor_property('static_mesh')}")
    if b.get_editor_property("FullyDestructed") or baum_stamm(b).get_editor_property("static_mesh") != b.get_editor_property("CuttedMesh"):
        err("Stumpf lässt sich entfernen (FullyDestructTree wirkt)")


if PART == "baum_zerlegen_bew":
    # Fall ~3,5 s (0,8 Knarzen + 2,4 Fall + Nachfedern); Steinbeil ~16,5 je Hieb -> 3 Hiebe je Stück (40), Stahlbeil ~35 -> 1–2.
    # Eiche (groß) 4 Stücke = 12 Hiebe, 14 geplant (zl_hieb schlägt nur, solange Stücke übrig sind)
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (7.5, zl_vor)] + \
            [(t, f) for i in range(14) for t, f in ((11.5 + i * 2.4, zl_hieb("Ash_Test_Eiche")), (11.65 + i * 2.4, zl_los))] + \
            [(11.4 + i * 0.1, zl_probe("Ash_Test_Eiche")) for i in range(340)] + [(45.4, equip("Tool_SteelHatchet"))] + \
            [(t, f) for i in range(9) for t, f in ((46.8 + i * 2.4, zl_hieb("Ash_Test_Fichte")), (46.95 + i * 2.4, zl_los))] + \
            [(46.7 + i * 0.1, zl_probe("Ash_Test_Fichte")) for i in range(225)] + [(69.4, zl_end), (69.8, zl_stumpf_da), (70.1, None)]
    STEPS.sort(key=lambda x: x[0])


# ---- Bäume fällen Task 4: Reste verrotten, Nachwachsen mit Setzling. Zeiten verkürzt (Werte am Baum in der Play-Kopie), „weg“ =
# Spieler schwebt 100 m über dem Gelände (Fliegen, kein Boden nötig), „daneben“ = 1,2 m vor dem Stumpf (wz_vor).
BAU_C = unreal.load_class(None, "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Base/BP_Building_BaseObject.BP_Building_BaseObject_C")


def nw_werte(name, **werte):
    b = baum(name)
    for k, v in werte.items():
        try:
            b.set_editor_property(k, v)
        except Exception as e:
            err(f"{name}: {k} nicht setzbar ({e})")   # vor dem Bau (TDD rot) gibt es die Variablen nicht


def nw_faellen(name):
    # Spieler westlich davor, Baum per HitTree mit seinem Controller fällen (fällt nach Osten); Boden-Gegenstände davor merken
    for f in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.InstancedFoliageActor):
        f.set_actor_enable_collision(False)   # Foliage-Eiche würde den Fall stoppen (wie baum_fall_bew)
    st["nw_vorher_" + name] = {it.get_name() for it in unreal.GameplayStatics.get_all_actors_of_class(world(), BP_ITEM)}
    wz_vor(name)()
    bf_leben(baum(name), 0.0)
    st["nw_fall_" + name] = st["t"]
    print(f"{TAG} {name} gefällt bei {st['t']:.1f} s (Destructed {baum(name).get_editor_property('Destructed')})")


def nw_fern():
    p = pawn()
    st.setdefault("nw_boden", p.get_actor_location().z)
    p.get_movement_component().set_movement_mode(unreal.MovementMode.MOVE_FLYING)
    l = p.get_actor_location()
    p.set_actor_location(unreal.Vector(l.x, l.y, st["nw_boden"] + 10000.0), False, True)


def nw_nah(name):
    def fn():
        p = pawn()
        p.get_movement_component().set_movement_mode(unreal.MovementMode.MOVE_WALKING)
        if "nw_boden" in st:
            l = p.get_actor_location()
            p.set_actor_location(unreal.Vector(l.x, l.y, st["nw_boden"]), False, True)
        wz_vor(name)()
    return fn


def nw_zustand(name):
    b = baum(name)
    if not b or not unreal.SystemLibrary.is_valid(b) or b.is_actor_being_destroyed():
        return None
    sm, s = baum_stamm(b), bf_stamm(b)
    sc = sm.get_editor_property("relative_scale3d")
    return {"Destructed": bool(b.get_editor_property("Destructed")), "Setzling": zl_wert(b, "Setzling"), "Liegt": bool(b.get_editor_property("Liegt")),
            "KerbeStufe": int(b.get_editor_property("KerbeStufe")), "RestStuecke": zl_wert(b, "RestStuecke"),
            "Mesh": sm.get_editor_property("static_mesh").get_name() if sm.get_editor_property("static_mesh") else None, "Massstab": round(max(sc.x, sc.y, sc.z), 2),
            "MeshSichtbar": sm.is_visible(), "Stamm": bool(s and s.is_visible()), "StammKollision": bf_kollidiert(b),
            "Leben": round(float(b.get_editor_property("Durability")), 1), "MaxLeben": float(b.get_editor_property("MaxDurability"))}


def nw_reste(name):
    # Boden-Gegenstände, die seit dem Fällen dieses Baums neu sind (Kronen-Äste + Holz des Stücks)
    vorher = st.get("nw_vorher_" + name, set())
    return [it for it in unreal.GameplayStatics.get_all_actors_of_class(world(), BP_ITEM) if it.get_name() not in vorher]


def rs_stueck(name):
    # ein Stück vom liegenden Stamm hacken (Treffer > StueckHaltbarkeit), danach die neuen Gegenstände merken; der eigene
    # Verschwinde-Timer von BP_Item (DestroyItem nach DestroyTime 300 s) muss an ihnen aus sein
    def fn():
        b = baum(name)
        vor = zl_wert(b, "RestStuecke")
        b.call_method("HitTree", (b.get_actor_location() + unreal.Vector(300.0, 0.0, 60.0), 60.0, pawn().get_controller()))
        reste = nw_reste(name)
        st["rs_" + name] = reste
        holz = [it for it in reste if str(it.get_editor_property("ItemHandle").row_name) == ZL_HOLZ[name]]
        timer = [unreal.SystemLibrary.is_timer_active(it, "DestroyItem") for it in reste]
        print(f"{TAG} {name}: RestStuecke {vor} -> {zl_wert(b, 'RestStuecke')}, neue Gegenstände {len(reste)} (Holz {len(holz)}), "
              f"DestroyItem-Timer aktiv {timer}, Liste am Baum {len(zl_wert(b, 'ResteGegenstaende') or [])}")
        if not holz:
            err(f"{name}: kein Holz nach dem Stück")
        if any(timer):
            err(f"{name}: BP_Item-Verschwinde-Timer (DestroyItem) noch aktiv an {sum(timer)} Resten")
    return fn


def rs_lebt(it):
    # zerstörter und schon eingesammelter Gegenstand: is_valid wirft dann (Task 6, 16.10.: „Failed to convert parameter 'object'“)
    try:
        return unreal.SystemLibrary.is_valid(it) and not it.is_actor_being_destroyed()
    except Exception:
        return False


def rs_pruef(name, label, holz_da, stamm_da):
    def fn():
        reste = st.get("rs_" + name, [])
        da = [it for it in reste if rs_lebt(it)]
        z = nw_zustand(name)
        print(f"{TAG} {name} {label}: Reste noch da {len(da)}/{len(reste)}, Zustand {z}")
        if z is None:
            return err(f"{name} {label}: Baum-Actor weg (zur Foliage zurück oder zerstört)")
        if holz_da and len(da) < len(reste):
            err(f"{name} {label}: Reste verschwunden ({len(da)}/{len(reste)}), erwartet alle da")
        if not holz_da and da:
            err(f"{name} {label}: {len(da)} Reste noch da, erwartet verrottet")
        rest = (zl_wert(baum(name), "Stuecke") or 3) - 1   # ein Stück gehackt
        if z["Stamm"] != stamm_da or (stamm_da and z["RestStuecke"] != rest) or (not stamm_da and (z["RestStuecke"] or 0) > 0):
            err(f"{name} {label}: Stamm sichtbar {z['Stamm']}, RestStuecke {z['RestStuecke']} – erwartet {f'Stamm da, {rest} Stücke' if stamm_da else 'Stamm weg, 0'}")
        if not z["Destructed"] or z["Mesh"] != baum(name).get_editor_property("CuttedMesh").get_name() or not z["MeshSichtbar"]:
            err(f"{name} {label}: Stumpf nicht da ({z['Mesh']}, Destructed {z['Destructed']})")
    return fn


if PART == "baum_reste_bew":
    # Gegenprobe zuerst: Fichte, Spieler bleibt daneben -> nach 12 s alles da. Dann Eiche, Spieler weg -> 7 s Holz weg, 12 s Stamm weg
    kurz = {"PruefTakt": 1.0, "VerrottReste": 5.0, "VerrottStamm": 10.0}
    STEPS = [(6.0, setup), (6.8, lambda: [nw_werte(n, **kurz) for n in ("Ash_Test_Fichte", "Ash_Test_Eiche")]), (7.0, lambda: nw_faellen("Ash_Test_Fichte")),
             (11.5, rs_stueck("Ash_Test_Fichte")), (11.6, nw_nah("Ash_Test_Fichte")), (23.6, rs_pruef("Ash_Test_Fichte", "Spieler daneben, 12 s", True, True)),
             (24.0, lambda: nw_faellen("Ash_Test_Eiche")), (28.5, rs_stueck("Ash_Test_Eiche")), (28.6, nw_fern),
             (35.6, rs_pruef("Ash_Test_Eiche", "Spieler weg, 7 s", False, True)), (40.6, rs_pruef("Ash_Test_Eiche", "Spieler weg, 12 s", False, False)), (41.0, None)]


def nw_pruef(name, label, soll):
    # soll: "stumpf" (kein Nachwachsen), "setzling", "voll"
    def fn():
        b, z = baum(name), nw_zustand(name)
        print(f"{TAG} {name} {label} ({st['t'] - st.get('nw_fall_' + name, 0.0):.1f} s nach dem Fällen): {z}")
        if z is None:
            return err(f"{name} {label}: Baum-Actor weg")
        default, cut = b.get_editor_property("DefaultMesh").get_name(), b.get_editor_property("CuttedMesh").get_name()
        eigen = zl_wert(b, "SetzlingMesh")
        if soll == "stumpf" and (not z["Destructed"] or z["Setzling"] or z["Mesh"] != cut):
            err(f"{name} {label}: erwartet Stumpf, ist {z['Mesh']} (Setzling {z['Setzling']}, Destructed {z['Destructed']})")
        if soll == "setzling":
            klein = z["Massstab"] < 0.3 if not eigen else z["Mesh"] == eigen.get_name()
            if not z["Setzling"] or not klein or not z["MeshSichtbar"] or z["Mesh"] == cut:
                err(f"{name} {label}: kein Setzling (Mesh {z['Mesh']}, Maßstab {z['Massstab']}, Setzling {z['Setzling']})")
            if z["Stamm"] or z["StammKollision"]:
                err(f"{name} {label}: liegender Stamm noch da")
            # Reste (Krone + gehacktes Stück) sind spätestens mit dem Setzling weg – ihr eigener Verschwinde-Timer ist aus (Review Task 4)
            reste = st.get("rs_" + name, [])
            da = [it for it in reste if rs_lebt(it)]
            print(f"{TAG} {name} {label}: Reste noch da {len(da)}/{len(reste)}")
            if not reste or da:
                err(f"{name} {label}: Reste nicht mit dem Setzling verschwunden ({len(da)}/{len(reste)})")
        if soll == "voll":
            if z["Destructed"] or z["Setzling"] or z["Mesh"] != default or abs(z["Massstab"] - 1.0) > 0.01 or not z["MeshSichtbar"]:
                err(f"{name} {label}: kein voller Baum (Mesh {z['Mesh']}, Maßstab {z['Massstab']}, Destructed {z['Destructed']})")
            if z["KerbeStufe"] != 0 or z["Liegt"] or z["Stamm"] or z["StammKollision"]:
                err(f"{name} {label}: Fäll-Werte nicht zurück (KerbeStufe {z['KerbeStufe']}, Liegt {z['Liegt']}, Stamm {z['Stamm']})")
            if z["Leben"] != z["MaxLeben"]:
                err(f"{name} {label}: Leben {z['Leben']} statt {z['MaxLeben']}")
    return fn


def nw_bau(name, hin):
    # Bauteil aus der Karte (Play-Kopie) 3 m neben den Stumpf schieben bzw. zurück – Python kann im Play nichts erzeugen
    def fn():
        if hin:
            tl = baum(name).get_actor_location()
            for a in unreal.GameplayStatics.get_all_actors_of_class(world(), BAU_C):
                alt = a.get_actor_location()
                a.set_actor_location(unreal.Vector(tl.x, tl.y + 300.0, tl.z), False, True)
                if (a.get_actor_location() - tl).length() < 350.0:
                    st["nw_bau"] = (a, alt)
                    print(f"{TAG} Bauteil {a.get_actor_label()} ({a.get_class().get_name()}) 3 m neben {name}")
                    return
                a.set_actor_location(alt, False, True)
            err("kein verschiebbares Bauteil auf der Karte")
        elif "nw_bau" in st:
            a, alt = st.pop("nw_bau")
            a.set_actor_location(alt, False, True)
    return fn


def nw_foliage(name):
    # Baum in der Play-Kopie als Foliage-Baum markieren (ESRPG SetSpawnedFromInstance): großer Baum -> ReturnTreeToInstance + DestroyActor
    def fn():
        b = baum(name)
        b.call_method("SetSpawnedFromInstance")
        print(f"{TAG} {name}: SpawnedFromInstance {b.get_editor_property('SpawnedFromInstance')}, InstancedComponentClass {b.get_editor_property('InstancedComponentClass')}")
    return fn


def nw_foliage_weg(name):
    # nach dem großen Baum: Foliage-Baum ist zurück in der Instanz, der Actor ist weg (seine Reste waren schon mit dem Setzling weg)
    def fn():
        b = baum(name)
        print(f"{TAG} {name} großer Baum (Foliage): Actor {'noch da ' + str(nw_zustand(name)) if b else 'weg'}")
        if b and unreal.SystemLibrary.is_valid(b) and not b.is_actor_being_destroyed():
            err(f"{name}: Foliage-Baum nach dem Nachwachsen noch als Actor da")
    return fn


def nw_setzling_hieb(name):
    # Abschluss-Review: Hieb auf den Setzling (Destructed ist noch wahr) darf keine Kerbe setzen
    def fn():
        b = baum(name)
        b.call_method("HitTree", (b.get_actor_location() + unreal.Vector(-40.0, 0.0, 60.0), 10.0, pawn().get_controller()))
        k = next((c for c in b.get_components_by_class(unreal.DecalComponent) if c.get_name() == "Kerbe"), None)
        print(f"{TAG} {name}: Hieb auf den Setzling -> KerbeStufe {b.get_editor_property('KerbeStufe')}, Kerbe sichtbar {bool(k and k.is_visible())}")
        if int(b.get_editor_property("KerbeStufe")) != 0 or (k and k.is_visible()):
            err(f"{name}: Hieb auf den Setzling setzt die Kerbe (KerbeStufe {b.get_editor_property('KerbeStufe')})")
    return fn


def nw_vor():
    tl = {n: baum(n).get_actor_location() for n in ("Ash_Test_Eiche", "Ash_Test_Fichte")}
    naechst = {n: round(min(((a.get_actor_location() - l).length() for a in unreal.GameplayStatics.get_all_actors_of_class(world(), BAU_C)), default=-1.0)) for n, l in tl.items()}
    print(f"{TAG} nächstes Bauteil (cm): {naechst}")
    # Abschluss-Review: SetzlingAnteil 1 (Eiche: Setzling erst nach der ganzen Zeit, großer Baum PruefTakt 3 s danach) und 0 (Fichte:
    # erster Versuch nach PruefTakt 1 s, großer Baum 10 s nach dem Setzling) – vorher hieß 0 bzw. 1 CheckRespawn(0) = nie
    nw_werte("Ash_Test_Eiche", PruefTakt=3.0, SetzlingAnteil=1.0)
    nw_werte("Ash_Test_Fichte", PruefTakt=1.0, SetzlingAnteil=0.0)
    for n in tl:
        try:
            baum(n).call_method("AshPruefRespawnTime", (10.0,))   # ESRPGs RespawnTime ist an Instanzen nicht setzbar
        except Exception as e:
            err(f"{n}: RespawnTime nicht setzbar ({e})")
        print(f"{TAG} {n}: RespawnTime {baum(n).get_editor_property('RespawnTime')}")


if PART == "baum_nachwachsen_bew":
    # Eiche, Spieler weg: ein Stück gehackt (Holz bleibt liegen), 6 s Setzling + Reste weg, 11 s großer Baum. Fichte (als Foliage-Baum:
    # SpawnedFromInstance), Spieler daneben, ein Stück gehackt: 11 s kein Setzling; dann Bauteil 3 m daneben, Spieler weg: 11 s kein
    # Setzling; Bauteil wieder weg -> Setzling + Reste weg (die Sperre war das Bauteil); großer Baum -> ReturnTreeToInstance, Actor weg
    # Eiche mit SetzlingAnteil 1: Setzling nach 10 s (17,0), Hieb darauf ohne Kerbe, großer Baum 3 s später (20,0).
    # Fichte mit SetzlingAnteil 0: großer Baum 10 s nach dem Setzling
    STEPS = [(6.0, setup), (6.8, nw_vor), (7.0, lambda: nw_faellen("Ash_Test_Eiche")), (7.2, nw_fern), (11.0, rs_stueck("Ash_Test_Eiche")),
             (13.0, nw_pruef("Ash_Test_Eiche", "Spieler weg, SetzlingAnteil 1", "stumpf")),
             (17.6, nw_pruef("Ash_Test_Eiche", "Spieler weg", "setzling")), (17.7, nw_setzling_hieb("Ash_Test_Eiche")),
             (21.0, nw_pruef("Ash_Test_Eiche", "Spieler weg", "voll")),
             (21.4, nw_nah("Ash_Test_Fichte")), (21.5, nw_foliage("Ash_Test_Fichte")), (21.6, lambda: nw_faellen("Ash_Test_Fichte")),
             (26.0, rs_stueck("Ash_Test_Fichte")), (32.8, nw_pruef("Ash_Test_Fichte", "Spieler daneben", "stumpf")),
             (33.0, nw_bau("Ash_Test_Fichte", True)), (33.1, nw_fern), (44.2, nw_pruef("Ash_Test_Fichte", "Bauteil 3 m daneben", "stumpf")),
             (44.4, nw_bau("Ash_Test_Fichte", False)), (46.6, nw_pruef("Ash_Test_Fichte", "Bauteil wieder weg, SetzlingAnteil 0", "setzling")),
             (56.6, nw_foliage_weg("Ash_Test_Fichte")), (57.0, None)]


# ---- Bäume fällen Task 5: Speichern/Laden und Spätbeitritt. Play direkt in der Karte speichert/lädt nie (esrpg-intern §1) -> die
# Prüfung ruft SaveData_BPI/LoadData_BPI selbst mit einem frischen BP_GameSave_Session auf.
SP_FELDER = ("FullyDestructed", "SpawnedFromInstance", "KerbeStufe", "KerbeYaw", "FallYaw", "FallWinkel", "Liegt", "RestStuecke",
             "StueckLeben", "ResteAlter", "Setzling")
SP_SESSION = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Session").generated_class()


def sp_lage(b):
    # alles, was nach Laden/Spätbeitritt stimmen muss: Lage des Stamms, Stumpf, Krone weg, Kerbe am Stamm, Stücke
    neig, yaw = bf_lage(b)
    s, sm = bf_stamm(b), baum_stamm(b)
    k = next((c for c in b.get_components_by_class(unreal.DecalComponent) if c.get_name() == "Kerbe"), None)
    slots = list(b.get_editor_property("KroneSlots"))
    mats = [s.get_material(i).get_name() if s.get_material(i) else None for i in range(s.get_num_materials())]
    return {"Liegt": bool(b.get_editor_property("Liegt")), "Neigung": round(neig, 1), "Richtung": None if yaw is None else round(yaw, 1),
            "FallYaw": round(float(b.get_editor_property("FallYaw")), 1), "RestStuecke": zl_wert(b, "RestStuecke"), "KerbeStufe": int(b.get_editor_property("KerbeStufe")),
            "Kerbe": bool(k and k.is_visible()), "KerbeAn": k.get_attach_parent().get_name() if k and k.get_attach_parent() else None,
            "Stumpf": sm.get_editor_property("static_mesh") == b.get_editor_property("CuttedMesh") and sm.is_visible(),
            "Krone": bool(slots) and all(i < len(mats) and mats[i] == "M_AshUnsichtbar" for i in slots), "Leben": round(float(b.get_editor_property("Durability")), 1),
            "FallWinkel": round(float(b.get_editor_property("FallWinkel")), 1), "KerbeYaw": round(float(b.get_editor_property("KerbeYaw")), 1), "KerbeSeite": kerbe_seite(b, k)}


def kerbe_seite(b, k):
    # Himmelsrichtung der Kerbe vom Stamm aus (Welt-Yaw): AshKerbeSetzen legt das Decal im Rahmen seines Elternteils (StaticMesh bzw.
    # liegender Stamm, beide = Baum-Rahmen vor dem Kippen) 35 cm zur Hiebseite: relative Lage (−35·cos a, −35·sin a, KerbeHoehe)
    # -> Seite = atan2(y, x) der relativen Lage + Actor-Yaw = Seite des Schlägers (KerbeYaw + 180)
    import math
    if not k or not k.is_visible():
        return None
    r = k.get_editor_property("relative_location")
    return round((math.degrees(math.atan2(r.y, r.x)) + b.get_actor_rotation().yaw + 180.0) % 360.0 - 180.0, 1)


def winkel_ab(a, b):
    return abs(((a - b + 180.0) % 360.0) - 180.0) if a is not None and b is not None else 999.0


def sp_vergleich(label, z, vorher):
    # z gegen den Zustand vor dem Speichern bzw. auf dem Wirt: liegt (80–95°), gleiche Richtung (± 2°), gleiche Stücke/Kerbe, Stumpf, Krone weg
    d = abs(((z["Richtung"] - vorher["Richtung"] + 180.0) % 360.0) - 180.0) if z["Richtung"] is not None and vorher["Richtung"] is not None else 999.0
    if not z["Liegt"] or abs(z["Neigung"] - vorher["Neigung"]) > 2.0 or not 60.0 <= z["Neigung"] <= 95.0 or d > 2.0:
        err(f"{label}: Stamm liegt nicht wie vorher (Liegt {z['Liegt']}, Neigung {z['Neigung']}, Richtung {z['Richtung']} statt {vorher['Richtung']})")
    if z["RestStuecke"] != vorher["RestStuecke"] or z["KerbeStufe"] != vorher["KerbeStufe"]:
        err(f"{label}: RestStuecke {z['RestStuecke']} / KerbeStufe {z['KerbeStufe']} statt {vorher['RestStuecke']} / {vorher['KerbeStufe']}")
    if not z["Kerbe"] or z["KerbeAn"] != "Stamm":
        err(f"{label}: Kerbe-Decal nicht am liegenden Stamm (sichtbar {z['Kerbe']}, hängt an {z['KerbeAn']})")
    if not z["Stumpf"]:
        err(f"{label}: Stumpf fehlt")
    if not z["Krone"]:
        err(f"{label}: Krone nicht ausgeblendet")


def sp_hieb():
    # ein Treffer über das Leben hinaus: Stück 3 -> 2 und Durability ins Negative (Task-3-Bedenken: so würde ESRPG es speichern)
    b = baum("Ash_Test_Eiche")
    b.call_method("HitTree", (b.get_actor_location() + unreal.Vector(300.0, 0.0, 60.0), float(b.get_editor_property("Durability")) + 50.0, pawn().get_controller()))
    st["sp_vorher"] = sp_lage(b)
    print(f"{TAG} vor dem Speichern: {st['sp_vorher']}")


def sp_speichern():
    st["sp_sg"] = unreal.GameplayStatics.create_save_game_object(SP_SESSION)
    r = baum("Ash_Test_Eiche").call_method("SaveData_BPI", (st["sp_sg"],))
    print(f"{TAG} SaveData_BPI -> {r}")
    # Aktor-Datensatz lesen: alle Fäll-Werte als Text „Name_/_Wert“ (GetFormattedVariables_BPI)
    ok, daten = st["sp_sg"].call_method("GetActorSaveData_BPI", (baum("Ash_Test_Eiche").get_editor_property("SaveID"),))
    txt = daten.export_text() if ok else ""
    print(f"{TAG} Aktor-Datensatz ({ok}): {txt[txt.find('FormattedVariables'):][:700]}")
    fehlt = [n for n in SP_FELDER if f'"{n}_/_' not in txt]
    if fehlt:
        err(f"im Spielstand fehlen {fehlt}")


def sp_faellen():
    # seitlich fällen (Review Task 5): Spieler 120 cm in −Y vor der Eiche, erster leichter Hieb legt die Kerbe auf diese Seite
    # (KerbeYaw ~90), der zweite fällt den Baum vom Spieler weg (FallYaw ~90)
    for f in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.InstancedFoliageActor):
        f.set_actor_enable_collision(False)
    b, p = baum("Ash_Test_Eiche"), pawn()
    tl = b.get_actor_location()
    p.set_actor_location(unreal.Vector(tl.x, tl.y - 120.0, p.get_actor_location().z), False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0))
    b.call_method("HitTree", (tl + unreal.Vector(0.0, -40.0, 100.0), 10.0, p.get_controller()))
    bf_leben(b, 0.0)
    print(f"{TAG} Eiche seitlich gefällt (Destructed {b.get_editor_property('Destructed')}, FallYaw {b.get_editor_property('FallYaw'):.1f}, KerbeYaw {b.get_editor_property('KerbeYaw'):.1f})")


def sp_ziel():
    # Laden in einen frischen, stehenden Baum (wie beim echten Laden: Karten-Actor ohne Fäll-Zustand). KerbeYaw/FallYaw/FallWinkel sind
    # an Instanzen nicht setzbar -> die Test-Fichte hat sie auf 0; sie bekommt die SaveID der Eiche (ESRPG SetSaveID_BPI), lädt also deren Stand
    e, f = baum("Ash_Test_Eiche"), baum("Ash_Test_Fichte")
    f.call_method("SetSaveID_BPI", (e.get_editor_property("SaveID"),))
    z, v = sp_lage(f), st.get("sp_vorher", {})
    print(f"{TAG} Ziel vor dem Laden (Fichte, SaveID {f.get_editor_property('SaveID')} = Eiche {e.get_editor_property('SaveID')}): {z}")
    if z["Liegt"] or f.get_editor_property("Destructed") or z["Neigung"] > 1.0:
        err(f"Ziel-Baum steht nicht frisch ({z})")
    for n in ("FallYaw", "FallWinkel", "KerbeYaw"):
        if winkel_ab(z[n], v.get(n)) < 30.0:
            err(f"{n} am Ziel {z[n]} schon wie gespeichert ({v.get(n)}) – Laden wäre nicht belegt")


def sp_laden():
    b = baum("Ash_Test_Fichte")
    r = b.call_method("LoadData_BPI", (st["sp_sg"],))
    st["sp_sofort"] = sp_lage(b)
    print(f"{TAG} LoadData_BPI -> {r}; direkt danach {st['sp_sofort']}")


def sp_pruef():
    z, vorher = sp_lage(baum("Ash_Test_Fichte")), st.get("sp_vorher")
    print(f"{TAG} 1 s nach dem Laden: {z}")
    if not vorher:
        return err("kein Zustand vor dem Speichern")
    if not 60.0 <= vorher["FallYaw"] <= 120.0 or winkel_ab(vorher["KerbeSeite"], vorher["FallYaw"] + 180.0) > 10.0:
        err(f"Eiche nicht seitlich gefällt (FallYaw {vorher['FallYaw']}, Kerbe-Seite {vorher['KerbeSeite']})")
    sp_vergleich("geladen", z, vorher)
    for n, tol in (("FallYaw", 2.0), ("FallWinkel", 2.0), ("KerbeYaw", 2.0), ("KerbeSeite", 5.0)):
        if winkel_ab(z[n], vorher[n]) > tol:
            err(f"geladen: {n} {z[n]} statt {vorher[n]}")
    if abs(st["sp_sofort"]["Neigung"] - vorher["Neigung"]) > 2.0:   # sofort in Endlage (ein abgespielter Fall stünde nach 0 s bei 0°)
        err(f"Laden spielt den Fall ab statt die Endlage zu setzen (Neigung direkt nach dem Laden {st['sp_sofort']['Neigung']})")
    if z["Leben"] < 0.0:
        err(f"Durability nach dem Laden negativ ({z['Leben']}) – vor dem Speichern nicht auf 0 begrenzt")


def sp_log_laden():
    # Endlage mit astlosem Stamm (Task 6 Fix 2): denselben Stand in den nächsten stehenden Wald-Baum mit Stamm-Modell laden (Eiche/Buche);
    # LoadData_BPI legt ihn sofort hin (OnRep_FallStart, Liegt -> AshFallEnde -> AshStammLiegend), wie beim Spätbeitritt
    e = baum("Ash_Test_Eiche")
    base = unreal.load_asset("/Game/Ash/Items/Resources/BP_AshTree_Base").generated_class()
    frei = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), base) if not a.get_actor_label().startswith("Ash_Test_")
            and a.get_editor_property("StammLiegendMesh") and not a.get_editor_property("Destructed")]
    if not frei:
        return err("kein stehender Baum mit Stamm-Modell für das Laden der Endlage")
    w = min(frei, key=lambda a: (a.get_actor_location() - e.get_actor_location()).length())
    w.call_method("SetSaveID_BPI", (e.get_editor_property("SaveID"),))
    r = w.call_method("LoadData_BPI", (st["sp_sg"],))
    st["sp_log"] = w
    print(f"{TAG} Endlage geladen in {w.get_actor_label()} ({w.get_class().get_name()}) -> {r}")


def sp_log_pruef():
    # einen Augenblick später (Grenzen der Instanzen sind dann aktuell)
    w = st.get("sp_log")
    if not w:
        return
    z = sp_lage(w)
    print(f"{TAG} Endlage {w.get_actor_label()}: {z}")
    if not z["Liegt"] or not 60.0 <= z["Neigung"] <= 95.0:
        err(f"Endlage {w.get_actor_label()}: liegt nicht ({z})")
    bf_log_pruef(w, f"geladen {w.get_actor_label()}")


def sp_mitte_speichern():
    # Abschluss-Review N1: Eiche mitten im Fall speichern (Destructed, liegt noch nicht)
    b = baum("Ash_Test_Eiche")
    st["sp_sg2"] = unreal.GameplayStatics.create_save_game_object(SP_SESSION)
    b.call_method("SaveData_BPI", (st["sp_sg2"],))
    print(f"{TAG} mitten im Fall gespeichert: Destructed {b.get_editor_property('Destructed')}, Liegt {b.get_editor_property('Liegt')}")
    if not b.get_editor_property("Destructed") or b.get_editor_property("Liegt"):
        err("Eiche beim Speichern nicht mitten im Fall")


def sp_mitte_laden():
    # in den nächsten stehenden Baum-BP der Karte (Wald, nicht Totholz/Test-Bäume) laden: er bekommt die SaveID der Eiche
    e = baum("Ash_Test_Eiche")
    base = unreal.load_asset("/Game/Ash/Items/Resources/BP_AshTree_Base").generated_class()
    frei = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), base) if not a.get_actor_label().startswith("Ash_Test_")
            and "Deadwood" not in a.get_class().get_name() and not a.get_editor_property("Destructed")]
    if not frei:
        return err("kein stehender Baum-BP für das Laden mitten im Fall")
    w = min(frei, key=lambda a: (a.get_actor_location() - e.get_actor_location()).length())
    w.call_method("SetSaveID_BPI", (e.get_editor_property("SaveID"),))
    r = w.call_method("LoadData_BPI", (st["sp_sg2"],))
    st["sp_mitte"] = w
    print(f"{TAG} mitten im Fall geladen in {w.get_actor_label()} ({w.get_class().get_name()}) -> {r}: Destructed {w.get_editor_property('Destructed')}, "
          f"FallStart {w.get_editor_property('FallStart'):.1f}, Verrott-Takt {unreal.SystemLibrary.is_timer_active(w, 'AshRestTakt')}")


def sp_mitte_pruef():
    w = st.get("sp_mitte")
    if not w:
        return
    takt = unreal.SystemLibrary.is_timer_active(w, "AshRestTakt")
    print(f"{TAG} mitten im Fall geladen, 4 s später: Liegt {w.get_editor_property('Liegt')}, RestStuecke {w.get_editor_property('RestStuecke')}/{w.get_editor_property('Stuecke')}, Verrott-Takt {takt}")
    if not w.get_editor_property("Liegt") or int(w.get_editor_property("RestStuecke")) != int(w.get_editor_property("Stuecke")):
        err("mitten im Fall geladen: Stamm liegt nicht mit allen Stücken")
    if not takt:
        err("mitten im Fall geladen: Verrott-Takt (AshRestTakt) läuft nicht – Stamm und Reste verrotten nie")


if PART == "baum_speicher_bew":
    STEPS = [(6.0, setup), (7.0, sp_faellen), (7.4, sp_mitte_speichern), (11.5, sp_hieb), (11.7, sp_speichern), (11.9, sp_ziel), (12.5, sp_laden),
             (13.5, sp_pruef), (13.7, sp_log_laden), (13.9, sp_log_pruef), (14.0, sp_mitte_laden), (18.0, sp_mitte_pruef), (18.3, None)]


# Spätbeitritt (ListenServer, 2 Fenster, nur mit Bildschirm an, ≤ 1 Lauf je Sitzung): PIE verbindet beide Fenster beim Start. Damit der
# Gast den Baum wie ein Spätbeitretender bekommt, repliziert die Eiche während des Falls nicht (SetReplicates aus auf dem Wirt; der Gast
# behält seine Karten-Kopie, stehender Baum); nach dem Aufschlag wieder an -> neuer Kanal, Erstübertragung aller Werte, RepNotifies wie
# beim echten Beitritt. Dann hackt der Gast ein Stück (HitTree mit seinem Controller auf dem Server) -> Holz liegt in beiden Fenstern.
def bko_gast_baum():
    gw = guest_world()
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor) if a.get_actor_label() == "Ash_Test_Eiche"), None) if gw else None


def bko_holz(w):
    return sum(1 for it in unreal.GameplayStatics.get_all_actors_of_class(w, BP_ITEM) if str(it.get_editor_property("ItemHandle").row_name) == "Ash_Wood_Oak")


def bko_vor():
    w = world()
    for f in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
        f.set_actor_enable_collision(False)
    b = baum("Ash_Test_Eiche")
    b.set_replicates(False)
    gpc = unreal.GameplayStatics.get_player_controller(w, 1)
    tl = b.get_actor_location()
    gpc.get_controlled_pawn().set_actor_location(unreal.Vector(tl.x - 200.0, tl.y - 300.0, pawn().get_actor_location().z), False, True)
    st["bko_gast"] = gpc
    wz_vor("Ash_Test_Eiche")()
    bf_leben(b, 0.0)
    print(f"{TAG} Eiche gefällt ohne Replikation (Destructed {b.get_editor_property('Destructed')})")


def bko_gast_vorher():
    gb = bko_gast_baum()
    z = sp_lage(gb) if gb else None
    print(f"{TAG} Gast vor dem Beitritt: {z}")
    if not z or z["Liegt"] or z["Neigung"] > 1.0:
        err(f"Gast sieht den Fall schon vor dem Beitritt ({z}) – Spätbeitritt nicht nachgestellt")


def bko_beitritt():
    b = baum("Ash_Test_Eiche")
    st["bko_wirt"] = sp_lage(b)
    print(f"{TAG} Wirt beim Beitritt: {st['bko_wirt']}")
    if not st["bko_wirt"]["Liegt"]:
        err("Wirt: Eiche liegt beim Beitritt noch nicht")
    b.set_replicates(True)


def bko_gast_pruef():
    gb = bko_gast_baum()
    if not gb:
        return err("Eiche im Gast-Fenster nicht gefunden")
    z = sp_lage(gb)
    print(f"{TAG} Gast nach dem Beitritt: {z}")
    sp_vergleich("Gast", z, st["bko_wirt"])
    st["bko_holz"] = (bko_holz(world()), bko_holz(guest_world()))


def bko_gast_hieb():
    b = baum("Ash_Test_Eiche")
    b.call_method("HitTree", (b.get_actor_location() + unreal.Vector(300.0, 0.0, 60.0), 60.0, st["bko_gast"]))


def bko_holz_pruef():
    vor, nach = st.get("bko_holz", (0, 0)), (bko_holz(world()), bko_holz(guest_world()))
    gb, b = bko_gast_baum(), baum("Ash_Test_Eiche")
    print(f"{TAG} Holz am Boden (Wirt, Gast) vor {vor} nach {nach}; RestStuecke Wirt {zl_wert(b, 'RestStuecke')}, Gast {zl_wert(gb, 'RestStuecke') if gb else None}")
    if nach[0] <= vor[0] or nach[1] <= vor[1]:
        err(f"Gast-Stück: kein neues Holz bei beiden (Wirt {vor[0]} -> {nach[0]}, Gast {vor[1]} -> {nach[1]})")
    if not gb or zl_wert(b, "RestStuecke") != st["bko_wirt"]["RestStuecke"] - 1 or zl_wert(gb, "RestStuecke") != zl_wert(b, "RestStuecke"):
        err("Gast-Stück: RestStuecke nicht auf beiden Seiten um 1 gesunken")


if PART == "baum_koop_bew":
    STEPS = [(6.0, setup), (7.0, bko_vor), (11.5, bko_gast_vorher), (11.7, bko_beitritt), (13.2, bko_gast_pruef), (13.4, bko_gast_hieb),
             (15.0, bko_holz_pruef), (15.3, None)]


# Task 6 Kontrollbilder (keine Prüfung): je Test-Baum stehend und liegend, aus der Spielkamera (Figur fliegt an den Bildort).
# Bilder: Ash/Saved/Screenshots/WindowsEditor/ in der Reihenfolge der Meldungen „Bild …“. Buche: vorher BP_AshTree_Spruce im Editor
# vorübergehend auf Buchen-Werte stellen (nicht speichern), danach baum_setup.py werte.
def bb_bild(label, ziel, dx, dy, dz, yaw, pitch):
    def fn():
        p, tl = pawn(), baum(ziel).get_actor_location()
        st.setdefault("bb_boden", p.get_actor_location().z)
        p.get_movement_component().set_movement_mode(unreal.MovementMode.MOVE_FLYING)
        p.set_actor_location(unreal.Vector(tl.x + dx, tl.y + dy, st["bb_boden"] + dz), False, True)
        p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
        st["bb_label"] = f"{label} {baum(ziel).get_editor_property('DefaultMesh').get_name()}"
    return fn


def bb_schuss():
    unreal.SystemLibrary.execute_console_command(world(), "HighResShot 1280x720")
    print(f"{TAG} Bild {st.get('bb_label')}")


def bb_faellen(name):
    def fn():
        p = pawn()
        p.get_movement_component().set_movement_mode(unreal.MovementMode.MOVE_WALKING)
        if "bb_boden" in st:
            l = p.get_actor_location()
            p.set_actor_location(unreal.Vector(l.x, l.y, st["bb_boden"]), False, True)
        nw_faellen(name)
    return fn


if PART == "baum_bilder_bew":
    STEPS = [(6.0, setup), (7.0, bb_bild("stehend", "Ash_Test_Eiche", -2600.0, 0.0, 300.0, 0.0, 18.0)), (8.0, bb_schuss),
             (8.5, bb_faellen("Ash_Test_Eiche")), (13.0, bb_bild("liegend", "Ash_Test_Eiche", 1100.0, 1700.0, 500.0, -90.0, -18.0)), (14.0, bb_schuss),
             (14.5, bb_bild("stehend", "Ash_Test_Fichte", -2200.0, 0.0, 300.0, 0.0, 15.0)), (15.5, bb_schuss),
             (16.0, bb_faellen("Ash_Test_Fichte")), (20.5, bb_bild("liegend", "Ash_Test_Fichte", 700.0, -1400.0, 500.0, 90.0, -20.0)), (21.5, bb_schuss),
             (22.5, None)]


if PART == "baum_bilder_buche_bew":   # nur die Buche aus baum_bilder2_bew (Blick vom Ostende her, im Westen verdeckt die Foliage)
    STEPS = [(6.0, setup), (7.0, bb_faellen("Ash_Wald_Tree_Beech_04")),
             (11.5, lambda: bf_log_pruef(baum("Ash_Wald_Tree_Beech_04"), "Buche")),
             (12.0, bb_bild("liegend Ostseite", "Ash_Wald_Tree_Beech_04", 1000.0, -300.0, 250.0, 160.0, -15.0)), (13.0, bb_schuss),
             (13.5, bb_bild("liegend nah", "Ash_Wald_Tree_Beech_04", 350.0, -300.0, 120.0, 90.0, -25.0)), (14.5, bb_schuss),
             (15.0, None)]

if PART == "baum_bilder2_bew":   # Task 6 Fix 2: liegende Stämme ohne Äste (Eiche, Fichte, Buche; Buche_04 steht am Ostrand der Testfläche Wald, fällt frei)
    STEPS = [(6.0, setup), (7.0, bb_faellen("Ash_Test_Eiche")), (7.5, bb_faellen("Ash_Test_Fichte")), (8.0, bb_faellen("Ash_Wald_Tree_Beech_04")),
             (13.0, bb_bild("liegend", "Ash_Test_Eiche", 1100.0, 1700.0, 500.0, -90.0, -18.0)), (14.0, bb_schuss),
             (14.5, bb_bild("liegend nah", "Ash_Test_Eiche", 500.0, 450.0, 220.0, -90.0, -20.0)), (15.5, bb_schuss),
             (16.0, bb_bild("liegend", "Ash_Test_Fichte", 700.0, -1400.0, 500.0, 90.0, -20.0)), (17.0, bb_schuss),
             (17.5, bb_bild("liegend Ostseite", "Ash_Wald_Tree_Beech_04", 1000.0, -300.0, 250.0, 160.0, -15.0)), (18.5, bb_schuss),
             (19.5, None)]


# ---- Holzteile (holzteile-brief.md, 17.10.): Äste sammeln, Holz am Boden, Totholz. Testobjekte erzeugt BP_AshDebugSpawner zur Laufzeit
# (DebugSpawnHolz: 0–2 Ast A–C, 3 Totholz Tanne, 4 Totholz Kiefer; DebugBeute: Beute-Liste am Ort) – L_AshTests_V2 bleibt unverändert.
HZ_LOOT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists"
HZ_HOLZ = {"Component_Wood": "SM_AshHolz_Weich", "Ash_Wood_Oak": "SM_AshHolz_Hart", "Ash_Wood_Ash": "SM_AshHolz_Esche"}


def hz_spawner():
    return next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor) if a.get_class().get_name() == "BP_AshDebugSpawner_C")


def hz_boden(x, y):
    # Bodenhöhe unter (x, y): Strahl von 5 m über dem Spieler senkrecht nach unten (Kanal Sicht)
    p = pawn()
    z = p.get_actor_location().z
    hit = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(x, y, z + 500.0), unreal.Vector(x, y, z - 1000.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [p], unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    return t[4].z if t and t[0] else z - 90.0


def hz_spawn(which, dx, dy, yaw=0.0):
    p = pawn().get_actor_location()
    r = hz_spawner().call_method("DebugSpawnHolz", (which, unreal.Vector(p.x + dx, p.y + dy, hz_boden(p.x + dx, p.y + dy) + 2.0), yaw))
    return r[0] if isinstance(r, tuple) else r


def hz_mesh(a):
    return next((c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "StaticMesh"), None)


def hz_inv(row):
    # Menge im Inventar: GetItemList liefert eine Zuordnung Zeile -> Menge (wie check_valley_resources.py); inv_zahl fand Stöcke nicht
    pc = unreal.GameplayStatics.get_player_controller(world(), 0)
    liste = pc.call_method("GetInventoryContainer_BPI").call_method("GetItemList")
    st["hz_inv_text"] = str(dict(liste))[:200]
    return sum(int(v) for k, v in liste.items() if str(k) == row)


def hz_items():
    return list(unreal.GameplayStatics.get_all_actors_of_class(world(), BP_ITEM))


# Äste: drei Äste 1,5 m vor dem Spieler, je E (TryInteract wie haeuten_bew) -> 1–2 Stöcke ins Inventar, Ast weg (kein Modell mehr)
def ast_vor():
    st["ast"] = [hz_spawn(i, 150.0, (i - 1) * 120.0, 30.0 * i) for i in range(3)]
    st["ast_inv"] = [hz_inv("Ash_Stick")]
    for a in st["ast"]:
        sm = hz_mesh(a)
        m = sm.get_editor_property("static_mesh") if sm else None
        print(f"{TAG} Ast {a.get_class().get_name()}: Modell {m.get_name() if m else None}, sichtbar {sm.is_visible() if sm else None}, Kollision {sm.get_collision_profile_name() if sm else None}")
        if not m or "WoodBranch" not in m.get_name():
            err(f"{a.get_class().get_name()}: kein Ast-Modell ({m})")


def ast_e(i):
    def fn():
        st["ast"][i].call_method("TryInteract_BPI", (True, unreal.GameplayStatics.get_player_controller(world(), 0)))
        st["ast_inv"].append(hz_inv("Ash_Stick"))
    return fn


def ast_end():
    inv = st["ast_inv"]
    je = [inv[i + 1] - inv[i] for i in range(len(inv) - 1)]
    boden = sum(int(it.get_editor_property("Amount")) for it in hz_items() if str(it.get_editor_property("ItemHandle").row_name) == "Ash_Stick")
    print(f"{TAG} Stöcke im Inventar {inv} -> je Ast {je}; jetzt {hz_inv('Ash_Stick')} ({st.get('hz_inv_text')}), am Boden {boden}, Beute {[str(a.get_editor_property('LootHandle').row_name) for a in st['ast']]}")
    for a, n in zip(st["ast"], je):
        sm = hz_mesh(a)
        m = sm.get_editor_property("static_mesh") if sm else None
        print(f"{TAG} {a.get_class().get_name()}: gesammelt {a.get_editor_property('Collected')}, Modell danach {m.get_name() if m else None}")
        if not 1 <= n <= 2:
            err(f"{a.get_class().get_name()}: {n} Stöcke, erwartet 1–2")
        if not a.get_editor_property("Collected") or m:
            err(f"{a.get_class().get_name()}: Ast nach E nicht weg")


if PART == "ast_sammeln_bew":
    STEPS = [(6.0, setup), (6.5, ast_vor), (7.5, ast_e(0)), (8.0, ast_e(1)), (8.5, ast_e(2)), (9.5, ast_end), (9.8, None)]


# Holz am Boden: Beute Ash_Debug_Holzarten (je 1 Weichholz, Hartholz, Eschenholz) 2 m vor dem Spieler auswerfen -> jedes zeigt sein
# Scheit-Modell (DT_Items „Drop“), Farben verschieden: hell (Weichholz) > mittel (Esche) > dunkel (Hartholz)
def hb_werfen():
    p = pawn().get_actor_location()
    st["hb_vorher"] = {it.get_name() for it in hz_items()}
    h = unreal.DataTableRowHandle(data_table=unreal.load_asset(HZ_LOOT), row_name="Ash_Debug_Holzarten")
    hz_spawner().call_method("DebugBeute", (h, unreal.Vector(p.x + 200.0, p.y, hz_boden(p.x + 200.0, p.y) + 30.0)))


def hb_pruef():
    neu = [it for it in hz_items() if it.get_name() not in st["hb_vorher"]]
    hell = {}
    for it in neu:
        row = str(it.get_editor_property("ItemHandle").row_name)
        sm = hz_mesh(it)
        m = sm.get_editor_property("static_mesh") if sm else None
        mi = sm.get_material(0) if sm else None
        try:
            c = unreal.MaterialEditingLibrary.get_material_instance_vector_parameter_value(mi, "_Color")
        except Exception:
            c = None
        print(f"{TAG} Boden {row}: Modell {m.get_name() if m else None}, Material {mi.get_name() if mi else None}, Farbe {c}")
        if row in HZ_HOLZ:
            if not m or m.get_name() != HZ_HOLZ[row]:
                err(f"{row}: Boden-Modell {m.get_name() if m else None}, erwartet {HZ_HOLZ[row]}")
            hell[row] = (c.r + c.g + c.b) if c else None
    if sorted(hell) != sorted(HZ_HOLZ):
        return err(f"nicht alle Holzarten am Boden: {sorted(hell)}")
    print(f"{TAG} Helligkeit (Summe der Farbfaktoren): {hell}")
    if None in hell.values() or not hell["Component_Wood"] > hell["Ash_Wood_Ash"] > hell["Ash_Wood_Oak"]:
        err(f"Farben nicht hell > mittel > dunkel: {hell}")


if PART == "holz_boden_bew":
    STEPS = [(6.0, setup), (6.5, hb_werfen), (8.5, hb_pruef), (9.0, None)]


# Totholz: Tanne (3 Stücke) quer vor dem Spieler, Kiefer (2) daneben. Zwei echte Steinbeil-Hiebe an der Tanne (Strahl trifft den
# liegenden Stamm), dann beide per HitTree ganz zerlegen (60 Schaden je Aufruf = ein Stück) -> je Stück Weichholz am Boden, Stamm weg.
# Wiederkehr verkürzt (RespawnTime 8 s, PruefTakt 1 s): Spieler daneben -> nach 11 s nichts; Spieler weg (100 m hoch) -> Totholz wieder
# da (alle Stücke, sichtbar, Kollision, nicht angefangen), Holz-Reste verschwunden.
def th_zustand(a):
    sm = hz_mesh(a)
    return {"RestStuecke": a.get_editor_property("RestStuecke"), "Stuecke": a.get_editor_property("Stuecke"), "StueckLeben": round(float(a.get_editor_property("StueckLeben")), 1),
            "Destructed": bool(a.get_editor_property("Destructed")), "Liegt": bool(a.get_editor_property("Liegt")),
            "Mesh": sm.get_editor_property("static_mesh").get_name() if sm and sm.get_editor_property("static_mesh") else None,
            "Sichtbar": bool(sm and sm.is_visible()), "Kollision": bool(sm and sm.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION),
            "Stamm": bool(bf_stamm(a) and bf_stamm(a).is_visible())}


def th_vor():
    for f in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.InstancedFoliageActor):
        f.set_actor_enable_collision(False)
    # beide mehr als 8 m (BauAbstand) von jedem Bauteil weg – die Standfackel im Schlafraum hielt die Kiefer sonst zurück (richtig so)
    st["th"] = {"Tanne": hz_spawn(3, 300.0, 0.0, 90.0), "Kiefer": hz_spawn(4, 1100.0, 0.0, 90.0)}
    for n, a in st["th"].items():
        z = th_zustand(a)
        bau = min(((b.get_actor_location() - a.get_actor_location()).length() for b in unreal.GameplayStatics.get_all_actors_of_class(world(), BAU_C)), default=-1.0)
        print(f"{TAG} Totholz {n} ({a.get_class().get_name()}) bei {a.get_actor_location()}, nächstes Bauteil {bau:.0f} cm: {z}")
        soll = 3 if n == "Tanne" else 2
        if z["Stuecke"] != soll or z["RestStuecke"] != soll or not z["Sichtbar"] or not z["Kollision"] or z["Stamm"] or not z["Liegt"] or z["Destructed"]:
            err(f"{n}: Startzustand falsch (erwartet {soll} Stücke, liegt sichtbar mit Kollision, kein zweiter Stamm)")
        a.set_editor_property("PruefTakt", 1.0)
        a.call_method("AshPruefRespawnTime", (8.0,))


def th_stand():
    # Spieler 1,3 m vor der Mitte der Tanne (Modell entlang X, um 90° gedreht -> liegt in Y-Richtung), Blick schräg nach unten
    a, p = st["th"]["Tanne"], pawn()
    mn, mx = hz_mesh(a).get_local_bounds()
    mitte = a.get_actor_transform().transform_location(unreal.Vector((mn.x + mx.x) * 0.5, 0.0, 0.0))
    p.set_actor_location(unreal.Vector(mitte.x - 130.0, mitte.y, p.get_actor_location().z), False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=-45.0, yaw=0.0))
    p.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), False)
    p.call_method("ChangeEnergy", (1000.0, False))
    st.setdefault("th_leben", []).append(th_zustand(a)["StueckLeben"])


def th_hieb():
    th_stand()
    swing()


def th_hieb_end():
    a = st["th"]["Tanne"]
    leben = st["th_leben"]
    print(f"{TAG} Tanne: StueckLeben vor/zwischen/nach den echten Hieben {leben}, Strahl {zl_strahl('Tanne')}")
    if leben[-1] >= leben[0]:
        err("Tanne: echte Beil-Hiebe treffen das Totholz nicht (StueckLeben unverändert)")


def th_zerlegen(n):
    def fn():
        a, folge = st["th"][n], []
        st.setdefault("th_vorher", {it.get_name() for it in hz_items()})
        for _ in range(4):
            z = th_zustand(a)
            if z["RestStuecke"] < 1:
                break
            holz = zl_holz_boden("Component_Wood")
            a.call_method("HitTree", (a.get_actor_location() + unreal.Vector(0.0, 0.0, 40.0), 60.0, pawn().get_controller()))
            folge.append((z["RestStuecke"], zl_holz_boden("Component_Wood") - holz))
        z = th_zustand(a)
        print(f"{TAG} {n} zerlegt: (RestStuecke vorher, neues Weichholz am Boden) {folge}, danach {z}")
        if [f[0] for f in folge] != list(range(z["Stuecke"], 0, -1)) or any(f[1] < 2 for f in folge):
            err(f"{n}: Stücke {folge}, erwartet {z['Stuecke']} -> 0 mit je ≥ 2 Weichholz")
        if z["RestStuecke"] != 0 or z["Sichtbar"] or z["Kollision"] or not z["Destructed"]:
            err(f"{n}: nach dem letzten Stück noch da/kollidierend oder nicht angefangen ({z})")
    return fn


def th_reste():
    st["th_reste"] = [it for it in hz_items() if it.get_name() not in st.get("th_vorher", set())]
    print(f"{TAG} Holz-Reste am Boden: {len(st['th_reste'])}, DestroyItem-Timer aktiv {sum(unreal.SystemLibrary.is_timer_active(it, 'DestroyItem') for it in st['th_reste'])}")


def th_pruef(label, wieder):
    def fn():
        da = [it for it in st.get("th_reste", []) if rs_lebt(it)]
        for n, a in st["th"].items():
            z = th_zustand(a) if rs_lebt(a) else None
            print(f"{TAG} {n} {label}: {z}, Reste noch da {len(da)}/{len(st.get('th_reste', []))}")
            if z is None:
                err(f"{n} {label}: Actor weg")
            elif wieder and (z["RestStuecke"] != z["Stuecke"] or not z["Sichtbar"] or not z["Kollision"] or z["Destructed"] or z["Mesh"] != a.get_editor_property("DefaultMesh").get_name()):
                err(f"{n} {label}: Totholz nicht wieder da")
            elif not wieder and (z["RestStuecke"] != 0 or z["Sichtbar"]):
                err(f"{n} {label}: Totholz zu früh wieder da")
        if wieder and da:
            err(f"{label}: {len(da)} Holz-Reste nicht mit der Wiederkehr verschwunden")
        if not wieder and len(da) < len(st.get("th_reste", [])):
            err(f"{label}: Holz-Reste schon weg ({len(da)}/{len(st.get('th_reste', []))})")
    return fn


if PART == "totholz_bew":
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (7.0, th_vor), (8.5, th_hieb), (8.65, swing_release), (10.9, th_hieb), (11.05, swing_release),
             (13.3, th_stand), (13.4, th_hieb_end), (13.6, th_zerlegen("Tanne")), (13.8, th_zerlegen("Kiefer")), (14.0, th_reste),
             (25.0, th_pruef("Spieler daneben, 11 s", False)), (25.2, nw_fern), (30.0, th_pruef("Spieler weg, 5 s", True)), (30.4, None)]


def tick(dt):
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        w = world()
        gt = unreal.GameplayStatics.get_time_seconds(w)
        if "gt0" not in st:
            st["gt0"] = gt - st["t"]
        st["t"] = gt - st["gt0"]
        if st["i"] > 0:
            try:
                watch(unreal.GameplayStatics.get_world_delta_seconds(w))
            except Exception as e:
                err(f"Messung: {e}")
                st["walk"] = False
    elif "gt0" not in st:
        return   # Play startet noch (Kartenwechsel davor dauert)
    else:
        st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            restore()
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} {PART} ({len(st['errs'])} Fehler) Bilder/s gehen {st.get('walk_fps', 0):.0f}")
        return
    tt, fn = STEPS[st["i"]]
    if st["t"] < tt:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        restore()
        les.editor_request_end_play()


# Spielerzahl nur für den Lauf (Muster check_wolf; S7even spielt sonst mit 2 Clients + Standalone)
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
st["before"] = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"} if PART in ("koop_figur", "koop_bew", "baum_fall_koop_bew", "baum_koop_bew") else {"PlayNumberOfClients": 1})))


# Grafik leicht für die Prüfläufe: zwei Editor-Abstürze am 16.10. (18:28 und 19:20) beim Play-Start mit E_OUTOFMEMORY (Grafikspeicher:
# TSR-Verlauf 4960x1648, 2 × 512 MB Virtual-Shadow-Seiten, Lumen-Atlanten). CVars gelten für den ganzen Editor -> vor dem Play-Start
# setzen (setup() käme erst 6 s nach dem Start, der Absturz kam nach 1 s) und in restore() auf die alten Werte zurück.
LEICHT = {"r.ScreenPercentage": 50, "r.TSR.History.ScreenPercentage": 100, "r.Shadow.Virtual.Enable": 0,
          "r.DynamicGlobalIlluminationMethod": 0, "r.ReflectionMethod": 0}
st["cvars"] = {n: unreal.SystemLibrary.get_console_variable_float_value(n) for n in LEICHT}


def cvars_setzen(werte):
    for n, v in werte.items():
        unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), f"{n} {v:g}")


def restore():
    GI.set_editor_property("PlayerCharacterClass", OLD_CLASS, NIE)
    if "before" in st:
        cfg.call_method("SetSectionProperties", (*SEC, json.dumps(st.pop("before"))))
    if "cvars" in st:
        cvars_setzen(st.pop("cvars"))


GI.set_editor_property("PlayerCharacterClass", WANT, NIE)
cvars_setzen(LEICHT)
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet {PART}")
