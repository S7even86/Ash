"""Orte im Brushify-Tal an S7evens Markierungen (05.10., S7even: Banditenlager und Ruine "ja mach das erstmal so").
Baut wie populate_new_valley.py (altes Tal) – erste Anordnung, S7even verschiebt und ergänzt von Hand:
  banditenlager  an der Note POI_Banditenlager: Palisadenring (Brushify-Fort-Wände, Tor Richtung Spielerstart, kaputte Wand als
                 Schleichweg), 2 Türme, Lagerfeuer (BP_AshCampfire), 4 Zelte + Anführerzelt mit Truhe/Waffen, Kram, 6 Banditen-
                 Plätze (TargetPoints Bandit_Nah_1..3, Bandit_Bogen_1..2 auf den Türmen, Bandit_Anfuehrer) -> danach
                 place_bandit_camp.py (Verwalter/Spawner aus Paket 7b).
  ruine          an der Note POI_Ruine: Siegelplatz (ModularLostRuinKit) mit 5 Ruinenteilen im Kreis, Marker Ruine_Siegel und
                 3 Ruine_Wache_Spawn.
Mitte = flachste Stelle bis 40 m um die Note (das Gelände am Lager steigt um 23 m an). Innerhalb des Rings werden nur
unveränderte Demo-Meshes entfernt (Name + Lage wie in der Original-Demokarte, Ash/Saved/Valley/lager_demo_actors.json) –
nie etwas, das S7even gesetzt oder bewegt hat. Mehrfach ausführbar (Ordner wird ersetzt). Speichert nur, wenn vorher nichts
anderes ungespeichert war.
  banditendorf   das Demo-Dorf um das Lager gehört dazu (05.10.): 2 Feuer, 2 Zelte, Kram, Bandit_Nah_4..7, Bandit_Bogen_3..4.
Aufruf: ue_remote.py "G:/Game/Tools/build_valley_pois.py banditenlager,banditendorf,ruine" --project Ash   (L_AshValley offen, kein Play)"""
import json
import math
import random
import sys
import unreal

TAG = "ASH-POI"
MAP = "/Game/Ash/World/Maps/L_AshValley"
M = 100.0
V = "/Game/Vendor/"
BF = V + "Brushify/DesignPacks/Fantasy/Buildings/Geometry/"
BP = V + "Brushify/DesignPacks/Fantasy/Props/"
RK = V + "ModularLostRuinKit/Models/"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")
dirty_before = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
rnd = random.Random(5102026)
DEMO = json.load(open("G:/Game/Ash/Saved/Valley/lager_demo_actors.json"))
_cache = {}


def asset(path):
    if path not in _cache:
        a = unreal.load_asset(path)
        if a is None:
            raise RuntimeError(f"{TAG}: fehlt {path}")
        _cache[path] = a.generated_class() if isinstance(a, unreal.Blueprint) else a
    return _cache[path]


_not_land = None


def ground_only(x, y):
    """Bodenhöhe (m) nur aus der Landschaft."""
    global _not_land
    if _not_land is None:
        _not_land = [a for a in eas.get_all_level_actors() if not isinstance(a, unreal.LandscapeProxy)]
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x * M, y * M, 60000), unreal.Vector(x * M, y * M, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, _not_land, unreal.DrawDebugTrace.NONE, True)
    if not hit:
        raise RuntimeError(f"{TAG}: kein Boden bei ({x:.0f}, {y:.0f})")
    return hit.to_tuple()[4].z / M


def note(name):
    n = next((a for a in eas.get_all_level_actors() if isinstance(a, unreal.Note) and name in a.get_actor_label()), None)
    if n is None:
        raise RuntimeError(f"{TAG}: Markierung {name} fehlt")
    l = n.get_actor_location()
    return l.x / M, l.y / M


