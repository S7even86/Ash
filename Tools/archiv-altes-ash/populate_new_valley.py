"""Bestückt das neue Tal abschnittsweise (Spec docs/superpowers/specs/2026-10-04-neues-tal-design.md §3).
Jeder Abschnitt hat einen eigenen Outliner-Ordner unter "Ash/…" (im Outliner auf-/zuklappbar) und wird bei erneutem Aufruf
komplett ersetzt (vorher alle Actors dieses Ordners löschen). Erste Anordnung – S7even verschiebt/ergänzt von Hand.
Aufruf: ue_remote.py "G:/Game/Tools/populate_new_valley.py <abschnitt>[,<abschnitt>…]" --project Ash
Abschnitte: start, system, banditenlager, dorf, bruecke, steg, wassermuehle, windmuehle, hof, siedlung, kreaturen, woelfe, ruine
Koordinaten in Metern, +X = Norden, +Y = Osten, Ursprung = Kartenmitte. Speichert am Ende alle geänderten Karten-Pakete."""
import json
import math
import random
import sys
import unreal

TAG = "ASH-POP"
MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
M = 100.0
V = "/Game/Vendor/"
BF = V + "Brushify/DesignPacks/Fantasy/Buildings/Geometry/"
BP = V + "Brushify/DesignPacks/Fantasy/Props/"
MH = V + "Medieval_Environment/Medieval_Houses_Vol2/Meshes/Merged/"
RK = V + "ModularLostRuinKit/Models/"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")
rnd = random.Random(4102026)
_cache = {}


def asset(path):
    if path not in _cache:
        a = unreal.load_asset(path)
        if a is None:
            raise RuntimeError(f"{TAG}: fehlt {path}")
        _cache[path] = a.generated_class() if isinstance(a, unreal.Blueprint) else a
    return _cache[path]


def ground(x, y, ignore=()):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x * M, y * M, 60000), unreal.Vector(x * M, y * M, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, list(ignore), unreal.DrawDebugTrace.NONE, True)
    if not hit:
        raise RuntimeError(f"{TAG}: kein Boden bei ({x:.0f}, {y:.0f})")
    return hit.to_tuple()[4].z / M


_landscape = None


def ground_only(x, y):
    """Bodenhöhe nur aus der Landschaft (nicht von bereits gesetzten Häusern/Wänden)."""
    global _landscape
    if _landscape is None:
        _landscape = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
                      if a.get_class().get_name() not in ("Landscape", "LandscapeStreamingProxy")]
    return ground(x, y, ignore=_landscape)


def clear(folder):
    wp = unreal.WorldPartitionBlueprintLibrary      # alle Teile laden (sonst bleiben Objekte in ungeladenen Zellen doppelt liegen, 04.10.)
    wp.load_actors([d.get_editor_property("guid") for d in wp.get_actor_descs()])
    n = 0
    for a in eas.get_all_level_actors():
        f = str(a.get_folder_path())
        if (f == folder or f.startswith(folder + "/")) and not isinstance(a, unreal.PlayerStart):   # Startpunkte gehören setup_new_valley_basics
            eas.destroy_actor(a)
            n += 1
    global _landscape
    _landscape = None
    return n


