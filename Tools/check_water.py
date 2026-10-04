# Prüfung Wasser (Plan docs/superpowers/plans/2026-10-04-wasser.md): Play auf L_AshTests am Testbecken (Tools/setup_water_test.py).
# Aufruf: Tools/run_check.sh "Tools/check_water.py <teil>" ASH-WATERCHECK   (Editor offen, kein Play, 2 Fenster)
# Alle Teile nacheinander, je eigene Play-Sitzung: Tools/check_water_all.sh
# Teile:
#   becken   – im Becken schwimmt die Figur, unter Wasser sinkt die Luft, außerhalb schwimmt sie nicht mehr
# Speichert nichts.
import sys
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
TAG = "ASH-WATERCHECK"
PART = sys.argv[1] if len(sys.argv) > 1 else "becken"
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


PARTS = {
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
