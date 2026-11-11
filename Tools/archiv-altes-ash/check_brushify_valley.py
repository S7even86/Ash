"""Prüfung Brushify-Tal Schritt 1 (Spec docs/superpowers/specs/2026-10-04-brushify-tal-design.md). Play:
1. Spieler da, steht auf festem Boden (Landschaft oder Weg-Mesh, Abstand < 2 m, kein Wasser).
2. Alle sichtbaren DirectionalLight-Komponenten gehören zu BP_AshDVS (Sonne + Mond, kein Demo-Licht mehr), genau 1 ExponentialHeightFog, Wettermanager und BP_AshSkyDriver_DVS vorhanden.
3. Uhr 12 -> Sonne über dem Horizont, Uhr 0 -> darunter (SetTimeOfDay am Wettermanager).
4. Bildrate am Start >= 35 fps (Mittel über 5 s).
Aufruf: Tools/run_check.sh Tools/check_brushify_valley.py ASH-BRUSHCHECK   (L_AshValley offen, kein Play)"""
import unreal

TAG = "ASH-BRUSHCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith("/Game/Ash/World/Maps/L_AshValley."):
    raise RuntimeError(f"{TAG}: L_AshValley nicht offen")
# Nanite der Brushify-Bäume: Änderung liegt im git-ignorierten Vendor-Ordner und geht beim Neu-Import verloren (Review 05.10.)
_off = [n for n in ("Spruce/S_Spruce_01", "Spruce/S_Spruce_02", "Pine/S_Pine_01", "Pine/S_Pine_02", "Pine/S_Pine_03")
        if not unreal.load_asset("/Game/Vendor/Brushify/Meshes/Foliage/Trees/" + n).get_editor_property("nanite_settings").enabled]
st = {"t": 0.0, "i": 0, "errs": [], "frames": 0, "ft": 0.0, "measure": False, "mgr": None}
MGR = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
DRV = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshSkyDriver_DVS").generated_class()


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def lights():
    return [(a, c) for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor)
            for c in a.get_components_by_class(unreal.DirectionalLightComponent) if c.is_visible()]


def suns():     # DVS-Sonne (Komponente "Sun"); der Mond ist eine zweite DirectionalLight-Komponente am selben Actor
    return [c for a, c in lights() if c.get_name() == "Sun"]