def rot2(dx, dy, yaw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return dx * c - dy * s, dx * s + dy * c


def place(folder, label, path, x, y, yaw=0.0, z=None, dz=0.0, scale=1.0, centered=True, sink=0.15):
    """Setzt Mesh/Blueprint so, dass die Mesh-Mitte (x, y) trifft und die Unterkante auf dem tiefsten Boden der Grundfläche
    liegt (minus `sink`, damit an Hängen keine Kante schwebt). Blueprints: Ursprung auf den Boden."""
    a = asset(path)
    if isinstance(a, unreal.StaticMesh):
        b = a.get_bounds()
        ox, oy = (b.origin.x * scale, b.origin.y * scale) if centered else (0.0, 0.0)
        rx, ry = rot2(ox, oy, yaw)
        px, py = x - rx / M, y - ry / M
        ex, ey = b.box_extent.x * scale / M, b.box_extent.y * scale / M
        corners = [rot2(sx * ex, sy * ey, yaw) for sx in (-0.9, 0.9) for sy in (-0.9, 0.9)]
        gz = min([ground_only(x + cx, y + cy) for cx, cy in corners] + [ground_only(x, y)]) if z is None else z
        bottom = (b.origin.z - b.box_extent.z) * scale / M
        loc = unreal.Vector(px * M, py * M, (gz - bottom - sink + dz) * M)
        act = eas.spawn_actor_from_object(a, loc, unreal.Rotator(0, 0, yaw))
    else:
        gz = ground_only(x, y) if z is None else z
        act = eas.spawn_actor_from_class(a, unreal.Vector(x * M, y * M, (gz + dz) * M), unreal.Rotator(0, 0, yaw))
    if act is None:
        raise RuntimeError(f"{TAG}: konnte {path} nicht setzen")
    if scale != 1.0:
        act.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    act.set_actor_label(label)
    act.set_folder_path(folder)
    return act


def marker(folder, label, x, y, dz=1.0, z=None):
    t = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x * M, y * M, ((ground_only(x, y) if z is None else z) + dz) * M))
    t.set_actor_label(label)
    t.set_folder_path(folder)
    return t


def ring(cx, cy, r, ang):
    return cx + r * math.cos(math.radians(ang)), cy + r * math.sin(math.radians(ang))


def face(x, y, tx, ty):
    return math.degrees(math.atan2(ty - y, tx - x))


# ------------------------------------------------------------------ Abschnitte
START, DORF = (186, 607), (571, 321)


def sec_start():
    f = "Ash/Start"
    sx, sy = START
    yaw = face(sx, sy, *DORF)                       # Blick zum Dorf
    def at(fwd, side):                              # fwd Meter Richtung Dorf, side Meter nach rechts
        dx, dy = rot2(fwd, side, yaw)
        return sx + dx, sy + dy
    x, y = at(6, -7)
    place(f + "/Lager", "Start_Lagerfeuer", "/Game/Ash/Items/BP_AshCampfire", x, y)
    for i, a in enumerate((0, 120, 240)):
        lx, ly = ring(x, y, 2.4, a)
        place(f + "/Lager", f"Start_Sitzstamm_{i + 1}", BP + "WoodenLogs/S_WoodenLog_01", lx, ly, yaw=a + 90)
    x, y = at(8, 6)
    place(f + "/Lager", "Start_Werkbank", "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Workbench", x, y, yaw=yaw + 180)
    groups = [("Beere", "/Game/Ash/Items/Resources/BP_AshCollectable_Berry", 6, (-14, 16)),
              ("Moos", "/Game/Ash/Items/Resources/BP_AshCollectable_Herb_Moss", 4, (-22, -12)),
              ("Brennnessel", "/Game/Ash/Items/Resources/BP_AshCollectable_Herb_Nettle", 5, (12, -20)),
              ("Schafgarbe", "/Game/Ash/Items/Resources/BP_AshCollectable_Herb_Yarrow", 5, (18, 22))]
    for name, path, n, (fw, sd) in groups:
        for i in range(n):
            x, y = at(fw + rnd.uniform(-4, 4), sd + rnd.uniform(-4, 4))
            place(f + "/Ernte", f"Start_{name}_{i + 1}", path, x, y, yaw=rnd.uniform(0, 360))
    for i, (fw, sd) in enumerate(((-30, -26), (-36, -18))):
        x, y = at(fw, sd)
        place(f + "/Baeume", f"Start_Eiche_{i + 1}", "/Game/Ash/Items/Resources/BP_AshTree_Oak", x, y, yaw=rnd.uniform(0, 360))
    for i, (fw, sd) in enumerate(((-28, 30), (-34, 38), (-40, 26))):
        x, y = at(fw, sd)
        place(f + "/Baeume", f"Start_Fichte_{i + 1}", "/Game/Ash/Items/Resources/BP_AshTree_Spruce", x, y, yaw=rnd.uniform(0, 360))
    for i, (fw, sd) in enumerate(((34, 40), (38, 46))):
        x, y = at(fw, sd)
        place(f + "/Abbau", f"Start_Kupfer_{i + 1}", "/Game/Ash/Items/Resources/BP_AshMine_Copper", x, y, yaw=rnd.uniform(0, 360))
    x, y = at(42, 36)
    place(f + "/Abbau", "Start_Eisen_1", "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Mine/BP_Mine_Iron", x, y, yaw=rnd.uniform(0, 360))
    x, y = at(30, 48)
    place(f + "/Abbau", "Start_Felsen", V + "Brushify/Meshes/Ground/Fantasy/Rocks/FantasyRock_02/S_FantasyRock_02_Cluster", x, y, yaw=30, sink=0.6)
    x, y = at(-10, -32)
    place(f + "/Abbau", "Start_Ton_1", "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Collectable/BP_Collectable_Clay", x, y)