def flattest(nx, ny, radius, search=40.0, step=5.0):
    """Mitte mit dem kleinsten Höhenunterschied auf einer Scheibe 'radius' um sie, höchstens 'search' m von der Note."""
    best = None
    k = int(search / step)
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            cx, cy = nx + i * step, ny + j * step
            if math.hypot(cx - nx, cy - ny) > search:
                continue
            hs = [ground_only(cx, cy)] + [ground_only(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
                                          for r in (radius * 0.5, radius) for a in range(0, 360, 45)]
            score = (max(hs) - min(hs)) + 0.02 * math.hypot(cx - nx, cy - ny)
            if best is None or score < best[0]:
                best = (score, cx, cy, max(hs) - min(hs))
    return best[1], best[2], best[3]


def clear(folder):
    n = 0
    for a in eas.get_all_level_actors():
        f = str(a.get_folder_path())
        if f == folder or f.startswith(folder + "/"):
            eas.destroy_actor(a)
            n += 1
    global _not_land
    _not_land = None
    return n


def clear_demo(cx, cy, r):
    """Unveränderte Demo-Meshes (Name + Lage wie im Original) mit Mitte im Kreis entfernen."""
    gone = []
    for a in eas.get_all_level_actors():
        if not isinstance(a, unreal.StaticMeshActor):
            continue
        lb = a.get_actor_label()
        l = a.get_actor_location()
        o = DEMO.get(lb)
        if o is None or math.hypot(l.x - o[0], l.y - o[1]) > 100 or abs(l.z - o[2]) > 100:
            continue                                          # von S7even gesetzt/bewegt -> nie anfassen
        if math.hypot(l.x / M - cx, l.y / M - cy) <= r:
            gone.append(lb)
            eas.destroy_actor(a)
    global _not_land
    _not_land = None
    return gone


def rot2(dx, dy, yaw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return dx * c - dy * s, dx * s + dy * c


def place(folder, label, path, x, y, yaw=0.0, dz=0.0, sink=0.15):
    """Mesh-Mitte auf (x, y), Unterkante auf dem tiefsten Boden der Grundfläche minus 'sink'. Blueprints: Ursprung auf den Boden."""
    a = asset(path)
    if isinstance(a, unreal.StaticMesh):
        b = a.get_bounds()
        rx, ry = rot2(b.origin.x, b.origin.y, yaw)
        px, py = x - rx / M, y - ry / M
        ex, ey = b.box_extent.x / M, b.box_extent.y / M
        corners = [rot2(sx * ex, sy * ey, yaw) for sx in (-0.9, 0.9) for sy in (-0.9, 0.9)]
        gz = min([ground_only(x + cx, y + cy) for cx, cy in corners] + [ground_only(x, y)])
        bottom = (b.origin.z - b.box_extent.z) / M
        act = eas.spawn_actor_from_object(a, unreal.Vector(px * M, py * M, (gz - bottom - sink + dz) * M), unreal.Rotator(0, 0, yaw))
    else:
        act = eas.spawn_actor_from_class(a, unreal.Vector(x * M, y * M, (ground_only(x, y) + dz) * M), unreal.Rotator(0, 0, yaw))
    if act is None:
        raise RuntimeError(f"{TAG}: konnte {path} nicht setzen")
    act.set_actor_label(label)
    act.set_folder_path(folder)
    return act


def marker(folder, label, x, y, dz=1.0):
    t = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x * M, y * M, (ground_only(x, y) + dz) * M))
    t.set_actor_label(label)
    t.set_folder_path(folder)
    return t


def ring(cx, cy, r, ang):
    return cx + r * math.cos(math.radians(ang)), cy + r * math.sin(math.radians(ang))


def face(x, y, tx, ty):
    return math.degrees(math.atan2(ty - y, tx - x))


def start_point():
    ps = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == "PlayerStart_Ash_1"), None)
    l = ps.get_actor_location() if ps else unreal.Vector(132200, 114700, 0)
    return l.x / M, l.y / M


