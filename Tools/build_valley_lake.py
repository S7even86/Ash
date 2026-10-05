"""See am Ende von Ash_Fluss im Brushify-Tal (05.10., S7even wählt "A": Fluss mündet in einen See in der Senke X 912 / Y 616).
Water-Plugin-See (WaterBodyLake), weil er sein Bett selbst gräbt: der Fluss kommt auf ~1 m an, die Senke ist 1–6 m tief
(eine einfache Wasserfläche wie am 04.10. für Seen festgelegt wäre hier nur eine Pfütze; Ruling 05.10.).
  - Uferlinie: Umriss der Senke unterhalb UFER_M (Original-Höhenraster Ash/Saved/Valley/heightgrid.json), 16 Richtungen, geglättet
  - Wasserspiegel = Höhe des letzten Flusspunkts (Fluss mündet ohne Stufe)
  - Bett: bis TIEFE_M unter dem Spiegel, sanft zum Ufer ansteigend; Ufer-Übergang 15 m
Mehrfach ausführbar (ersetzt Ash_See). Speichert alle geänderten Karten-Pakete.
Aufruf: ue_remote.py "G:/Game/Tools/build_valley_lake.py [Ufer-Höhe 6] [Tiefe 4]" --project Ash"""
raise RuntimeError("ersetzt durch build_valley_water.py (05.10.) - speichert alles Ungespeicherte, nicht mehr benutzen")
import json
import math
import sys
import unreal

TAG = "ASH-SEE"
UFER_M = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0
TIEFE_M = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
CENTER = (912.0, 616.0)
M = 100.0
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshValley."):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")
river = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == "Ash_Fluss"), None)
if river is None:
    raise RuntimeError(f"{TAG}: kein Ash_Fluss")
rsp = river.get_water_spline()
level = rsp.get_location_at_spline_point(rsp.get_number_of_spline_points() - 1, unreal.SplineCoordinateSpace.WORLD).z

# Umriss der Senke: Flutfüllung im Original-Raster unter UFER_M, je Richtung der weiteste Punkt
g = json.load(open("G:/Game/Ash/Saved/Valley/heightgrid.json"))
H, N, S = g["h"], g["n"], g["step"]
s = (int(CENTER[0] / S), int(CENTER[1] / S))
seen, st = {s}, [s]
while st:
    i, j = st.pop()
    for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
        if 0 <= a < N and 0 <= b < N and (a, b) not in seen and H[a][b] is not None and H[a][b] < UFER_M:
            seen.add((a, b))
            st.append((a, b))
cx = sum((i + .5) * S for i, _ in seen) / len(seen)
cy = sum((j + .5) * S for _, j in seen) / len(seen)
BINS = 16
rad = [0.0] * BINS
for i, j in seen:
    x, y = (i + .5) * S, (j + .5) * S
    k = int(((math.atan2(y - cy, x - cx) + math.pi) / (2 * math.pi)) * BINS) % BINS
    rad[k] = max(rad[k], math.hypot(x - cx, y - cy) + S / 2)
rad = [r if r > 0 else max(rad) * 0.5 for r in rad]
rad = [(rad[k - 1] + 2 * rad[k] + rad[(k + 1) % BINS]) / 4 for k in range(BINS)]   # glätten
poly = [(cx + r * math.cos(-math.pi + (k + .5) * 2 * math.pi / BINS), cy + r * math.sin(-math.pi + (k + .5) * 2 * math.pi / BINS))
        for k, r in enumerate(rad)]

for a in eas.get_all_level_actors():
    if a.get_actor_label() == "Ash_See":
        eas.destroy_actor(a)
lake = eas.spawn_actor_from_class(unreal.WaterBodyLake, unreal.Vector(cx * M, cy * M, level))
lake.set_actor_label("Ash_See")
lake.set_folder_path("Ash/Wasser")
sp = lake.get_water_spline()
sp.clear_spline_points(False)
for x, y in poly:
    sp.add_spline_point(unreal.Vector(x * M, y * M, level), unreal.SplineCoordinateSpace.WORLD, False)