def sec_system():
    f = "Ash/System"
    x0, x1, y0, y1 = -950, 836, -821, 829
    cls = asset("/Game/EasySurvivalRPG/Blueprints/Misc/MapRenderSystem/BP_MapSelectionVolume")
    mv = eas.spawn_actor_from_class(cls, unreal.Vector((x0 + x1) / 2 * M, (y0 + y1) / 2 * M, 0))
    mv.set_actor_label("Ash_Karte_Tal")
    mv.set_folder_path(f)
    box = next((c for c in mv.get_components_by_class(unreal.BoxComponent)), None)
    if box:
        box.set_editor_property("box_extent", unreal.Vector((x1 - x0) / 2 * M, (y1 - y0) / 2 * M, 300 * M))
    lu = eas.spawn_actor_from_class(asset("/Game/EasySurvivalRPG/Blueprints/Misc/QuestSystem/BP_LevelUpdater"),
                                    unreal.Vector(START[0] * M, START[1] * M, (ground_only(*START) + 3) * M))
    lu.set_actor_label("Ash_LevelUpdater")
    lu.set_folder_path(f)
    zone = place(f, "Ash_Bausperre_Dorf", "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Utilities/BP_BlockBuildingZone_Box", DORF[0], DORF[1], dz=0)
    zb = next((c for c in zone.get_components_by_class(unreal.BoxComponent)), None)
    if zb:
        zb.set_editor_property("box_extent", unreal.Vector(110 * M, 110 * M, 40 * M))
    print(f"{TAG} Karte-Box {bool(box)}, Bausperre-Box {bool(zb)}")


def sec_banditenlager():
    f = "Ash/Banditenlager"
    cx, cy = -521, -600
    gate = face(cx, cy, *DORF)                       # Tor Richtung Dorf
    seg_len, n = 13.0, 8                              # Wandstück 15 m lang -> 2 m Überlappung an den Ecken (keine Lücken)
    r = seg_len / (2 * math.sin(math.pi / n))        # ~17 m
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
            a = gate + rnd.uniform(60, 300)
            x, y = ring(cx, cy, rnd.uniform(6, 14), a)
            place(f + "/Kram", f"Lager_{name}_{i + 1}", path, x, y, yaw=rnd.uniform(0, 360))
    for i, a in enumerate((-12, 0, 12)):
        x, y = ring(cx, cy, 8, gate + a)
        marker(f + "/Banditen", f"Bandit_Nah_{i + 1}", x, y)
    for i, (tx, ty) in enumerate(towers):
        marker(f + "/Banditen", f"Bandit_Bogen_{i + 1}", tx, ty, dz=7.5)
    marker(f + "/Banditen", "Bandit_Anfuehrer", *ring(lx, ly, 4, face(lx, ly, cx, cy)))


