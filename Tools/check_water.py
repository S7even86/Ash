# Prüfung Wasser (Plan docs/superpowers/plans/2026-10-04-wasser.md): Play auf L_AshTests am Testbecken (Tools/setup_water_test.py).
# Aufruf: Tools/run_check.sh "Tools/check_water.py <teil>" ASH-WATERCHECK   (Editor offen, kein Play, 2 Fenster)
# Alle Teile nacheinander, je eigene Play-Sitzung: Tools/check_water_all.sh
# Teile:
#   becken   – im Becken schwimmt die Figur, unter Wasser sinkt die Luft, außerhalb schwimmt sie nicht mehr
#   tal_naht – Tal, Teststrecke am Fluss: längs durch alle Abschnitte bleibt die Figur im Schwimm-Modus (oben und getaucht)
#   tal_ufer – Tal: vom Ufer ins Wasser laufen, Wassertiefe beim Umschalten auf Schwimmen 0,6–1,2 m
#   tal_koop – Tal: Mitspieler schwimmt, Server und sein Fenster sehen denselben Modus
# Teile mit tal_ laufen auf L_AshValley (Strecke der Flusslinie: STRETCH), alle anderen auf L_AshTests.
# Speichert nichts.
import sys
import unreal

TAG = "ASH-WATERCHECK"
PART = sys.argv[1] if len(sys.argv) > 1 else "becken"
MAP = "/Game/Ash/World/Maps/L_AshValley" if PART.startswith("tal_") else "/Game/Ash/Dev/Maps/L_AshTests"
STRETCH = (105000.0, 115000.0)      # cm entlang der Flusslinie (Teststrecke; ganzer Fluss: siehe check_water_volumes.py)
W = unreal.SplineCoordinateSpace.WORLD
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen ({dirty})")
    les.load_level(MAP)
st = {"t": 0.0, "step": 0, "errs": [], "m": {}}


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def host():
    return unreal.GameplayStatics.get_player_controller(worlds()[0], 0).get_controlled_pawn()


def part(a, name):
    for c in a.get_components_by_class(unreal.ActorComponent):
        if c.get_name() == name:
            return c
    return None


def basin_center():
    # Marker auf der Wasseroberfläche in der Beckenmitte (tiefer Teil)
    found = unreal.GameplayStatics.get_all_actors_with_tag(worlds()[0], "AshWaterTestCenter")
    if not found:
        raise RuntimeError("kein Testbecken (Marker mit Tag AshWaterTestCenter fehlt) – Tools/setup_water_test.py ausführen")
    return found[0].get_actor_location()


def mode(ch):
    return str(ch.get_movement_component().get_editor_property("movement_mode")).upper()


def put(ch, dx, dz):
    c = basin_center()
    ch.set_actor_location(unreal.Vector(c.x + dx, c.y, c.z + dz), False, True)


# ---------------------------------------------------------------- Teil becken
def becken_start():
    put(host(), 0.0, 150.0)          # über der Mitte loslassen, fällt ins Wasser


def becken_swim():
    ch = host()
    m = mode(ch)
    print(f"{TAG} im Becken: Modus {m}")
    if "SWIMMING" not in m:
        err(f"Figur schwimmt nicht im Becken (Modus {m})")
    st["m"]["o2"] = ch.get_editor_property("Oxygen")
    print(f"{TAG} Luft an der Oberfläche: {st['m']['o2']:.1f}")


def becken_dive():
    # Ohne gehaltene Tauch-Taste taucht die Figur von selbst wieder auf (Messung 04.10.: nach 0,5 s oben, Luft 50/s zurück;
    # ShouldDive ist von außen nicht setzbar). Darum hält die Prüfung sie 6 s lang in jedem Bild 1,8 m unter dem Spiegel.
    st["hold"] = (st["t"] + 6.0, -180.0)
    put(host(), 0.0, -180.0)


def becken_o2():
    ch = host()
    o2 = ch.get_editor_property("Oxygen")
    print(f"{TAG} Luft nach 6 s Tauchen: {st['m']['o2']:.1f} -> {o2:.1f} (Modus {mode(ch)[-12:]})")
    if not o2 < st["m"]["o2"] - 8.0:      # ESRPG: 2,5 je Sekunde -> rund 15 in 6 s
        err(f"Luft sinkt beim Tauchen nicht ({st['m']['o2']:.1f} -> {o2:.1f})")


def becken_up():
    ch = host()
    o2 = ch.get_editor_property("Oxygen")
    c = basin_center()
    head = part(ch, "BreathPoint").get_world_location().z - c.z
    print(f"{TAG} 3 s nach dem Auftauchen: Luft {o2:.1f}, Kopf {head:+.0f} cm zum Spiegel")
    if o2 < 99.0:
        err(f"Luft füllt sich an der Oberfläche nicht auf ({o2:.1f})")
    if head < 0.0:
        err(f"Figur bleibt mit dem Kopf unter Wasser ({head:+.0f} cm)")