def check_ground():
    p = unreal.GameplayStatics.get_player_pawn(world(), 0)
    if not p:
        return err("kein Spieler")
    l = p.get_actor_location()
    hit = unreal.SystemLibrary.line_trace_single(world(), l, l - unreal.Vector(0, 0, 5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [p],
                                                 unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    cls = t[9].get_class().get_name() if t and t[9] else None
    gap = (l.z - t[4].z) / 100 if t else -1
    print(f"{TAG} Spieler bei {l.x / 100:.0f}/{l.y / 100:.0f}/{l.z / 100:.1f} m, Boden {cls}, Abstand {gap:.2f} m")
    if not t or gap > 2 or "Water" in str(cls):      # Demo-Start liegt auf Pflaster (StaticMeshActor) - fester Boden zählt
        err("Spieler steht nicht auf festem Boden")


def check_starts():
    """Alle Startpunkte (05.10., Review): fester Boden höchstens 2 m darunter, kein Dach/Baum darüber (von oben getroffen wird
    der Boden am Startpunkt, nicht etwas mehr als 3 m darüber)."""
    w = world()
    ign = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn)]
    for ps in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerStart):
        l = ps.get_actor_location()
        down = unreal.SystemLibrary.line_trace_single(w, l, l - unreal.Vector(0, 0, 1000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign,
                                                      unreal.DrawDebugTrace.NONE, True)
        top = unreal.SystemLibrary.line_trace_single(w, l + unreal.Vector(0, 0, 30000), l - unreal.Vector(0, 0, 1000),
                                                     unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
        gz = down.to_tuple()[4].z if down else None
        tz = top.to_tuple()[4].z if top else None
        what = top.to_tuple()[9].get_name() if top and top.to_tuple()[9] else None
        print(f"{TAG} Startpunkt {ps.get_name()} bei {l.x / 100:.0f}/{l.y / 100:.0f}: Boden {((l.z - gz) / 100) if gz is not None else -1:.1f} m darunter, "
              f"von oben zuerst {what} ({((tz - l.z) / 100) if tz is not None else 0:+.1f} m)")
        if gz is None or l.z - gz > 200:
            err(f"Startpunkt {ps.get_name()} ohne Boden")
        if tz is not None and tz - l.z > 300:
            err(f"Startpunkt {ps.get_name()} unter einem Dach/Baum ({what})")


def check_systems():
    w = world()
    fogs = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.ExponentialHeightFog)
    mgr = unreal.GameplayStatics.get_all_actors_of_class(w, MGR)
    drv = unreal.GameplayStatics.get_all_actors_of_class(w, DRV)
    foreign = [a.get_class().get_name() for a, c in lights() if a.get_class().get_name() != "BP_AshDVS_C"]
    print(f"{TAG} Lichter {[(a.get_class().get_name(), c.get_name()) for a, c in lights()]}, fremde {foreign}, Nebel {len(fogs)}, "
          f"Wettermanager {len(mgr)}, Himmelstreiber {len(drv)}")
    if foreign or len(suns()) != 1 or len(fogs) != 1 or not mgr or not drv:
        err("Himmel/Licht nicht eindeutig")
    st["mgr"] = mgr[0] if mgr else None


def noon():
    if st["mgr"]:
        st["mgr"].call_method("SetTimeOfDay", (12.0,))


def check_noon():
    s = suns()
    if not s or not st["mgr"]:
        return err("keine Sonne/kein Wettermanager für den Tag-Test")
    p = s[0].get_world_rotation().pitch
    print(f"{TAG} Mittag Sonnen-Neigung {p:.0f}")
    if p > -5:
        err("Sonne mittags nicht über dem Horizont (Neigung muss negativ sein)")
    st["mgr"].call_method("SetTimeOfDay", (0.0,))


def check_night():
    s = suns()
    if s and st["mgr"]:
        p = s[0].get_world_rotation().pitch
        print(f"{TAG} Mitternacht Sonnen-Neigung {p:.0f}")
        if p < 5:
            err("Sonne nachts nicht unter dem Horizont")
        st["mgr"].call_method("SetTimeOfDay", (12.0,))
    st["frames"], st["ft"], st["measure"] = 0, 0.0, True


def check_fps():
    st["measure"] = False
    fps = st["frames"] / st["ft"] if st["ft"] else 0
    print(f"{TAG} Bildrate {fps:.0f} fps")
    if fps < 35:
        err(f"Bildrate {fps:.0f} < 35")


STEPS = [(8.0, check_ground), (8.2, check_starts), (8.5, check_systems), (9.0, noon), (10.0, check_noon), (11.0, check_night), (16.0, check_fps), (16.5, None)]


def tick(dt):
    # Fehler im Takt nie stehen lassen: ein hängender Callback beendet sonst jedes spätere Play (05.10.)
    try:
        _tick(dt)
    except Exception as e:
        unreal.unregister_slate_post_tick_callback(h)
        print(f"{TAG} FAILED Fehler {e!r}")
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def _tick(dt):
    st["t"] += dt
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: ein Editor im Hintergrund läuft mit 3–15 Bildern/s, die Slate-Zeit misst
    # dann zu kurz); vor dem Play zählt weiter die Slate-Zeit, ein Setzen von st["t"] von außen verankert neu
    _pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if _pw:
        _gt = unreal.GameplayStatics.get_time_seconds(_pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or _gt < st.get("_gt_prev", _gt):
            st["_gt0"] = _gt - (st["t"] - dt)
        st["t"] = _gt - st["_gt0"]
        st["_gt_last"] = st["t"]; st["_gt_prev"] = _gt
    if st["measure"]:
        st["frames"] += 1
        st["ft"] += dt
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
        err(f"Ausnahme {e} in {fn.__name__ if fn else 'Ende'}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
if _off:
    err(f"Nanite aus bei {_off} – Tools/enable_nanite_brushify.py laufen lassen")
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
