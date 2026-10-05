"""Fluss im Brushify-Tal fertig machen (05.10., S7even: "ich hab ihn erstmal grob gezogen, kannst du ihn zuende machen?" und
"ich will, dass der Fluss seinen Weg ebnet, da ich das Tal runter komme").
Nimmt den von Hand gezogenen WaterBodyRiver (Verlauf X/Y bleibt) und
  1. setzt die Höhen der Punkte auf ein stetig fallendes Gefälle aus dem Original-Gelände (Ash/Saved/Valley/river_terrain.json,
     Tools/river_terrain_profile.py): Wasser 0,8 m unter dem tiefsten Boden der Talsohle, nie ansteigend, mind. 0,25 m je 100 m.
     Rücken im Weg werden so durchschnitten, Senken aufgefüllt (Blend Mode Alpha Blend);
  2. Breite 12 m an der Quelle bis 20 m am Ende, Tiefe 1,4 bis 2,4 m (Schwimmen ab ~1,1 m), Ufer-Übergang 20 m;
  3. benennt ihn Ash_Fluss (Ordner Ash/Wasser) wie im alten Tal, damit die Wasser-Werkzeuge (build_water_volumes.py) ihn finden;
  4. prüft ~8 s später (Landschaft ist neu gerechnet) alle Meshes bis 35 m vom Fluss: Klippen mitten im Flussbett werden
     gelöscht, schwebende Felsen/Klippen auf den neuen Boden gesenkt. Ergebnis im Editor-Log (ASH-FLUSS).
Speichert am Ende alle geänderten Karten-Pakete (Fluss, Landschaft, Felsen).
Aufruf: ue_remote.py "G:/Game/Tools/finish_valley_river.py" --project Ash"""
raise RuntimeError("ersetzt durch build_valley_water.py (05.10.) - speichert alles Ungespeicherte, nicht mehr benutzen")
import json
import math
import unreal

TAG = "ASH-FLUSS"
M = 100.0
W0, W1, D0, D1 = 12.0, 20.0, 1.4, 2.4
BELOW, MIN_DROP = 0.8, 0.0025
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshValley."):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")
rivers = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.WaterBodyRiver)]
if len(rivers) != 1:
    raise RuntimeError(f"{TAG}: {len(rivers)} Flüsse in der Karte, erwartet 1")
river = rivers[0]
sp = river.get_water_spline()
comp = river.get_water_body_component()
n = sp.get_number_of_spline_points()

# 1. Gefälle aus dem Original-Gelände
prof = json.load(open("G:/Game/Ash/Saved/Valley/river_terrain.json"))["proben"]
ss, floor = [], []
for s, x, y, *h in prof:
    v = [z for z in h[1:4] if z is not None]          # Mitte und 5 m seitlich = Talsohle
    if v:
        ss.append(s)
        floor.append(min(v))
z = []
for i, f in enumerate(floor):
    t = f - BELOW
    if z:
        t = min(t, z[-1] - MIN_DROP * (ss[i] - ss[i - 1]))
    z.append(t)
# leicht glätten (gleitendes Mittel über 5 Proben = 20 m), danach wieder streng fallend
zs = [sum(z[max(0, i - 2):i + 3]) / len(z[max(0, i - 2):i + 3]) for i in range(len(z))]
for i in range(1, len(zs)):
    zs[i] = min(zs[i], zs[i - 1] - MIN_DROP * (ss[i] - ss[i - 1]))


def at(s):
    if s <= ss[0]:
        return zs[0]
    for i in range(1, len(ss)):
        if s <= ss[i]:
            f = (s - ss[i - 1]) / (ss[i] - ss[i - 1])
            return zs[i - 1] + f * (zs[i] - zs[i - 1])
    return zs[-1]


L = sp.get_spline_length() / M
pts = []
for i in range(n):
    p = sp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD)
    s = sp.get_distance_along_spline_at_spline_point(i) / M
    pts.append((p.x, p.y, at(s) * M, s))
river.modify()
for i, (x, y, zz, s) in enumerate(pts):
    sp.set_location_at_spline_point(i, unreal.Vector(x, y, zz), unreal.SplineCoordinateSpace.WORLD, i == n - 1)
print(f"{TAG} Gefälle: Quelle {pts[0][2] / M:.1f} m, Ende {pts[-1][2] / M:.1f} m, Länge {L:.0f} m; Punkte " +
      " ".join(f"{p[2] / M:.1f}" for p in pts))

# 2. Breite/Tiefe je Punkt (Kurven im Unterobjekt WaterSplineMetadata, siehe setup_valley_river.py) + Ufer
meta = unreal.find_object(None, river.get_path_name() + ".WaterSplineMetadata")
if meta is None:
    raise RuntimeError(f"{TAG}: WaterSplineMetadata nicht gefunden")


def curve(a, b):
    c = unreal.InterpCurveFloat()
    c.import_text("(Points=(" + ",".join(f"(InVal={i}.000000,OutVal={(a + (b - a) * p[3] / L) * M:.6f},InterpMode=CIM_CurveAuto)"
                                         for i, p in enumerate(pts)) + "))")
    return c


