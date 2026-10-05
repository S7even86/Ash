"""Prüft Fluss und Seen im Brushify-Tal (05.10., nach build_valley_water.py). Nur lesend, Editor offen, kein Play.
Fluss Ash_Fluss alle 10 m: Wasserspiegel (Spline-Höhe) gegen die Landschaft
  - Mitte: Boden unter dem Wasser (sonst kein Wasser sichtbar); Tiefe < 1,1 m wird als "flach" gemeldet
  - Ufer (halbe Breite + 2 m, beide Seiten): Boden mindestens auf Wasserhöhe (sonst läuft es über) – außer das Ufer liegt in einem See
  - Gefälle: Spiegel steigt nirgends an
Jeder See Ash_See*: innen mind. 80 % Wasser, tiefste Stelle >= 2 m, Ufer 3 m außerhalb nicht tiefer als der Spiegel.
Aufruf: ue_remote.py "G:/Game/Tools/check_valley_river.py" --project Ash"""
import math
import unreal

TAG = "ASH-FLUSSCHECK"
M = 100.0
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
river = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == "Ash_Fluss"), None)
if river is None:
    raise RuntimeError(f"{TAG} FAILED kein Ash_Fluss")
sp, comp = river.get_water_spline(), river.get_water_body_component()
IGNORE = [a for a in eas.get_all_level_actors() if not isinstance(a, unreal.LandscapeProxy)]


def ground(x, y):
    h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 60000), unreal.Vector(x, y, -60000),
                                               unreal.TraceTypeQuery.ECC_VISIBILITY, True, IGNORE, unreal.DrawDebugTrace.NONE, True)
    return h.to_tuple()[4].z if h else None


lakes = {}
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Ash_See") and isinstance(a, unreal.WaterBodyLake):
        lsp = a.get_water_spline()
        lakes[a.get_actor_label()] = [lsp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD)
                                      for i in range(lsp.get_number_of_spline_points())]


def inside(poly, x, y):
    c = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a.y > y) != (b.y > y) and x < (b.x - a.x) * (y - a.y) / (b.y - a.y) + a.x:
            c = not c
    return c


def in_any_lake(x, y):
    return any(inside(p, x, y) for p in lakes.values())


L = sp.get_spline_length()
dry, shallow, spill, rise, prev, n = [], [], [], [], None, 0
d = 0.0
while d <= L:
    p = sp.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
    t = sp.get_direction_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
    key = sp.get_input_key_value_at_distance_along_spline(d)
    half = comp.get_river_width_at_spline_input_key(key) / 2
    nx, ny = -t.y, t.x
    ln = math.hypot(nx, ny) or 1
    nx, ny = nx / ln, ny / ln
    g = ground(p.x, p.y)
    if g is not None:
        n += 1
        if g >= p.z:
            dry.append(round(d / M))
        elif p.z - g < 110:
            shallow.append(round(d / M))
        for side in (-1, 1):
            bx, by = p.x + nx * (half + 200) * side, p.y + ny * (half + 200) * side
            gb = ground(bx, by)
            if gb is not None and gb < p.z - 20 and not in_any_lake(bx, by):
                spill.append(f"{d / M:.0f}{'L' if side < 0 else 'R'}({(p.z - gb) / M:.1f})")
    if prev is not None and p.z > prev + 5:
        rise.append(round(d / M))
    prev = p.z
    d += 1000
end = sp.get_location_at_spline_point(sp.get_number_of_spline_points() - 1, unreal.SplineCoordinateSpace.WORLD)
print(f"{TAG} Fluss: {n} Proben ueber {L / M:.0f} m, Ende bei X {end.x / M:.0f} Y {end.y / M:.0f}")
print(f"{TAG} trocken (Boden ueber Wasser) {len(dry)}: {dry[:30]}")
print(f"{TAG} flach (<1,1 m) {len(shallow)}: {shallow[:30]}")
print(f"{TAG} Ufer zu niedrig {len(spill)}: {spill[:30]}")
print(f"{TAG} Anstieg {len(rise)}: {rise[:30]}")
ok = not dry and not spill and not rise
for name, poly in sorted(lakes.items()):
    lvl = poly[0].z
    cx, cy = sum(p.x for p in poly) / len(poly), sum(p.y for p in poly) / len(poly)
    wet = dryl = 0
    deepest = 0.0
    xs, ys = [p.x for p in poly], [p.y for p in poly]
    for x in range(int(min(xs)), int(max(xs)), 400):
        for y in range(int(min(ys)), int(max(ys)), 400):
            if inside(poly, x, y):
                gz = ground(x, y)
                if gz is not None:
                    if gz < lvl:
                        wet += 1
                        deepest = max(deepest, lvl - gz)
                    else:
                        dryl += 1
    low_shore = []
    for p in poly:
        dx, dy = p.x - cx, p.y - cy
        ln = math.hypot(dx, dy) or 1
        bx, by = p.x + dx / ln * 300, p.y + dy / ln * 300
        gz = ground(bx, by)
        on_river = min(math.hypot(bx - q.x, by - q.y) for q in
                       (sp.get_location_at_distance_along_spline(s, unreal.SplineCoordinateSpace.WORLD) for s in range(0, int(L), 500))) < 1500
        if gz is not None and gz < lvl - 20 and not on_river:
            low_shore.append(round((lvl - gz) / M, 1))
    good = wet >= 4 * dryl and deepest >= 200 and not low_shore
    print(f"{TAG} {name}: Spiegel {lvl / M:.2f} m, {(max(xs) - min(xs)) / M:.0f} x {(max(ys) - min(ys)) / M:.0f} m, Wasser {wet} / "
          f"trocken {dryl} Proben (4 m), tiefste Stelle {deepest / M:.1f} m, Ufer zu niedrig {len(low_shore)} {low_shore} -> "
          f"{'ok' if good else 'FEHLER'}")
    ok = ok and good
print(f"{TAG} {'PASSED' if ok else 'FAILED'}")
