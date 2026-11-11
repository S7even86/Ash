"""Fluss Ash_Fluss in einem Abschnitt absenken, ohne das ganze Wasser neu zu bauen (05.10. nachts, Damm-Hinweise der Prüfung
check_valley_river: bei 490–680 m lag Land 10–15 m neben dem Ufer bis 0,9 m tiefer als der Spiegel = Fluss wie auf einem Damm).
build_valley_water.py würde See 1/2 neu formen und S7evens Handformung von See 1 überschreiben -> hier nur Spline-Punkte.
Ablauf: Punkte mit Abstand von_m..bis_m um senk_m tiefer; Prüfung, dass der Spiegel danach überall fällt (sonst Abbruch ohne
Änderung); Höhen-Tangenten wie build_valley_water (harmonisches Mittel); Landschaft neu rechnen, nach 8 s Landschafts-Teile
als geändert markieren und NUR das speichern, was dieser Lauf schmutzig gemacht hat (offene Änderungen von S7even bleiben offen).
Mit senk_m 0 wird nur das Bett neu gegraben (z. B. nach Hand-Änderungen am Spline).
Aufruf: ue_remote.py "G:/Game/Tools/lower_river_section.py 520 660 1.2" --project Ash   (Tal offen, kein Play; danach
check_valley_river.py und build_water_volumes.py)"""
import math
import sys
import unreal

TAG = "ASH-FLUSSSENKEN"
M = 100.0
D_FROM, D_TO, DROP = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshValley."):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")
if not (0 <= DROP <= 3):
    raise RuntimeError(f"{TAG}: Absenkung {DROP} m unplausibel (0..3)")
DIRTY_BEFORE = set(p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
river = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "Ash_Fluss")
sp = river.get_water_spline()
n = sp.get_number_of_spline_points()
pts = [sp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD) for i in range(n)]
dist = [sp.get_distance_along_spline_at_spline_point(i) / M for i in range(n)]
hit = [i for i in range(n) if D_FROM <= dist[i] <= D_TO]
if not hit:
    raise RuntimeError(f"{TAG}: keine Spline-Punkte zwischen {D_FROM} und {D_TO} m")
new_z = [p.z for p in pts]
for i in hit:
    new_z[i] -= DROP * M
bad = [round(dist[i]) for i in range(1, n) if new_z[i] > new_z[i - 1] + 1.0]
if bad:
    raise RuntimeError(f"{TAG}: Spiegel stiege danach bei {bad} m an - nichts geändert")
river.modify()
for i in hit:
    p = pts[i]
    sp.set_location_at_spline_point(i, unreal.Vector(p.x, p.y, new_z[i]), unreal.SplineCoordinateSpace.WORLD, False)
sp.update_spline()
pz = [sp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD) for i in range(n)]
for i in range(max(0, hit[0] - 1), min(n, hit[-1] + 2)):
    t = sp.get_tangent_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD)
    txy = math.hypot(t.x, t.y)
    sl = []
    for a, b in ((i - 1, i), (i, i + 1)):
        if 0 <= a and b < n:
            sl.append((pz[b].z - pz[a].z) / max(1.0, math.hypot(pz[b].x - pz[a].x, pz[b].y - pz[a].y)))
    if len(sl) == 2:
        slope = 0.0 if sl[0] >= 0 or sl[1] >= 0 else 2 * sl[0] * sl[1] / (sl[0] + sl[1])
    else:
        slope = min(0.0, sl[0]) if sl else 0.0
    tt = unreal.Vector(t.x, t.y, slope * txy)
    sp.set_tangents_at_spline_point(i, tt, tt, unreal.SplineCoordinateSpace.WORLD, False)
sp.update_spline()
print(f"{TAG} Punkte {[f'{dist[i]:.0f} m: {pts[i].z / M:.2f} -> {new_z[i] / M:.2f}' for i in hit]}")
# Das Water-Plugin gräbt das Bett nur nach einer Eigenschafts-Änderung am Wasser neu; Spline-Punkte aus Python lösen das nicht
# aus (05.10.: Spiegel 1,2 m tiefer, Bett blieb -> "flach") -> "Wirkt auf Landschaft" kurz aus und wieder ein
comp = river.get_water_body_component()
comp.set_editor_property("affects_landscape", False)
comp.set_editor_property("affects_landscape", True)
for ls in eas.get_all_level_actors():
    if type(ls) is unreal.Landscape:
        ls.force_layers_full_update()
st = {"t": 0.0, "h": None}


def tick(dt):
    st["t"] += dt
    if st["t"] < 8.0:
        return
    unreal.unregister_slate_post_tick_callback(st["h"])
    try:
        # neu gerechnete Höhen werden sonst nicht immer mitgespeichert (05.10.: Spiel zeigte das alte Bett)
        for lp in eas.get_all_level_actors():
            if isinstance(lp, unreal.LandscapeProxy):
                lp.modify()
        now = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
        mine = [p for p in now if p.get_name() not in DIRTY_BEFORE]
        ok = unreal.EditorLoadingAndSavingUtils.save_packages(mine, True)
        unreal.log_warning(f"{TAG} gespeichert {ok}: {len(mine)} eigene Pakete; offen gelassen (S7even): {len(DIRTY_BEFORE)} FERTIG")
    except Exception as e:
        unreal.log_warning(f"{TAG} FEHLER {e!r} (nicht gespeichert)")


st["h"] = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} Landschaft wird neu gerechnet, Speichern in 8 s (Editor-Log)")
