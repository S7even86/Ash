"""Straße und Pfade im neuen Tal (Spec 2026-10-04-neues-tal-design.md §3): Straße vom Südostrand über den Start zum Dorf,
Dorf -> Brücke, Brücke -> Felder West, Abzweig zur Wassermühle, Straße zum Hof, Pfad Hof -> Steg -> Banditenlager.
Brushify-Wegstück (S_RoadPlane_Mainroad_Thin, Material Erde/Matsch mit weichen Rändern) als SplineMeshActor alle STEP m, Punkte auf
dem Gelände (Spuren durch Bäume/Foliage hindurch) -> folgt dem Boden ohne Flackern. Ordner Ash/Wege/<Weg>. Im Wasser (näher als
12 m an der Flussmitte) bleibt eine Lücke (Brücke/Steg). Schreibt die Wegpunkte nach Ash/Saved/Valley/roads.json (Freihalten in
plant_valley_forests.py / scatter_valley_ground.py). Mehrfach ausführbar (ersetzt den Ordner Ash/Wege).
Aufruf: ue_remote.py "G:/Game/Tools/place_valley_roads.py" --project Ash --timeout 600   (L_AshValley offen, kein Play)"""
import json
import math
import unreal

TAG = "ASH-WEGE"
MAP = "/Game/Ash/World/Maps/L_AshValley"
M = 100.0
STEP = 5.0
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen")
wpl = unreal.WorldPartitionBlueprintLibrary
wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()
                 if any(k in str(d.get_editor_property("native_class")) for k in ("Landscape", "InstancedFoliageActor"))])
R = "/Game/Vendor/Brushify/Meshes/Roads/"
MESH = unreal.load_asset(R + "Meshes/S_RoadPlane_Mainroad_Thin")
MAT_ROAD = unreal.load_asset(R + "Materials/Dirt/MI_Road_Dirt_01_Inst")
MAT_PATH = unreal.load_asset(R + "Materials/Mud/MI_Road_Mud_02_Inst")
WIDTH_M = MESH.get_bounds().box_extent.y * 2 / M       # Breite des Wegstücks in m
river = json.load(open("G:/Game/Ash/Saved/Valley/river_points.json"))


def river_near(x, y):
    """nächster Punkt + Richtung der sichtbaren Wasser-Spline (wie populate_new_valley.river_dir)"""
    sp = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.WaterBodyRiver))[0].get_water_spline()
    loc = sp.find_location_closest_to_world_location(unreal.Vector(x * M, y * M, 0), unreal.SplineCoordinateSpace.WORLD)
    dv = sp.find_direction_closest_to_world_location(loc, unreal.SplineCoordinateSpace.WORLD)
    return (loc.x / M, loc.y / M, loc.z / M), math.atan2(dv.y, dv.x)


def river_dist(x, y):
    return min(math.hypot(px - x, py - y) for px, py, _ in river)


def bridge_end(x, y, side, off=16.0):
    (px, py, _), d = river_near(x, y)
    return px + side * off * math.cos(d + math.pi / 2), py + side * off * math.sin(d + math.pi / 2)


def ground(x, y):
    top = 60000.0
    for _ in range(6):
        hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x * M, y * M, top), unreal.Vector(x * M, y * M, -60000),
                                                     unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if not hit:
            return None
        t = hit.to_tuple()
        cls = t[9].get_class().get_name() if t[9] else ""
        if cls in ("Landscape", "LandscapeStreamingProxy"):
            return t[4].z / M
        top = t[4].z - 5
    return None


# Brücke (Dorf) und Steg: Enden je Ufer
BE, BW = bridge_end(564, 157, +1, 12.5), bridge_end(564, 157, -1, 12.5)   # Brücke ca. 24 m lang
if BE[1] < BW[1]:
    BE, BW = BW, BE                 # Ostende = größeres Y (Dorf liegt östlich)