def sec_banditenlager():
    f = "Ash/Banditenlager"
    nx, ny = note("POI_Banditenlager")
    seg_len, n = 13.0, 8                              # Wandstück 15 m lang -> 2 m Überlappung an den Ecken
    r = seg_len / (2 * math.sin(math.pi / n))        # ~17 m
    cx, cy, rise = flattest(nx, ny, r + 2)
    gone = clear_demo(cx, cy, r + 3)
    gate = face(cx, cy, *start_point())               # Tor Richtung Spielerstart
    for i in range(n):
        a = gate + i * 360.0 / n
        x, y = ring(cx, cy, r, a)
        if i == 0:
            place(f + "/Palisade", "Lager_Tor", BF + "Fort/Gate/S_Fort", x, y, yaw=a, sink=0.4)
        elif i == n // 2:
            place(f + "/Palisade", "Lager_Wand_kaputt_Schleichweg", BF + "Fort/Walls/Wall_01_Destroyed/S_Wall_01_Destroyed", x, y, yaw=a, sink=0.4)
        else:
            place(f + "/Palisade", f"Lager_Wand_{i}", BF + "Fort/Walls/Wall_01/S_Wall_01", x, y, yaw=a, sink=0.4)
    towers = []
    for i, off in enumerate((-32, 32)):
        x, y = ring(cx, cy, r - 6, gate + off)
        towers.append((x, y))
        place(f + "/Tuerme", f"Lager_Turm_{i + 1}", BF + "Fort/Tower/Tower_01/S_Tower_01", x, y, yaw=gate + off + 180, sink=0.3)
    place(f + "/Feuer", "Lager_Lagerfeuer", "/Game/Ash/Items/BP_AshCampfire", cx, cy)
    for i, a in enumerate((20, 140, 260)):
        x, y = ring(cx, cy, 3.0, a)
        place(f + "/Feuer", f"Lager_Sitzstamm_{i + 1}", BP + "WoodenLogs/S_WoodenLog_02", x, y, yaw=a + 90)
    for i, a in enumerate((150, 185, 255, 290)):
        x, y = ring(cx, cy, 11, gate + a)
        place(f + "/Zelte", f"Lager_Zelt_{i + 1}", BF + "Tents/Tent_01/S_Tent_01", x, y, yaw=face(x, y, cx, cy) + 90)
    lx, ly = ring(cx, cy, 11, gate + 220)
    place(f + "/Anfuehrer", "Lager_Anfuehrer_Zelt", BF + "Tents/Tent_02/S_Tent_02", lx, ly, yaw=face(lx, ly, cx, cy) + 90)
    for i, (dd, path, nm) in enumerate(((5.5, "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1", "Truhe"),
                                         (7.0, BP + "Sword/S_Sword", "Schwert"), (7.6, BP + "Shield/S_Shield", "Schild"),
                                         (8.2, BP + "Quiver/S_Arrow_Quiver_01", "Koecher"))):
        x, y = ring(lx, ly, dd, face(lx, ly, cx, cy) + 30 + i * 12)
        place(f + "/Anfuehrer", f"Lager_Anfuehrer_{nm}", path, x, y, yaw=rnd.uniform(0, 360))
    props = [("Fass", BP + "Barrels/S_Barrel", 4), ("Kiste", BP + "Crate/S_Crate_01", 4), ("Sack", BP + "PotatoSack/S_PotatoSackLeaning_01", 3),
             ("Holzstapel", BP + "WoodenLogs/S_WoodLogsPile_01", 2), ("Gerbrahmen", BP + "TanningWrack/S_TanningRack_01", 1),
             ("Zielscheibe", BP + "ArcheryTarget_01/S_ArcheryTarget_01", 1), ("Kochtopf", BP + "MetalPot/S_MetalPotHanging", 1)]
    for name, path, k in props:
        for i in range(k):
            x, y = ring(cx, cy, rnd.uniform(6, 14), gate + rnd.uniform(60, 300))
            place(f + "/Kram", f"Lager_{name}_{i + 1}", path, x, y, yaw=rnd.uniform(0, 360))
    for i, a in enumerate((-12, 0, 12)):
        marker(f + "/Banditen", f"Bandit_Nah_{i + 1}", *ring(cx, cy, 8, gate + a))
    for i, (tx, ty) in enumerate(towers):
        marker(f + "/Banditen", f"Bandit_Bogen_{i + 1}", tx, ty, dz=7.5)
    marker(f + "/Banditen", "Bandit_Anfuehrer", *ring(lx, ly, 4, face(lx, ly, cx, cy)))
    print(f"{TAG} Banditenlager Mitte X {cx:.0f} Y {cy:.0f} ({math.hypot(cx - nx, cy - ny):.0f} m von der Note, "
          f"Höhenunterschied im Ring {rise:.1f} m), Tor Richtung Start, {len(gone)} Demo-Meshes im Ring entfernt: {gone}")