def becken_out():
    put(host(), 2500.0, 150.0)       # 25 m neben das Becken


def becken_land():
    m = mode(host())
    print(f"{TAG} außerhalb: Modus {m}")
    if "SWIMMING" in m:
        err("Figur schwimmt noch außerhalb des Beckens")


def diag():
    # Messwerte für die Fehlersuche (kein Urteil): Lage zum Spiegel, ESRPG-Luftwerte
    ch = host(); c = basin_center()
    vals = {}
    for n in ("Oxygen", "MaxOxygen", "ConsumeOxygen", "OxygenConsumption", "OxygenRegeneration", "ShouldDive"):
        try:
            vals[n] = ch.get_editor_property(n)
        except Exception as e:
            vals[n] = f"? ({type(e).__name__})"
    bp = part(ch, "BreathPoint")
    head = bp.get_world_location().z - c.z if bp else None
    print(f"{TAG} diag t={st['t']:.0f}s Figur z {ch.get_actor_location().z - c.z:+.0f} cm, Kopf {head if head is None else round(head)} cm zum Spiegel, {mode(ch)[-12:]}, {vals}")


def diag_down():
    put(host(), 0.0, -200.0)
    diag()


# ---------------------------------------------------------------- Tal: Fluss
def river_spline(w=None):
    r = unreal.GameplayStatics.get_all_actors_of_class(w or worlds()[0], unreal.WaterBodyRiver)
    if not r:
        raise RuntimeError("kein WaterBodyRiver in der Spielwelt")
    return r[0].get_water_spline()


def river_point(s):
    return river_spline().get_location_at_distance_along_spline(s, W)


def ground_z(x, y, top):
    hit = unreal.SystemLibrary.line_trace_single(worlds()[0], unreal.Vector(x, y, top + 300.0), unreal.Vector(x, y, top - 3000.0),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [host()], unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z if hit else None


def tal_goto():
    p = river_point(STRETCH[0] + 300.0)
    host().set_actor_location(unreal.Vector(p.x, p.y, p.z + 200.0), False, True)   # Umgebung lädt, Figur fällt ins Wasser


def naht_begin(depth):
    def f():
        st["m"]["naht"] = {"s": STRETCH[0] + 300.0, "depth": depth, "modes": [], "next": st["t"]}
    return f


def naht_run():
    # je Bild aufgerufen (über st["every"]): alle 0,4 s 5 m weiter entlang der Linie setzen, vorher Modus notieren
    n = st["m"].get("naht")
    if not n or st["t"] < n["next"]:
        return
    ch = host()
    if n["modes"] or n["s"] > STRETCH[0] + 300.0:
        n["modes"].append("SWIMMING" in mode(ch))
    if n["s"] > STRETCH[1] - 300.0:
        st["m"]["naht_done"] = (n["depth"], n["modes"])
        st["m"]["naht"] = None
        return
    p = river_point(n["s"])
    ch.set_actor_location(unreal.Vector(p.x, p.y, p.z + n["depth"]), False, True)
    n["s"] += 500.0
    n["next"] = st["t"] + 0.4


def naht_eval(name):
    def f():
        depth, modes = st["m"].get("naht_done", (None, []))
        bad = [i for i, ok in enumerate(modes) if not ok]
        print(f"{TAG} Nähte {name}: {len(modes)} Messpunkte auf {(STRETCH[1] - STRETCH[0]) / 100:.0f} m, nicht schwimmend an {bad}")
        if len(modes) < 15:
            err(f"Nähte {name}: nur {len(modes)} Messpunkte")
        if bad:
            err(f"Nähte {name}: Figur schwimmt nicht an Messpunkt(en) {bad} (je 5 m ab {STRETCH[0] / 100 + 3:.0f} m)")
    return f


def ufer_begin(i):
    def f():
        sp = river_spline()
        s = STRETCH[0] + (1500.0, 5000.0, 8500.0)[i]
        p = sp.get_location_at_distance_along_spline(s, W)
        d = sp.get_direction_at_distance_along_spline(s, W)
        l = (d.x ** 2 + d.y ** 2) ** 0.5 or 1.0
        nx, ny = -d.y / l, d.x / l                               # quer zum Fluss
        sx, sy = p.x + nx * 1500.0, p.y + ny * 1500.0            # 15 m neben der Mitte = am Ufer
        gz = ground_z(sx, sy, p.z + 2000.0)
        if gz is None:
            raise RuntimeError(f"kein Boden am Ufer (Station {i})")
        ch = host()
        ch.set_actor_location(unreal.Vector(sx, sy, gz + 110.0), False, True)
        st["m"]["ufer"] = {"dir": unreal.Vector(-nx, -ny, 0.0), "wz": p.z, "i": i, "until": st["t"] + 14.0, "start_gz": gz}
        print(f"{TAG} Ufer {i}: Start 15 m neben der Flussmitte, Boden {gz - p.z:+.0f} cm zum Spiegel")
    return f


def ufer_run():
    u = st["m"].get("ufer")
    if not u:
        return
    ch = host()
    if "SWIMMING" in mode(ch):
        loc = ch.get_actor_location()
        gz = ground_z(loc.x, loc.y, u["wz"] + 500.0)
        depth = (u["wz"] - gz) / 100.0 if gz is not None else None
        st["m"].setdefault("ufer_res", {})[u["i"]] = depth
        st["m"]["ufer"] = None
        return
    if st["t"] > u["until"]:
        st["m"].setdefault("ufer_res", {})[u["i"]] = "nie"
        st["m"]["ufer"] = None
        return
    ch.add_movement_input(u["dir"], 1.0, False)


def ufer_eval():
    res = st["m"].get("ufer_res", {})
    print(f"{TAG} Ufer: Wassertiefe beim Umschalten auf Schwimmen je Station: {res}")
    for i in range(3):
        d = res.get(i)
        if d is None or d == "nie":
            err(f"Ufer {i}: Figur kommt in 14 s nicht ins Schwimmen ({d})")
        elif not 0.6 <= d <= 1.2:
            err(f"Ufer {i}: Schwimmen beginnt bei {d:.2f} m Wassertiefe, erwartet 0,6–1,2 m")


def koop_put():
    w = worlds()[0]
    own = host()
    others = [p for p in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Character)
              if p != own and isinstance(p.get_controller(), unreal.PlayerController)]
    if not others:
        raise RuntimeError("kein Mitspieler")
    p = river_point(STRETCH[0] + 5000.0)
    own.set_actor_location(unreal.Vector(p.x + 300.0, p.y, p.z + 150.0), False, True)
    others[0].set_actor_location(unreal.Vector(p.x, p.y, p.z + 150.0), False, True)
    st["m"]["mate"] = others[0]