meta.modify()
meta.set_editor_property("RiverWidth", curve(W0, W1))   # Python-Name ohne Unterstrich (05.10. gemessen)
meta.set_editor_property("depth", curve(D0, D1))
hs = comp.get_editor_property("water_heightmap_settings")
hs.import_text("(BlendMode=AlphaBlend,FalloffSettings=(FalloffMode=Width,FalloffAngle=45.000000,FalloffWidth=2000.000000,"
               "EdgeOffset=256.000000,ZOffset=16.000000),Effects=(Blurring=(bBlurShape=True,Radius=2)))")
comp.modify()
comp.set_editor_property("water_heightmap_settings", hs)
cs = comp.get_editor_property("curve_settings")
cs.import_text(f"(bUseCurveChannel=True,ElevationCurveAsset=\"/Script/Engine.CurveFloat'/Water/Curves/FloatCurve.FloatCurve'\","
               f"ChannelEdgeOffset=0.000000,ChannelDepth={D1 * M:.6f},CurveRampWidth=512.000000)")
comp.set_editor_property("curve_settings", cs)
sp.k2_synchronize_and_broadcast_data_change()
widths = [comp.get_river_width_at_spline_input_key(k) / M for k in range(n)]
depths = [comp.get_river_depth_at_spline_input_key(k) / M for k in range(n)]
print(f"{TAG} Breite {widths[0]:.1f}..{widths[-1]:.1f} m, Tiefe {depths[0]:.1f}..{depths[-1]:.1f} m")
if abs(widths[0] - W0) > 0.2 or abs(depths[-1] - D1) > 0.2:
    raise RuntimeError(f"{TAG} FAILED Breite/Tiefe nicht übernommen")

# 3. Name wie im alten Tal
river.set_actor_label("Ash_Fluss")
river.set_folder_path("Ash/Wasser")

# 4. Meshes am Fluss nach dem Neuberechnen der Landschaft prüfen
samples = [(sp.get_location_at_distance_along_spline(d * M, unreal.SplineCoordinateSpace.WORLD), d) for d in range(0, int(L) + 1, 4)]
IGNORE = [a for a in eas.get_all_level_actors() if not isinstance(a, unreal.LandscapeProxy)]
state = {"t": 0.0, "h": None, "refreshed": False}


def ground(x, y):
    h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 60000), unreal.Vector(x, y, -60000),
                                               unreal.TraceTypeQuery.ECC_VISIBILITY, True, IGNORE, unreal.DrawDebugTrace.NONE, True)
    return h.to_tuple()[4].z if h else None


def check():
    deleted, lowered, ok = [], [], 0
    for a in list(eas.get_all_level_actors()):
        if not isinstance(a, unreal.StaticMeshActor) or not a.static_mesh_component.static_mesh:
            continue
        l = a.get_actor_location()
        d, ds = min((math.hypot(l.x - p.x, l.y - p.y), dd) for p, dd in samples)
        if d > 3500:
            continue
        name = a.static_mesh_component.static_mesh.get_name()
        half = (W0 + (W1 - W0) * ds / L) / 2 * M
        if "Cliff" in name and d < half + 300:
            deleted.append(f"{a.get_actor_label()}({d / M:.0f} m)")
            eas.destroy_actor(a)
            continue
        g = ground(l.x, l.y)
        c, e = a.get_actor_bounds(False)
        bottom = c.z - e.z
        if g is not None and bottom > g + 30:
            a.modify()
            a.set_actor_location(unreal.Vector(l.x, l.y, l.z - (bottom - g) - 30), False, False)
            lowered.append(f"{a.get_actor_label()}({(bottom - g) / M:.1f} m)")
        else:
            ok += 1
    return deleted, lowered, ok


def tick(dt):
    state["t"] += dt
    if not state["refreshed"] and state["t"] > 3:
        # Fluss-Netz neu aufbauen (sonst bleibt er nach Änderungen unsichtbar, siehe setup_valley_river.py)
        for i, (x, y, zz, s) in enumerate(pts):
            sp.set_location_at_spline_point(i, unreal.Vector(x, y, zz), unreal.SplineCoordinateSpace.WORLD, i == n - 1)
        sp.k2_synchronize_and_broadcast_data_change()
        # Landschaft komplett neu rechnen: sonst übernehmen einzelne Landschafts-Teile das Flussbett nicht (05.10.: Teil 0_0_0 blieb alt)
        for ls in eas.get_all_level_actors():
            if type(ls) is unreal.Landscape:
                ls.force_layers_full_update()
        state["refreshed"] = True
    if state["t"] < 10:
        return
    unreal.unregister_slate_post_tick_callback(state["h"])
    deleted, lowered, ok = check()
    unreal.log_warning(f"{TAG} Klippen im Flussbett gelöscht {len(deleted)}: {deleted}")
    unreal.log_warning(f"{TAG} schwebende Meshes gesenkt {len(lowered)}: {lowered}; ok {ok}")
    unreal.log_warning(f"{TAG} gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)} FERTIG")


state["h"] = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} Prüfung der Meshes und Speichern folgen in ~10 s (Editor-Log)")
