# Messung Seitrolle „Loslassen“ (Handtest S7even 06.10. k7 und 07.10. „springt weiter zurück, Rolle bricht ab oder ruckelt“):
# Figur hält D (Bewegungseingabe nach rechts, jedes Bild), rollt nach rechts, lässt 0,5 s nach dem Start los. Je Bild werden
# Ort, Tempo, Montage-Stand und Eingabesperre notiert – für Host und Mitspieler, jeweils mit der Eingabesperre (Stand jetzt)
# und ohne (Vergleich „vorher“: Sperre wird jedes Bild wieder aufgehoben).
# Urteil (Sperre an): kein Rücksprung > 10 cm in einem Bild gegen die Rollrichtung, kein Bild schneller als 1200 cm/s,
# Rollen-Animation läuft mindestens 0,8 s, Mitspieler-Abweichung zum Server zum Schluss < 30 cm.
# Aufruf: Tools/run_check.sh Tools/check_dodge_release.py ASH-DODGERELEASE   (Editor offen, kein Play, 2 Spieler Listen-Server)
import unreal

TAG = "ASH-DODGERELEASE"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: falsche Karte {ues.get_editor_world().get_path_name()}")
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
DODGE = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshDodge").generated_class()
SPOT_HOST = unreal.Vector(600.0, -1300.0, 100.0)
SPOT_MATE = unreal.Vector(1200.0, -1300.0, 100.0)   # neben dem Host-Platz, Rollrichtung +Y wie beim Host (bei (600, -300) stand die Kisten-Reihe im Weg)
st = {"t": 0.0, "i": 0, "errs": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def local_pawn(w):
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(w, PC) if p.is_locally_controlled()][0]


def server_twin(p):
    # Server-Abbild des Mitspieler-Pawns: gleiche Spieler-Nummer (PlayerState); der Name ist je Welt anders vergeben
    pid = p.get_editor_property("player_state").get_editor_property("player_id")
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], PC)
                 if a.get_editor_property("player_state") and a.get_editor_property("player_state").get_editor_property("player_id") == pid), None)


def montage_pos(p):
    ai = p.get_editor_property("mesh").get_anim_instance()
    m = ai.get_current_active_montage() if ai else None
    return round(ai.montage_get_position(m), 3) if m else None


# ---------- Szenario ----------
# (Name, Welt-Index, Sperre, Eingabe): Eingabe "release" = D halten und bei 0,5 s loslassen, "hold" = D die ganze Rolle halten,
# "none" = gar keine Eingabe (reine Rolle) – trennt „Loslassen bricht ab“ von „Rolle endet immer früh“
# Versuch 07.10.: Mitspieler rollt nur 17 cm (Server-Abbild steht) – Vermutung: Animation (und damit die Wurzelbewegung) tickt am
# Server-Abbild nur, wenn es gerendert wird. Varianten: "look" = Host-Kamera schaut zum Mitspieler, "tick" = Mesh-Option
# AlwaysTickPoseAndRefreshBones am Server-Abbild und im eigenen Fenster.
SCEN = [("Host", 0, True, "release", ""), ("Mitspieler", 1, True, "release", ""), ("Host", 0, False, "release", ""), ("Mitspieler", 1, False, "release", ""),
        ("Host halten", 0, True, "hold", ""), ("Host ohne Eingabe", 0, True, "none", ""), ("Mitspieler halten", 1, True, "hold", ""), ("Mitspieler ohne Eingabe", 1, True, "none", "")]