def koop_eval():
    srv = mode(st["m"]["mate"])
    ws = worlds()
    if len(ws) < 2:
        err("kein Mitspieler-Fenster")
        return
    cl = unreal.GameplayStatics.get_player_controller(ws[1], 0).get_controlled_pawn()
    cm = mode(cl)
    print(f"{TAG} Koop: Mitspieler auf dem Server {srv[-12:]}, in seinem Fenster {cm[-12:]}, Host {mode(host())[-12:]}")
    if "SWIMMING" not in srv or "SWIMMING" not in cm:
        err(f"Koop: Mitspieler schwimmt nicht überall (Server {srv}, Fenster {cm})")
    if "SWIMMING" not in mode(host()):
        err("Koop: Host schwimmt nicht")


PARTS = {
    "tal_naht": [(14.0, tal_goto), (22.0, naht_begin(-30.0)), (34.0, naht_eval("an der Oberfläche")),
                 (35.0, naht_begin(-150.0)), (47.0, naht_eval("getaucht")), (48.0, None)],
    "tal_ufer": [(14.0, tal_goto), (22.0, ufer_begin(0)), (38.0, ufer_begin(1)), (54.0, ufer_begin(2)), (70.0, ufer_eval), (71.0, None)],
    "tal_koop": [(14.0, tal_goto), (22.0, koop_put), (28.0, koop_eval), (29.0, None)],
    "diag": [(12.0, becken_start), (15.0, diag), (16.0, diag_down), (17.0, diag), (18.0, diag), (19.0, diag_down), (20.0, diag), (21.0, diag), (22.0, None)],
    "becken": [(12.0, becken_start), (15.0, becken_swim), (16.0, becken_dive), (22.0, becken_o2), (25.0, becken_up), (26.0, becken_out), (29.0, becken_land), (30.0, None)],
}
if PART not in PARTS:
    raise RuntimeError(f"{TAG}: unbekannter Teil {PART} (bekannt: {sorted(PARTS)})")
STEPS = PARTS[PART]


def finish():
    unreal.unregister_slate_post_tick_callback(h)
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} Teil {PART} ({len(st['errs'])} Fehler)")


def tick(dt):
    st["t"] += dt
    hold = st.get("hold")
    if hold and les.is_in_play_in_editor():
        if st["t"] < hold[0]:
            try:
                put(host(), 0.0, hold[1])
            except Exception:
                pass
        else:
            st["hold"] = None
    if les.is_in_play_in_editor() and st["step"] < len(STEPS):
        try:
            naht_run()
            ufer_run()
        except Exception as e:
            err(f"Ausnahme im Lauf: {e}")
            st["m"]["naht"] = st["m"]["ufer"] = None
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            finish()
        return
    t, fn = STEPS[st["step"]]
    if st["t"] < t:
        return
    st["step"] += 1
    try:
        if fn:
            fn()
        else:
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet Teil {PART}")
