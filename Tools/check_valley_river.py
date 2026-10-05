"""Prüft den Fluss im Brushify-Tal nach finish_valley_river.py (05.10.). Nur lesend, Editor offen, kein Play.
Alle 10 m entlang Ash_Fluss: Wasserspiegel (Spline-Höhe) gegen die neue Landschaft
  - Mitte: Boden muss unter dem Wasser liegen (sonst kein Wasser sichtbar), Tiefe >= 1,1 m zum Schwimmen ab der Talsohle
  - Ufer (halbe Breite + 2 m, beide Seiten): Boden muss mindestens auf Wasserhöhe liegen (sonst läuft das Wasser über/schwebt)
  - Gefälle: Spiegel steigt nirgends an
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
            gb = ground(p.x + nx * (half + 200) * side, p.y + ny * (half + 200) * side)
            if gb is not None and gb < p.z - 20:
                spill.append(f"{d / M:.0f}{'L' if side < 0 else 'R'}({(p.z - gb) / M:.1f})")
    if prev is not None and p.z > prev + 5:
        rise.append(round(d / M))
    prev = p.z
    d += 1000
print(f"{TAG} {n} Proben ueber {L / M:.0f} m")
print(f"{TAG} trocken (Boden ueber Wasser) {len(dry)}: {dry[:30]}")
print(f"{TAG} flach (<1,1 m) {len(shallow)}: {shallow[:30]}")
print(f"{TAG} Ufer zu niedrig {len(spill)}: {spill[:30]}")
print(f"{TAG} Anstieg {len(rise)}: {rise[:30]}")
print(f"{TAG} {'PASSED' if not dry and not spill and not rise else 'FAILED'}")