def start(name, wi, lock, mode="release", fix=""):
    def fn():
        w = worlds()[wi]
        p = local_pawn(w)
        p.set_actor_location(SPOT_HOST if wi == 0 else SPOT_MATE, False, True)
        twin = server_twin(p) if wi == 1 else None
        hpc = unreal.GameplayStatics.get_player_controller(worlds()[0], 0)
        hpc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0 if fix != "look" else 0.0))   # Host schaut weg / hin
        p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0))   # Rollrichtung (rechts = +Y) wie beim Host, freies Feld
        if twin:
            twin.set_actor_location(SPOT_MATE, False, True)
            for m in (twin.get_editor_property("mesh"), p.get_editor_property("mesh")):
                if fix == "tick":
                    m.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
            print(f"{TAG} {name}: Server-Abbild Mesh-Tick {twin.get_editor_property('mesh').get_editor_property('visibility_based_anim_tick_option')}, "
                  f"zuletzt gerendert {twin.get_editor_property('mesh').was_recently_rendered(0.5)}; eigenes Fenster gerendert {p.get_editor_property('mesh').was_recently_rendered(0.5)}")
        st["run"] = {"name": name, "wi": wi, "lock": lock, "mode": mode, "pawn": p, "twin": twin, "hold": mode != "none", "trace": [], "t0": st["t"],
                     "dir": None, "last": None, "mont_end": None, "mont_start": None}
        print(f"{TAG} {name} Sperre {'an' if lock else 'aus'}: halte D, rolle nach rechts")
    return fn


def dodge():
    r = st["run"]
    r["pawn"].get_component_by_class(DODGE).call_method("QueueDodge", (unreal.Vector2D(1.0, 0.0),))


def rm_info(p):
    # Diagnose Wurzelbewegung mitten in der Rolle
    m = p.get_editor_property("mesh"); ai = m.get_anim_instance(); cm = p.get_editor_property("CharacterMovement")
    return (f"ABP {ai.get_class().get_name() if ai else None} RM-Modus {ai.get_editor_property('root_motion_mode') if ai else None}, "
            f"spielt RM {p.is_playing_root_motion()}, Modus {cm.get_editor_property('movement_mode')}, "
            f"Rolle {p.get_local_role()}, Tempo {p.get_velocity().length():.0f}, Mesh {m.get_skinned_asset().get_name() if m.get_skinned_asset() else None}")


def release():
    r = st["run"]
    l = r["pawn"].get_actor_location()
    print(f"{TAG} {r['name']} mitten in der Rolle: Ort ({l.x:.0f},{l.y:.0f},{l.z:.0f}) – {rm_info(r['pawn'])}")
    if r["twin"]:
        print(f"{TAG} {r['name']} Server-Abbild: {rm_info(r['twin'])}")
    if r["mode"] != "release":
        return
    r["hold"] = False
    r["t_release"] = st["t"] - r["t0"]
    print(f"{TAG} {r['name']}: D losgelassen bei {r['t_release']:.2f} s, Montage {montage_pos(r['pawn'])}")