def sec_dorf():
    f = "Ash/Orte/Dorf"
    cx, cy = DORF
    place(f + "/Platz", "Dorf_Brunnen", BP + "Well/S_StoneWell_01", cx, cy)
    road = face(cx, cy, *START)                       # Ausgang zur Straße (Südost)
    bridge = face(cx, cy, 564, 157)                   # Ausgang zur Brücke (West)
    houses = [("Taverne", MH + "SM_MH_02_Viking_House_03", 44), ("Haendler", MH + "SM_MH_02_House_02", 34),
              ("Heiler", MH + "SM_MH_02_House_03", 38), ("Schmiede", MH + "SM_MH_02_Shelter_01", 36),
              ("Haus_1", MH + "SM_MH_02_House_01", 40), ("Haus_2", MH + "SM_MH_02_Viking_House_01", 42),
              ("Haus_3", MH + "SM_MH_02_Viking_House_05", 36), ("Haus_4", MH + "SM_MH_02_House_02", 50),
              ("Haus_5", MH + "SM_MH_02_Viking_House_01", 58), ("Haus_6", MH + "SM_MH_02_House_01", 62)]
    free = [a for a in range(0, 360, 30) if min(abs((a - road + 180) % 360 - 180), abs((a - bridge + 180) % 360 - 180)) > 25]
    for (name, path, r), a in zip(houses, free + [x + 15 for x in free]):
        x, y = ring(cx, cy, r, a)
        place(f + "/Haeuser", f"Dorf_{name}", path, x, y, yaw=face(x, y, cx, cy) - 90)
    sx, sy = ring(cx, cy, 36, free[3])                # Schmiede-Ausstattung neben dem Unterstand
    place(f + "/Schmiede", "Dorf_Schmiede_Ofen", BP + "Furnace/S_Furnace", *ring(sx, sy, 7, face(sx, sy, cx, cy)))
    place(f + "/Schmiede", "Dorf_Schmiede_Schleifstein", BP + "GrindWheel/S_GrindWheel", *ring(sx, sy, 8, face(sx, sy, cx, cy) + 25))
    hx, hy = ring(cx, cy, 34, free[1])
    place(f + "/Haendler", "Dorf_Haendler_Stand", BF + "Extensions/Awning/S_Awning", *ring(hx, hy, 9, face(hx, hy, cx, cy)), yaw=face(hx, hy, cx, cy))
    for i, a in enumerate((road - 18, road + 18, bridge - 18, bridge + 18)):
        x, y = ring(cx, cy, 24, a)
        place(f + "/Licht", f"Dorf_Laterne_{i + 1}", BP + "LampPost/BP_LampPost", x, y, yaw=a)
    place(f + "/Platz", "Dorf_Wegweiser", BP + "SignPost/S_SignPost_01", *ring(cx, cy, 70, road), yaw=road)
    place(f + "/Platz", "Dorf_Karren", BP + "Cart/S_Cart", *ring(cx, cy, 14, road + 40), yaw=road + 70)
    for i in range(6):
        x, y = ring(cx, cy, rnd.uniform(8, 20), rnd.uniform(0, 360))
        place(f + "/Platz", f"Dorf_Fass_{i + 1}", BP + "Barrels/S_Barrel", x, y, yaw=rnd.uniform(0, 360))


def river_dir(x, y):
    """Fließrichtung (Grad) und nächster Punkt der SICHTBAREN Wasser-Spline (WaterBodyRiver; die Punkte in river_points.json
    weichen nach dem Glätten bis ca. 6 m ab – Brücke stand 04.10. halb im Wasser)."""
    rivers = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.WaterBodyRiver)]
    if not rivers:
        pts = json.load(open("G:/Game/Ash/Saved/Valley/river_points.json"))
        i = min(range(len(pts) - 1), key=lambda k: math.hypot(pts[k][0] - x, pts[k][1] - y))
        a, b = pts[i], pts[i + 1]
        return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), a, b
    sp = rivers[0].get_water_spline()
    loc = sp.find_location_closest_to_world_location(unreal.Vector(x * M, y * M, 0), unreal.SplineCoordinateSpace.WORLD)
    dv = sp.find_direction_closest_to_world_location(loc, unreal.SplineCoordinateSpace.WORLD)
    a = [loc.x / M, loc.y / M, loc.z / M]
    return math.degrees(math.atan2(dv.y, dv.x)), a, [a[0] + dv.x, a[1] + dv.y, a[2]]