SE, SW = bridge_end(-593, -371, +1, 12.5), bridge_end(-593, -371, -1, 12.5)
if SE[1] < SW[1]:
    SE, SW = SW, SE
# Wege: (Name, Breite in m, Material, Punkte X/Y in m)
ROADS = [
    ("Strasse_Sued_Dorf", 5.0, MAT_ROAD, [(-300, 828), (-150, 760), (30, 680), (186, 612), (330, 520), (450, 420), (530, 352), (562, 328)]),
    ("Strasse_Dorf_Bruecke", 4.5, MAT_ROAD, [(571, 321), (568, 260), BE]),
    ("Pfad_Bruecke_FelderWest", 3.0, MAT_PATH, [BW, (480, 40), (400, -40), (358, -70)]),
    ("Pfad_Wassermuehle", 3.0, MAT_PATH, [(450, 420), (380, 432), (345, 436), (328, 434)]),
    ("Strasse_Hof", 4.0, MAT_ROAD, [(-150, 760), (-280, 520), (-360, 300), (-392, 150)]),
    ("Pfad_Hof_Steg", 2.6, MAT_PATH, [(-400, 100), (-470, -60), (-540, -230), SE]),
    ("Pfad_Steg_Banditenlager", 2.4, MAT_PATH, [SW, (-578, -470), (-548, -548)]),
]


def resample(pts):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / STEP))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    out.append(pts[-1])
    # Ecken glätten (3 Durchgänge Mittelwert, Enden fest)
    for _ in range(3):
        out = [out[0]] + [((a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4) for a, b, c in zip(out, out[1:], out[2:])] + [out[-1]]
    return out


for a in eas.get_all_level_actors():
    if str(a.get_folder_path()).startswith("Ash/Wege"):
        eas.destroy_actor(a)
data, total, gaps = {}, 0, 0
for name, width, mat, pts in ROADS:
    p2 = resample(pts)
    p3 = []
    for x, y in p2:
        z = ground(x, y)
        p3.append(None if z is None or river_dist(x, y) < 12 else (x, y, z + 0.04))
    data[name] = {"width": width, "points": [p for p in p3 if p]}
    for i in range(len(p3) - 1):
        a, b = p3[i], p3[i + 1]
        if a is None or b is None:
            gaps += 1
            continue
        pa = p3[i - 1] if i > 0 and p3[i - 1] else a
        pb = p3[i + 2] if i + 2 < len(p3) and p3[i + 2] else b
        seg = math.dist(a, b) * M
        def tan(p, q):
            v = unreal.Vector((q[0] - p[0]) * M, (q[1] - p[1]) * M, (q[2] - p[2]) * M)
            l = v.length()
            return v * (seg / l) if l > 0 else v
        actor = eas.spawn_actor_from_class(unreal.SplineMeshActor, unreal.Vector(a[0] * M, a[1] * M, a[2] * M))
        c = actor.get_editor_property("spline_mesh_component")
        c.set_mobility(unreal.ComponentMobility.STATIC)
        c.set_static_mesh(MESH)
        c.set_material(0, mat)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        s = width / WIDTH_M
        c.set_start_scale(unreal.Vector2D(s, 1.0))
        c.set_end_scale(unreal.Vector2D(s, 1.0))
        c.set_start_and_end(unreal.Vector(0, 0, 0), tan(pa, b), unreal.Vector((b[0] - a[0]) * M, (b[1] - a[1]) * M, (b[2] - a[2]) * M),
                            tan(a, pb), True)
        actor.set_actor_label(f"{name}_{i:03d}")
        actor.set_folder_path(f"Ash/Wege/{name}")
        total += 1
json.dump(data, open("G:/Game/Ash/Saved/Valley/roads.json", "w"))
print(f"{TAG} {total} Wegstücke in {len(ROADS)} Wegen (Lücken am Wasser {gaps}), Brücke {BE}/{BW}, Steg {SE}/{SW}; gespeichert "
      f"{unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