def sec_ruine():
    """Siegelruine (05.10. abends): verfallene Festung aus den grauen Brushify-Fort-Teilen (passen zum Fels im Tal; die
    Lost-Ruin-Teile waren orangefarbener Sandstein). Etwa 26 x 26 m: zerstörte Mauern mit Lücken, Ecken, ein Turm als
    Silhouette, Säulengang zur Mitte, Schuttfelder. In der Mitte das Siegel (Lost-Ruin-Kit, bewusst als Blickfang) mit
    Reliktsteinen. Tor Richtung Dorf/Lager."""
    f = "Ash/Orte/Ruine"
    nx, ny = note("POI_Ruine")
    cx, cy, rise = flattest(nx, ny, 15.0, search=30.0)
    gone = clear_demo(cx, cy, 20)
    W = BF + "Fort/Walls/"
    R = BF + "Fort/Rubble/"
    gate = face(cx, cy, 1412, 821)                      # Tor schaut zum Dorf (Banditenlager)

    def at(dx, dy):
        """Punkt im Hof-Raster: dx nach vorne (Tor), dy nach rechts, in m."""
        r = math.radians(gate)
        return cx + dx * math.cos(r) - dy * math.sin(r), cy + dx * math.sin(r) + dy * math.cos(r)

    n = [0]

    def put(sub, name, path, dx, dy, yaw=0.0, sink=0.3):
        n[0] += 1
        x, y = at(dx, dy)
        return place(f + "/" + sub, f"Ruine_{name}_{n[0]}", path, x, y, yaw=gate + yaw, sink=sink)

    # Mauern (Mesh-Längsachse = Y): Seiten und Rückseite, vorne Lücke als Tor zwischen zwei Mauerstücken
    # Seitenmauern laufen von vorn nach hinten (Mesh-Y entlang der Torrichtung -> 90), Vorder-/Rückmauern quer (0)
    put("Mauer", "Mauer", W + "Wall_02_Destroyed/S_Wall_02_Destroyed", 0, 13, yaw=90)
    put("Mauer", "Mauer", W + "Wall_01_Destroyed/S_Wall_01_Destroyed", 0, -13, yaw=90)
    put("Mauer", "Mauer", W + "Wall_03_Destroyed/S_Wall_03_Destroyed", -13, 4, yaw=0)
    put("Mauer", "Mauer", W + "Wall_03_Destroyed/S_Wall_03_Destroyed", 13, 8.5, yaw=0)
    put("Mauer", "Mauer", W + "Wall_03_Destroyed/S_Wall_03_Destroyed", 13, -8.5, yaw=0)
    put("Mauer", "Ecke", W + "WallCorner_01_Destroyed/S_WallCorner_01_Destroyed", -12, -12, yaw=180)
    put("Mauer", "Ecke", W + "WallCorner_01_Destroyed/S_WallCorner_01_Destroyed", 12, 12, yaw=0)
    put("Mauer", "Ecke", W + "WallCorner_01/S_WallCorner_01", 12, -12, yaw=270)
    put("Turm", "Turm", BF + "Fort/Tower/Tower_01/S_Tower_01", -12, 12, yaw=135)
    # Säulengang vom Tor zur Mitte
    for dx in (9, 5):
        for dy in (-3.5, 3.5):
            put("Saeulen", "Saeule", W + "Pillar/S_Pillar_01", dx, dy, yaw=rnd.uniform(-8, 8))
    put("Saeulen", "Saeule", W + "Pillar/S_Pillar_01", -5, -4)
    # Mitte: Siegel und Reliktsteine
    put("Mitte", "Siegelplatz", RK + "Structure/SM_Symbolic_Structure_4X4", 0, 0, sink=0.15)
    for i, (dx, dy) in enumerate(((2.8, 2.8), (2.8, -2.8), (-2.8, 2.8), (-2.8, -2.8))):
        put("Mitte", "Reliktstein", RK + "Nature/Rocks/SM_Relic_Rock_%d" % (i + 1), dx, dy, yaw=rnd.uniform(0, 360))
    # Schutt
    for i, (path, dx, dy) in enumerate(((R + "S_Rubble_02", -6, 7), (R + "S_Rubble_03", 6, -8), (R + "S_Rubble_04", -8, -6),
                                        (R + "S_Rubble_05", 8, 9), (R + "S_WallRubble_01", 0, 11), (R + "S_WallRubble_02", -11, -2),
                                        (R + "S_WallRubble_03", 11, 2), (R + "S_Rubble_01", -18, 0))):
        put("Schutt", "Schutt", path, dx, dy, yaw=rnd.uniform(0, 360), sink=0.1)
    marker(f + "/Marker", "Ruine_Siegel", cx, cy, dz=1.5)
    for i, a_ in enumerate((60, 180, 300)):
        marker(f + "/Marker", f"Ruine_Wache_Spawn_{i + 1}", *ring(cx, cy, 9, gate + a_))
    print(f"{TAG} Ruine Mitte X {cx:.0f} Y {cy:.0f} ({math.hypot(cx - nx, cy - ny):.0f} m von der Note, Höhenunterschied {rise:.1f} m), "
          f"{n[0]} Teile, Tor Richtung Dorf, {len(gone)} Demo-Meshes entfernt")