def across(folder, label, path, x, y, scale=1.0):
    """Brücke quer über den Fluss: Mesh-Länge (lokal Y) senkrecht zur Fließrichtung, Unterkante auf Uferhöhe."""
    d, a, _ = river_dir(x, y)
    px, py = (a[0], a[1])                              # Mitte auf den Flusslauf ziehen
    yaw = d                                            # lokales Y zeigt dann quer (90° zur Fließrichtung)
    banks = [ground_only(px + 16 * math.cos(math.radians(d + s)), py + 16 * math.sin(math.radians(d + s))) for s in (90, -90)]
    return place(folder, label, path, px, py, yaw=yaw, z=max(banks), scale=scale, sink=0.3)


def sec_bruecke():
    across("Ash/Orte/Bruecke", "Bruecke_Dorf", MH + "SM_MH_02_Bridge_01", 564, 157)


def sec_steg():
    across("Ash/Orte/Steg", "Steg_Wildpfad", MH + "SM_MH_02_Bridge_02", -593, -371, scale=1.35)


def sec_wassermuehle():
    f = "Ash/Orte/Wassermuehle"
    d, a, _ = river_dir(321, 426)
    if math.sin(math.radians(d + 90)) < 0:     # +90° soll nach Osten (+Y, Dorfseite) zeigen
        d += 180
    wx, wy = a[0] + 7.5 * math.cos(math.radians(d + 90)), a[1] + 7.5 * math.sin(math.radians(d + 90))   # Ostufer, Rad im Wasser
    place(f, "Muehle_Rad", V + "Watermills/Meshes/SM_Mill", wx, wy, yaw=d, z=a[2] - 0.4, centered=True, sink=0)
    hx, hy = a[0] + 17 * math.cos(math.radians(d + 90)), a[1] + 17 * math.sin(math.radians(d + 90))
    place(f, "Muehle_Haus", MH + "SM_MH_02_House_02", hx, hy, yaw=d)
    for i in range(3):
        place(f, f"Muehle_Sack_{i + 1}", BP + "PotatoSack/S_PotatoSackLeaning_01", hx + rnd.uniform(-6, 6), hy + rnd.uniform(-6, 6), yaw=rnd.uniform(0, 360))