sp.set_closed_loop(True, False)
sp.update_spline()
comp = lake.get_water_body_component()
comp.set_editor_property("affects_landscape", True)
hs = comp.get_editor_property("water_heightmap_settings")
hs.import_text("(BlendMode=AlphaBlend,FalloffSettings=(FalloffMode=Width,FalloffAngle=45.000000,FalloffWidth=1500.000000,"
               "EdgeOffset=200.000000,ZOffset=16.000000),Effects=(Blurring=(bBlurShape=True,Radius=2)))")
comp.set_editor_property("water_heightmap_settings", hs)
cs = comp.get_editor_property("curve_settings")
cs.import_text(f"(bUseCurveChannel=True,ElevationCurveAsset=\"/Script/Engine.CurveFloat'/Water/Curves/FloatCurve.FloatCurve'\","
               f"ChannelEdgeOffset=0.000000,ChannelDepth={TIEFE_M * M:.6f},CurveRampWidth={min(rad) * 0.6 * M:.6f})")
comp.set_editor_property("curve_settings", cs)
sp.k2_synchronize_and_broadcast_data_change()
size_x = max(p[0] for p in poly) - min(p[0] for p in poly)
size_y = max(p[1] for p in poly) - min(p[1] for p in poly)
print(f"{TAG} Ash_See Mitte {cx:.0f}/{cy:.0f}, {size_x:.0f} x {size_y:.0f} m, Spiegel {level / M:.2f} m, Tiefe {TIEFE_M} m, "
      f"Senke {len(seen) * S * S:.0f} m2 unter {UFER_M} m")

state = {"t": 0.0, "h": None, "refreshed": False}
IGNORE = [a for a in eas.get_all_level_actors() if not isinstance(a, unreal.LandscapeProxy)]


def inside(x, y):
    c = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
    return c


def ground(x, y):
    h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 60000), unreal.Vector(x, y, -60000),
                                               unreal.TraceTypeQuery.ECC_VISIBILITY, True, IGNORE, unreal.DrawDebugTrace.NONE, True)
    return h.to_tuple()[4].z if h else None


def check_meshes():
    # Klippen im See löschen, schwebende Meshes bis 20 m ums Ufer auf den neuen Boden senken
    deleted, lowered = [], []
    rmax = max(rad) + 20
    for a in list(eas.get_all_level_actors()):
        if not isinstance(a, unreal.StaticMeshActor) or not a.static_mesh_component.static_mesh:
            continue
        l = a.get_actor_location()
        if math.hypot(l.x / M - cx, l.y / M - cy) > rmax:
            continue
        name = a.static_mesh_component.static_mesh.get_name()
        if "Cliff" in name and inside(l.x / M, l.y / M):
            deleted.append(a.get_actor_label())
            eas.destroy_actor(a)
            continue
        g = ground(l.x, l.y)
        c, e = a.get_actor_bounds(False)
        bottom = c.z - e.z
        if g is not None and bottom > g + 30:
            a.modify()
            a.set_actor_location(unreal.Vector(l.x, l.y, l.z - (bottom - g) - 30), False, False)
            lowered.append(f"{a.get_actor_label()}({(bottom - g) / M:.1f} m)")
    return deleted, lowered


def tick(dt):
    # nach 3 s: Netz neu aufbauen (sonst bleibt neues Wasser unsichtbar, siehe setup_valley_river.py) und Landschaft komplett neu
    # rechnen (05.10.: Landschafts-Teil 0_0_0 übernahm das Seebett sonst nicht); nach 10 s Meshes prüfen und speichern
    state["t"] += dt
    if not state["refreshed"] and state["t"] > 3:
        for k, (x, y) in enumerate(poly):
            sp.set_location_at_spline_point(k, unreal.Vector(x * M, y * M, level), unreal.SplineCoordinateSpace.WORLD, k == len(poly) - 1)
        sp.k2_synchronize_and_broadcast_data_change()
        for ls in eas.get_all_level_actors():
            if type(ls) is unreal.Landscape:
                ls.force_layers_full_update()
        state["refreshed"] = True
    if state["t"] < 10:
        return
    unreal.unregister_slate_post_tick_callback(state["h"])
    deleted, lowered = check_meshes()
    unreal.log_warning(f"{TAG} Klippen im See gelöscht {len(deleted)}: {deleted}; schwebende Meshes gesenkt {len(lowered)}: {lowered}")
    unreal.log_warning(f"{TAG} gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)} FERTIG")


state["h"] = unreal.register_slate_post_tick_callback(tick)