def free_spot(x, y, search=12.0):
    """Nächste Stelle bis 'search' m um (x, y), an der von oben zuerst die Landschaft getroffen wird (kein Haus/Fels darüber)
    und der Boden im 2-m-Umkreis höchstens 0,8 m ansteigt."""
    for r in [0.0] + [k * 2.0 for k in range(1, int(search / 2) + 1)]:
        for a in range(0, 360, 30 if r else 360):
            px, py = x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))
            hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(px * M, py * M, 60000), unreal.Vector(px * M, py * M, -60000),
                                                         unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
            if not hit or not isinstance(hit.to_tuple()[9], unreal.LandscapeProxy):
                continue
            hs = [ground_only(px + 2 * math.cos(math.radians(b)), py + 2 * math.sin(math.radians(b))) for b in range(0, 360, 90)]
            if max(hs) - min(hs) <= 0.8:
                return px, py
    raise RuntimeError(f"{TAG}: kein freier Platz um ({x:.0f}, {y:.0f})")


def top_of(label):
    """Oberkante (m) und Mitte eines Actors (für Bogenschützen auf Plattformen)."""
    a = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == label), None)
    if a is None:
        return None
    c, e = a.get_actor_bounds(False)
    return c.x / M, c.y / M, (c.z + e.z) / M