def field(folder, name, cx, cy, w, h, yaw, crop):
    """Feld w x h m mit Zaun ringsum (Windmills-Zaunstücke 4 m) und Reihen aus UltimateFarming-Pflanzen."""
    corners = [rot2(sx * w / 2, sy * h / 2, yaw) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(4):
        (ax, ay), (bx, by) = corners[k], corners[(k + 1) % 4]
        L = math.hypot(bx - ax, by - ay)
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        for j in range(int(L // 4)):
            t = (j * 4 + 2) / L
            if k == 0 and j == int(L // 8):
                continue                                    # Tor-Lücke
            place(folder + "/Zaun", f"{name}_Zaun_{k}_{j}", V + "Windmills/Meshes/SM_FencePrefab01", cx + ax + (bx - ax) * t, cy + ay + (by - ay) * t, yaw=ang)
    i = 0
    for rx in range(-int(w / 2) + 3, int(w / 2) - 2, 3):
        for ry in range(-int(h / 2) + 3, int(h / 2) - 2, 4):
            ox, oy = rot2(rx, ry, yaw)
            place(folder + "/Pflanzen", f"{name}_Pflanze_{i}", crop, cx + ox, cy + oy, yaw=rnd.uniform(0, 360), sink=0.05)
            i += 1


def sec_windmuehle():
    f = "Ash/Orte/Windmuehle_FelderWest"
    cx, cy = 339, -89
    place(f, "Windmuehle", BF + "Houses/Windmill_01/S_Windmill_01", cx + 30, cy - 25, yaw=40)
    field(f, "FeldWest_Weizen", cx - 10, cy + 10, 44, 30, 15, V + "UltimateFarming/Meshes/SM_Wheat_E")


def sec_hof():
    f = "Ash/Orte/Hof"
    cx, cy = -400, 107
    place(f + "/Gebaeude", "Hof_Bauernhaus", MH + "SM_MH_02_Viking_House_01", cx + 42, cy + 10, yaw=95)
    place(f + "/Gebaeude", "Hof_Heuschober", BF + "Extensions/HayShed/S_HayShed", cx + 36, cy - 14, yaw=20)
    for i in range(5):
        place(f + "/Heu", f"Hof_Heuballen_{i + 1}", V + "Windmills/Meshes/SM_HayBale01", cx + 30 + rnd.uniform(-5, 5), cy - 22 + rnd.uniform(-5, 5), yaw=rnd.uniform(0, 360))
    place(f + "/Gebaeude", "Hof_Karren", BP + "Cart/S_Cart", cx + 30, cy + 2, yaw=60)
    field(f, "FeldSued_Kartoffel", cx - 8, cy - 5, 40, 32, -10, V + "UltimateFarming/Meshes/SM_Potato_C")
    field(f, "FeldSued_Kohl", cx - 8, cy + 34, 30, 22, -10, V + "UltimateFarming/Meshes/SM_Cabbage_C")


def sec_siedlung():
    f = "Ash/Orte/Siedlung"
    cx, cy = 36, -614
    for i, (path, r, a) in enumerate(((BF + "Houses/VillageHouse_01_Destroyed/S_VillageHouse_01_Destroyed", 14, 10),
                                      (BF + "Houses/VillageHouse_02_Destroyed/S_VillageHouse_02_Destroyed", 16, 130),
                                      (BF + "Houses/VillageHouse_03_Destroyed/S_VillageHouse_03_Destroyed", 15, 250),
                                      (BF + "Houses/Houses_Ruined_01/S_Houses_Ruined_01", 30, 70))):
        x, y = ring(cx, cy, r, a)
        place(f + "/Haeuser", f"Siedlung_Haus_{i + 1}", path, x, y, yaw=face(x, y, cx, cy) + 90, sink=0.3)
    for i in range(4):
        x, y = ring(cx, cy, rnd.uniform(4, 24), rnd.uniform(0, 360))
        place(f + "/Schutt", f"Siedlung_Holzschutt_{i + 1}", BF + f"Houses/Rubble/S_VillageWoodRubble_0{i + 1}", x, y, yaw=rnd.uniform(0, 360))
    for i, a in enumerate((190, 215, 320)):
        x, y = ring(cx, cy, 34, a)
        place(f + "/Mauern", f"Siedlung_Mauer_{i + 1}", BF + "Fort/Walls/Wall_02_Destroyed/S_Wall_02_Destroyed", x, y, yaw=a, sink=0.4)
    marker(f, "Siedlung_Fundort", cx, cy)


def sec_kreaturen():
    f = "Ash/Orte/Kreaturenlager"
    cx, cy = 357, -757
    for i, (a, r) in enumerate(((0, 10), (100, 12), (210, 9), (300, 13))):
        x, y = ring(cx, cy, r, a)
        place(f + "/Felsen", f"Kreatur_Fels_{i + 1}", V + "Brushify/Meshes/Ground/Fantasy/Rocks/FantasyRock_01/S_FantasyRock_01" + ("" if i % 2 else "_Var02"), x, y, yaw=rnd.uniform(0, 360), sink=0.8)
    for i, a in enumerate((40, 160, 280)):
        marker(f + "/Spawn", f"Kreatur_Spawn_{i + 1}", *ring(cx, cy, 5, a))


def sec_woelfe():
    f = "Ash/Orte/Woelfe_Suedost"
    for i, (x, y) in enumerate(((-650, 643), (-610, 690), (-700, 600))):
        marker(f, f"Wolf_Rudel_Spawn_{i + 1}", x, y)
    marker(f, "Wolf_Ziel_Hof", -400 + 42, 107 + 10)


def sec_ruine():
    f = "Ash/Orte/Ruine"
    cx, cy = 707, -607
    place(f + "/Bau", "Ruine_Siegelplatz", RK + "Structure/SM_Symbolic_Structure_4X4", cx, cy, sink=0.3)
    for i, (path, r, a) in enumerate(((RK + "Structure/Compositions/SM_Composition_4X5", 16, 20), (RK + "Structure/Compositions/SM_Composition_3X5", 15, 140),
                                      (RK + "Structure/SM_Broken_Wall_6X6_C", 18, 250), (RK + "Structure/WFoliage/SM_Rock_Arc_1X6_Fol", 12, 320),
                                      (RK + "Structure/WFoliage/SM_Rock_Wall_4X4_Cyl_Fol", 20, 90))):
        x, y = ring(cx, cy, r, a)
        place(f + "/Bau", f"Ruine_Teil_{i + 1}", path, x, y, yaw=face(x, y, cx, cy) + 90, sink=0.4)
    marker(f + "/Marker", "Ruine_Siegel", cx, cy, dz=1.5)
    for i, a in enumerate((60, 180, 300)):
        marker(f + "/Marker", f"Ruine_Wache_Spawn_{i + 1}", *ring(cx, cy, 9, a))


def sec_wegweiser():
    """Wegweiser an den Abzweigen der Wege (Tools/place_valley_roads.py), 4 m neben dem Weg, Schild zum Weg gedreht."""
    f = "Ash/Orte/Wegweiser"
    for label, (x, y), (tx, ty) in (("Wegweiser_Abzweig_Hof", (-150, 760), (-280, 520)), ("Wegweiser_Start", (186, 612), (330, 520)),
                                    ("Wegweiser_Abzweig_Muehle", (450, 420), (380, 432)), ("Wegweiser_Bruecke_West", (540, 140), (480, 40)),
                                    ("Wegweiser_Hof_Steg", (-400, 100), (-470, -60)), ("Wegweiser_Steg_West", (-610, -395), (-578, -470))):
        yaw = face(x, y, tx, ty)
        sx, sy = x + 4 * math.cos(math.radians(yaw + 90)), y + 4 * math.sin(math.radians(yaw + 90))
        place(f, label, BP + "SignPost/S_SignPost_01", sx, sy, yaw=yaw)


SECTIONS = {"start": sec_start, "system": sec_system, "banditenlager": sec_banditenlager, "dorf": sec_dorf, "bruecke": sec_bruecke,
            "steg": sec_steg, "wassermuehle": sec_wassermuehle, "windmuehle": sec_windmuehle, "hof": sec_hof, "siedlung": sec_siedlung,
            "kreaturen": sec_kreaturen, "woelfe": sec_woelfe, "ruine": sec_ruine, "wegweiser": sec_wegweiser}
FOLDERS = {"start": "Ash/Start", "system": None, "banditenlager": "Ash/Banditenlager", "dorf": "Ash/Orte/Dorf", "bruecke": "Ash/Orte/Bruecke",
           "steg": "Ash/Orte/Steg", "wassermuehle": "Ash/Orte/Wassermuehle", "windmuehle": "Ash/Orte/Windmuehle_FelderWest", "hof": "Ash/Orte/Hof",
           "siedlung": "Ash/Orte/Siedlung", "kreaturen": "Ash/Orte/Kreaturenlager", "woelfe": "Ash/Orte/Woelfe_Suedost", "ruine": "Ash/Orte/Ruine", "wegweiser": "Ash/Orte/Wegweiser"}

for name in sys.argv[1].split(","):
    if name == "system":
        for a in eas.get_all_level_actors():
            if a.get_actor_label() in ("Ash_Karte_Tal", "Ash_LevelUpdater", "Ash_Bausperre_Dorf"):
                eas.destroy_actor(a)
        _landscape = None
    else:
        removed = clear(FOLDERS[name])
    before = len(eas.get_all_level_actors())
    SECTIONS[name]()
    print(f"{TAG} {name}: {len(eas.get_all_level_actors()) - before} Actors gesetzt")
print(f"{TAG} gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