def finish():
    r = st.pop("run")
    raw = r["trace"]
    # Rollrichtung = Gesamtstrecke während der Animation (die Server-Drehung erreicht den Mitspieler erst einen Takt später)
    sx = sum(v[0] for _, v, _, m, _ in raw if m is not None); sy = sum(v[1] for _, v, _, m, _ in raw if m is not None)
    n = (sx ** 2 + sy ** 2) ** 0.5 or 1.0
    ux, uy = sx / n, sy / n
    tr = [(t, v[0] * ux + v[1] * uy, dt, m, vel) for t, v, dt, m, vel in raw]
    back = max((-d for _, d, _, _, _ in tr), default=0.0)
    fastest = max((abs(d) / max(dt, 1e-3) for _, d, dt, _, _ in tr), default=0.0)
    mont = (r["mont_end"] - r["mont_start"]) if r["mont_start"] is not None and r["mont_end"] is not None else None
    dev = r.get("dev_end")
    own_step = max((d for _, d, _, _, _ in tr), default=0.0)
    devtxt = "-" if dev is None else (f"{dev:.0f} cm (max {r.get('dev_max', 0.0):.0f}, Server-Schritt max {r.get('twin_step', 0.0):.0f} cm, "
                                      f"eigener Schritt max {own_step:.0f} cm)")
    fps = len(tr) / max(tr[-1][0] - tr[0][0], 1e-3) if len(tr) > 1 else 0.0
    if fps < 20.0:
        err(f"{r['name']}: nur {fps:.0f} Bilder/s – Editor im Hintergrund gedrosselt, Messung wertlos (Editor nach vorn / „Use Less CPU when in Background“ aus)")
    line = " ".join(f"{t:.2f}:{d:+.0f}{'' if m is None else '/' + str(m)}" for t, d, _, m, _ in tr if 0.3 <= t <= 1.4 and (abs(d) >= 3.0 or fps < 20.0))
    vel = " ".join(f"{t:.2f}:{v:.0f}" for t, _, _, _, v in tr if 0.6 <= t <= 1.2)
    dist = sum(d for _, d, _, _, _ in tr)
    print(f"{TAG} {r['name']} Sperre {'an' if r['lock'] else 'aus'} ({fps:.0f} Bilder/s): Strecke {dist:.0f} cm, Rücksprung max {back:.0f} cm, schnellstes Bild {fastest:.0f} cm/s, "
          f"Animation {'?' if mont is None else f'{mont:.2f} s'} (Start {r['mont_start']}, Ende {r['mont_end']}), "
          f"Abweichung Server {devtxt}")
    print(f"{TAG}   Verlauf (t:Schritt in Rollrichtung/Montage) {line}")
    print(f"{TAG}   Tempo cm/s {vel}")
    if r["lock"]:
        if back > 10.0:
            err(f"{r['name']}: Rücksprung {back:.0f} cm in einem Bild gegen die Rollrichtung (Teleport)")
        if fastest > 1200.0:
            err(f"{r['name']}: Bild mit {fastest:.0f} cm/s (Teleport)")
        if mont is not None and mont < 0.85:   # Roll_MH 0,91 s bei Tempo 0,9 = 1,0 s; Ausblenden ab 0,1 s vor dem Ende (0,9 s)
            err(f"{r['name']}: Rollen-Animation nach {mont:.2f} s zu Ende (Abbruch)")
        if dev is not None and dev > 30.0:
            err(f"{r['name']}: Mitspieler weicht {dev:.0f} cm vom Server ab")
        if dist < 250.0:
            err(f"{r['name']}: nur {dist:.0f} cm gerollt (Hindernis am Messplatz oder Wurzelbewegung wirkt nicht)")


def watch(dt):
    r = st.get("run")
    if not r:
        return
    p = r["pawn"]
    if r["hold"]:
        yaw = p.get_control_rotation().yaw
        p.add_movement_input(unreal.MathLibrary.get_right_vector(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)), 1.0, False)
    if not r["lock"]:
        p.get_controller().reset_ignore_move_input()   # Vergleich „vorher“: keine Sperre
    t = st["t"] - r["t0"]
    loc = p.get_actor_location()
    m = montage_pos(p)
    if m is not None and r["mont_start"] is None:
        r["mont_start"] = round(t, 2)
    if m is None and r["mont_start"] is not None and r["mont_end"] is None:
        r["mont_end"] = round(t, 2)
    if r["last"] is not None and r["mont_start"] is not None:
        step = loc - r["last"]
        r["trace"].append((t, (step.x, step.y), dt, m, p.get_velocity().length()))
    r["last"] = loc
    if r["twin"]:
        tl = r["twin"].get_actor_location()
        r["dev_end"] = (tl - loc).length()
        r["dev_max"] = max(r.get("dev_max", 0.0), r["dev_end"])
        if r.get("twin_last") is not None:
            ts = tl - r["twin_last"]
            r["twin_step"] = max(r.get("twin_step", 0.0), (ts.x ** 2 + ts.y ** 2) ** 0.5)
        r["twin_last"] = tl


STEPS = []
t = 8.0
for name, wi, lock, mode, fix in SCEN:
    STEPS += [(t, start(name, wi, lock, mode, fix)), (t + 0.2, dodge), (t + 0.7, release), (t + 2.2, finish)]
    t += 2.6
STEPS.append((t, None))


def tick(dt):
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        w = worlds()[0]
        gt = unreal.GameplayStatics.get_time_seconds(w)
        if "gt0" not in st:
            st["gt0"] = gt - st["t"]
        st["t"] = gt - st["gt0"]
        try:
            watch(unreal.GameplayStatics.get_world_delta_seconds(w))
        except Exception as e:
            err(f"Messung: {e}")
            st.pop("run", None)
    else:
        st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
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
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