def sec_banditendorf():
    """05.10. S7even: "das soll alles das Banditenlager" – das Demo-Dorf rund um den Palisadenring gehört zum Lager.
    Unterer Teil im Westen (zwei Terrassen, z ~27 m und ~16 m): je ein Lagerfeuer mit Zelt und Kram, 4 weitere Nahkämpfer
    zwischen den Häusern, 2 Bogenschützen auf den Holzplattformen. Plätze werden vom Verwalter mitbesetzt (place_bandit_camp.py)."""
    f = "Ash/Banditenlager/Dorf"
    fires = []
    for i, (x, y) in enumerate(((1355.0, 788.0), (1328.0, 842.0))):
        fx, fy = free_spot(x, y)
        fires.append((fx, fy))
        place(f + "/Feuer", f"Lager_Dorf_Lagerfeuer_{i + 1}", "/Game/Ash/Items/BP_AshCampfire", fx, fy)
        for k, a in enumerate((30, 160, 280)):
            sx, sy = ring(fx, fy, 3.0, a)
            place(f + "/Feuer", f"Lager_Dorf_Sitzstamm_{i + 1}_{k + 1}", BP + "WoodenLogs/S_WoodenLog_02", sx, sy, yaw=a + 90)
        tx, ty = free_spot(*ring(fx, fy, 8.0, 200 + i * 90))
        place(f + "/Zelte", f"Lager_Dorf_Zelt_{i + 1}", BF + "Tents/Tent_01/S_Tent_01", tx, ty, yaw=face(tx, ty, fx, fy) + 90)
    props = [("Fass", BP + "Barrels/S_Barrel"), ("Kiste", BP + "Crate/S_Crate_01"), ("Sack", BP + "PotatoSack/S_PotatoSackLeaning_01"),
             ("Holzstapel", BP + "WoodenLogs/S_WoodLogsPile_01")]
    for i in range(8):
        fx, fy = fires[i % 2]
        name, path = props[i % len(props)]
        try:
            px, py = free_spot(*ring(fx, fy, rnd.uniform(5, 12), rnd.uniform(0, 360)), search=8.0)
        except RuntimeError:
            continue                                      # Kram ist verzichtbar, wenn dort alles verbaut ist
        place(f + "/Kram", f"Lager_Dorf_{name}_{i + 1}", path, px, py, yaw=rnd.uniform(0, 360))
    for i, (x, y) in enumerate(((1360.0, 772.0), (1345.0, 800.0), (1320.0, 845.0), (1338.0, 858.0))):
        marker(f + "/Banditen", f"Bandit_Nah_{i + 4}", *free_spot(x, y))
    k = 3
    for lb in ("S_Platform", "S_PlatformStairs"):
        t = top_of(lb)
        if t:
            tp = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(t[0] * M, t[1] * M, (t[2] + 1.0) * M))
            tp.set_actor_label(f"Bandit_Bogen_{k}")
            tp.set_folder_path(f + "/Banditen")
            k += 1
    print(f"{TAG} Banditendorf: Feuer bei {[(round(a), round(b)) for a, b in fires]}, Nahkämpfer 4..7, Bogen 3..{k - 1}")


SECTIONS = {"banditenlager": (sec_banditenlager, "Ash/Banditenlager"), "ruine": (sec_ruine, "Ash/Orte/Ruine"),
            "banditendorf": (sec_banditendorf, "Ash/Banditenlager/Dorf")}
for name in sys.argv[1].split(","):
    fn, folder = SECTIONS[name]
    # Verwalter (place_bandit_camp.py) gehört zum Lager-Ordner, wird beim Neubau mit ersetzt
    removed = clear(folder)
    before = len(eas.get_all_level_actors())
    fn()
    print(f"{TAG} {name}: {removed} alte Actors entfernt, {len(eas.get_all_level_actors()) - before} gesetzt")
if dirty_before:
    print(f"{TAG} NICHT gespeichert: vorher ungespeicherte Änderungen {dirty_before[:5]} – bitte selbst speichern")
else:
    print(f"{TAG} gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
