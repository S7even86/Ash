"""Gewässer im Brushify-Tal komplett aufbauen (05.10., S7evens Markierungen POI_See1, POI_See2, POI_Fluss_Ende + von Hand gegrabene
Schlucht; Quelle bleibt am Nordrand). Ersetzt den Ablauf finish_valley_river.py + build_valley_lake.py.
Ablauf im Editor (Tick-Schritte, Ergebnis im Editor-Log "ASH-WASSER"):
  1. Wasser vorübergehend aus der Landschaft nehmen (affects_landscape aus, Landschaft neu rechnen) -> das Gelände ist dann
     Original + S7evens Formungen, ohne unser altes Flussbett (sonst würde jedes neue Gefälle am alten Bett weiter absinken).
  2. Weg: Oberlauf wie gezogen, Bogen durch See 1, durch See 2, durch Ash_See, dann günstigster Weg durch die Schlucht bis
     über den Westrand (kostet nach Geländehöhe, die gegrabene Schlucht ist der tiefe Weg).
  3. Gefälle: Wasser 0,8 m unter der Talsohle, stetig fallend (mind. 0,25 m je 100 m), in Seen flach = Seespiegel.
  4. Seen 1/2: Uferlinie aus der Mulde im Gelände (bis 3 m über dem Spiegel, max. Radius), sonst Kreis; Ash_See behält seine
     Uferlinie, bekommt den neuen Spiegel. Alle Seen graben ihr Bett (3–4 m tief).
  5. Wasser wieder in die Landschaft, alles neu rechnen; danach Klippen im Bett löschen, schwebende Meshes senken, speichern.
Aufruf: ue_remote.py "G:/Game/Tools/build_valley_water.py" --project Ash   (danach check_valley_river.py)"""
import math
import unreal

TAG = "ASH-WASSER"
M = 100.0
W0, W1, D0, D1 = 12.0, 20.0, 1.4, 2.4      # Breite/Tiefe Quelle -> Ash_See; Abfluss bleibt bei W1/D1
BELOW, MIN_DROP = 0.8, 0.0025
# Oberlauf bis vor See 1 und Mittellauf (wie von S7even gezogen, Punkte aus dem Fluss vom 05.10. mittags)
UPPER = [(2041.47, 1269.93), (1983.48, 1269.93), (1933.48, 1281.45), (1882.46, 1281.45), (1793.44, 1284.82)]
MIDDLE = [(1590.3, 1228.28), (1556.24, 1217.67), (1514.82, 1206.4), (1452.1, 1091.79), (1385.29, 1075.4), (1327.51, 1050.99),
          (1281.66, 1050.99), (1241.12, 972.74), (1215.17, 924.17)]
LOWER = [(1008.0, 748.0), (984.0, 712.0)]
LAKES = {"Ash_See1": {"center": (1690.0, 1372.0), "rmax": 60.0, "rmin": 30.0, "depth": 3.0},
         "Ash_See2": {"center": (1046.0, 875.0), "rmax": 50.0, "rmin": 25.0, "depth": 3.0},
         "Ash_See": {"center": None, "depth": 4.0}}      # Uferlinie bleibt (build_valley_lake.py)
CANYON_BOX = (560.0, 980.0, 0.0, 700.0)                 # X von/bis, Y von/bis (m), Suchgebiet für den Abfluss

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshValley."):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
river, main_lake = acts.get("Ash_Fluss"), acts.get("Ash_See")
if river is None or main_lake is None:
    raise RuntimeError(f"{TAG}: Ash_Fluss oder Ash_See fehlt")
IGNORE = [a for a in eas.get_all_level_actors() if not isinstance(a, unreal.LandscapeProxy)]


# Nur speichern, was dieser Lauf geändert hat (auch gelöschte Actors): Pakete, die schon vorher ungespeichert waren (S7evens
# offene Änderungen), bleiben offen (Review 05.10.)
DIRTY_BEFORE = set(p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())


def save_if_clean():
    mine = [p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if p.get_name() not in DIRTY_BEFORE]
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(mine, True) if mine else True
    return f"gespeichert {ok}: {len(mine)} eigene Pakete, offen gelassen {len(DIRTY_BEFORE)}"

def log(msg):
    unreal.log_warning(f"{TAG} {msg}")


def landscapes_update():
    for ls in eas.get_all_level_actors():
        if type(ls) is unreal.Landscape:
            ls.force_layers_full_update()


def ground(x, y):
    """Landschaftshöhe in m an x/y (m)."""
    h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x * M, y * M, 60000), unreal.Vector(x * M, y * M, -60000),
                                               unreal.TraceTypeQuery.ECC_VISIBILITY, True, IGNORE, unreal.DrawDebugTrace.NONE, True)
    return h.to_tuple()[4].z / M if h else None


def water_bodies():
    return [a for a in eas.get_all_level_actors() if isinstance(a, unreal.WaterBody)]


def lake_poly_existing(lake):
    sp = lake.get_water_spline()
    return [(p.x / M, p.y / M) for p in (sp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD)
                                         for i in range(sp.get_number_of_spline_points()))]


def inside(poly, x, y):
    c = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
    return c


def edge_point(poly, cx, cy, tx, ty, margin=0.0):
    """Punkt auf der Uferlinie in Richtung (tx, ty), margin m nach innen."""
    ang = math.atan2(ty - cy, tx - cx)
    r = 1.0
    while r < 400 and inside(poly, cx + r * math.cos(ang), cy + r * math.sin(ang)):
        r += 1.0
    r = max(5.0, r - margin)
    return (cx + r * math.cos(ang), cy + r * math.sin(ang))


def basin_poly(cx, cy, top, rmin, rmax):
    """Uferlinie aus der Mulde: je 16 Richtungen bis zum ersten Punkt über 'top' (m), begrenzt auf rmin..rmax, geglättet."""
    rad = []
    for k in range(16):
        ang = -math.pi + (k + .5) * 2 * math.pi / 16
        r = 4.0
        while r < rmax:
            g = ground(cx + r * math.cos(ang), cy + r * math.sin(ang))
            if g is not None and g > top:
                break
            r += 4.0
        rad.append(min(rmax, max(rmin, r)))
    rad = [(rad[k - 1] + 2 * rad[k] + rad[(k + 1) % 16]) / 4 for k in range(16)]
    return [(cx + r * math.cos(-math.pi + (k + .5) * 2 * math.pi / 16), cy + r * math.sin(-math.pi + (k + .5) * 2 * math.pi / 16))
            for k, r in enumerate(rad)]


def canyon_path(sx, sy):
    """Günstigster Weg von (sx, sy) bis über den Westrand (Y < 8 m) im Suchgebiet, Kosten nach Geländehöhe."""
    import heapq
    x0, x1, y0, y1 = CANYON_BOX
    st = 8.0
    ni, nj = int((x1 - x0) / st), int((y1 - y0) / st)
    hgt = [[ground(x0 + (i + .5) * st, y0 + (j + .5) * st) or 999.0 for j in range(nj)] for i in range(ni)]
    s = (int((sx - x0) / st), int((sy - y0) / st))
    dist, prev, pq, end = {s: 0.0}, {}, [(0.0, s)], None
    while pq:
        c, (i, j) = heapq.heappop(pq)
        if c > dist.get((i, j), 1e18):
            continue
        if j == 0:
            end = (i, j)
            break
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                a, b = i + di, j + dj
                if (di or dj) and 0 <= a < ni and 0 <= b < nj:
                    nc = c + st * math.hypot(di, dj) * (1 + hgt[a][b] / 5) + 30 * max(0.0, hgt[a][b] - hgt[i][j])
                    if nc < dist.get((a, b), 1e18):
                        dist[(a, b)], prev[(a, b)] = nc, (i, j)
                        heapq.heappush(pq, (nc, (a, b)))
    if end is None:
        raise RuntimeError(f"{TAG}: kein Weg durch die Schlucht zum Westrand")
    cells = [end]
    while cells[-1] != s:
        cells.append(prev[cells[-1]])
    line = [(x0 + (i + .5) * st, y0 + (j + .5) * st) for i, j in reversed(cells)]
    line[0] = (sx, sy)
    line.append((line[-1][0], -2.0))                      # über die Kartenkante hinaus
    for _ in range(3):                                     # Chaikin-Glättung
        nl = [line[0]]
        for a, b in zip(line, line[1:]):
            nl += [(.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]), (.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1])]
        nl.append(line[-1])
        line = nl
    out, acc = [], 0.0
    for a, b in zip(line, line[1:]):
        acc += math.hypot(b[0] - a[0], b[1] - a[1])
        if acc >= 40:
            out.append(b)
            acc = 0.0
    if out and math.hypot(out[-1][0] - line[-1][0], out[-1][1] - line[-1][1]) < 20:
        out.pop()
    out.append(line[-1])
    return out, max(hgt[i][j] for i, j in cells)


state = {"t": 0.0, "step": 0, "h": None}
saved_affects = {}


def step1():
    for wb in water_bodies():
        c = wb.get_water_body_component()
        saved_affects[wb.get_actor_label()] = c.get_editor_property("affects_landscape")
        c.set_editor_property("affects_landscape", False)
    landscapes_update()
    log("Schritt 1: Wasser aus der Landschaft genommen, Landschaft wird neu gerechnet")


GRID = None


def landscape_clean():
    """True, wenn das alte Flussbett aus der Landschaft raus ist und die Kollision steht: Oberlauf-Punkte liegen im Bereich
    der umliegenden Original-Rasterwerte (8-m-Raster, am Hang bis mehrere Meter Unterschied je Zelle)."""
    import json
    global GRID
    if GRID is None:
        GRID = json.load(open("G:/Game/Ash/Saved/Valley/heightgrid.json"))
    g, n, st = GRID["h"], GRID["n"], GRID["step"]
    bad = []
    for x, y in UPPER[1:]:
        z = ground(x, y)
        i, j = int(x / st), int(y / st)
        near = [g[a][b] for a in range(i - 1, i + 2) for b in range(j - 1, j + 2) if 0 <= a < n and 0 <= b < n and g[a][b] is not None]
        if z is None or not (min(near) - 0.5 <= z <= max(near) + 0.5):
            bad.append((x, y, z, min(near), max(near)))
    return not bad, bad


def build_route():
    main_poly = lake_poly_existing(main_lake)
    mcx = sum(p[0] for p in main_poly) / len(main_poly)
    mcy = sum(p[1] for p in main_poly) / len(main_poly)
    lakes = {}
    # See 1 / See 2: Mulde im Gelände (Spiegel noch unbekannt -> Ufer bis 3 m über dem tiefsten Punkt der Mitte, mind. Kreis)
    for name in ("Ash_See1", "Ash_See2"):
        cx, cy = LAKES[name]["center"]
        g0 = min(v for v in (ground(cx + dx, cy + dy) for dx in (-8, 0, 8) for dy in (-8, 0, 8)) if v is not None)
        lakes[name] = {"poly": basin_poly(cx, cy, g0 + 3.0, LAKES[name]["rmin"], LAKES[name]["rmax"]), "c": (cx, cy)}
    lakes["Ash_See"] = {"poly": main_poly, "c": (mcx, mcy)}
    route = [(x, y, None) for x, y in UPPER]

    def through(name, came_from, going_to):
        cx, cy = lakes[name]["c"]
        poly = lakes[name]["poly"]
        a = edge_point(poly, cx, cy, *came_from, margin=2.0)
        b = edge_point(poly, cx, cy, *going_to, margin=2.0)
        route.append((a[0], a[1], name + ":ein"))
        route.append((b[0], b[1], name + ":aus"))

    through("Ash_See1", UPPER[-1], MIDDLE[0])
    route += [(x, y, None) for x, y in MIDDLE]
    through("Ash_See2", MIDDLE[-1], LOWER[0])
    route += [(x, y, None) for x, y in LOWER]
    canyon_start = (896.0, 544.0)
    through("Ash_See", LOWER[-1], canyon_start)
    ex, ey = route[-1][0], route[-1][1]
    canyon, top = canyon_path(ex, ey)
    route += [(x, y, None) for x, y in canyon[1:]]
    log(f"Weg: {len(route)} Punkte, Schlucht {len(canyon) - 1} Punkte bis Y {canyon[-1][1]:.0f} (höchster Boden im Weg {top:.1f} m)")
    return route, lakes


def step2():
    route, lakes = build_route()
    # Polygonzug (Punkte alle <= 50 m) statt Spline: Gefälle wird VOR jeder Änderung berechnet und geprüft
    cum = [0.0]
    for a, b in zip(route, route[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    spans = {}
    for i, (_, _, tag) in enumerate(route):
        if tag:
            name, kind = tag.split(":")
            spans.setdefault(name, [0, 0])[0 if kind == "ein" else 1] = cum[i]
    L = cum[-1]
    # 1. Talsohle je Probe (Mitte und 5 m seitlich); Quelle und Mündung liegen knapp außerhalb der Karte -> keine Treffer,
    #    fehlende Proben vom nächsten Nachbarn übernehmen (05.10.: ohne das wurde 0 m angenommen und das Gefälle sackte ab)
    ss, floors, seg = [], [], 0
    d = 0.0
    while d <= L:
        while seg < len(route) - 2 and cum[seg + 1] < d:
            seg += 1
        (ax, ay, _), (bx, by, _) = route[seg], route[seg + 1]
        f = (d - cum[seg]) / max(1e-6, cum[seg + 1] - cum[seg])
        px, py = ax + f * (bx - ax), ay + f * (by - ay)
        ln = math.hypot(bx - ax, by - ay) or 1
        nx, ny = -(by - ay) / ln, (bx - ax) / ln
        # Talsohle über 15 m zu beiden Seiten: liegt Land neben dem Fluss tiefer als sein Spiegel, zeichnet das Water-Plugin
        # eine senkrechte Wasserwand (05.10., S7even-Bild) -> Spiegel unter das tiefste Land im Umkreis
        fl = [v for v in (ground(px + nx * o, py + ny * o) for o in (-15, -10, -5, 0, 5, 10, 15)) if v is not None]
        floors.append(min(fl) if fl else None)
        ss.append(d)
        d += 4.0
    missing = sum(v is None for v in floors)
    if missing > len(floors) * 0.05:
        raise RuntimeError(f"Landschaft an {missing} von {len(floors)} Proben nicht getroffen")
    for i in range(len(floors)):
        if floors[i] is None:
            k = min((j for j in range(len(floors)) if floors[j] is not None), key=lambda j: abs(j - i))
            floors[i] = floors[k]
    # 2. Wasserspiegel: 0,8 m unter der Sohle, stetig fallend, in Seen flach
    zs, prev, levels = [], None, {}
    for i, d in enumerate(ss):
        target = floors[i] - BELOW
        if prev is not None:
            target = min(target, prev - MIN_DROP * (d - ss[i - 1]))
        lake = next((k for k, (a, b) in spans.items() if a <= d <= b), None)
        if lake:
            levels.setdefault(lake, target)
            target = levels[lake]
        zs.append(target)
        prev = target
    if zs[0] < 40 or zs[-1] < -15 or any(k not in levels for k in lakes):
        raise RuntimeError(f"Gefälle unplausibel: Quelle {zs[0]:.1f} m, Ende {zs[-1]:.1f} m, Seen {levels}")

    def at(s_):
        for i in range(1, len(ss)):
            if s_ <= ss[i]:
                f = (s_ - ss[i - 1]) / (ss[i] - ss[i - 1])
                return zs[i - 1] + f * (zs[i] - zs[i - 1])
        return zs[-1]

    sp = river.get_water_spline()
    comp = river.get_water_body_component()
    river.modify()
    sp.clear_spline_points(False)
    for i, (x, y, tag) in enumerate(route):
        z = levels[tag.split(":")[0]] if tag else at(cum[i])
        sp.add_spline_point(unreal.Vector(x * M, y * M, z * M), unreal.SplineCoordinateSpace.WORLD, False)
    sp.update_spline()
    n = sp.get_number_of_spline_points()
    pz = [sp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD) for i in range(n)]
    for i in range(n):
        t = sp.get_tangent_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD)
        txy = math.hypot(t.x, t.y)
        sl = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if 0 <= a and b < n:
                sl.append((pz[b].z - pz[a].z) / max(1.0, math.hypot(pz[b].x - pz[a].x, pz[b].y - pz[a].y)))
        # beide Nachbar-Steigungen <= 0: harmonisches Mittel (0, wenn eine flach ist, z. B. Seeufer)
        if len(sl) == 2:
            slope = 0.0 if sl[0] >= 0 or sl[1] >= 0 else 2 * sl[0] * sl[1] / (sl[0] + sl[1])
        else:
            slope = min(0.0, sl[0]) if sl else 0.0
        tt = unreal.Vector(t.x, t.y, slope * txy)
        sp.set_tangents_at_spline_point(i, tt, tt, unreal.SplineCoordinateSpace.WORLD, False)
    sp.update_spline()
    dpt = [sp.get_distance_along_spline_at_spline_point(i) / M for i in range(n)]
    spans = {k: [v[0] * dpt[-1] / L, v[1] * dpt[-1] / L] for k, v in spans.items()}
    # Breite/Tiefe: bis Ash_See von W0/D0 auf W1/D1, danach W1/D1
    meta = unreal.find_object(None, river.get_path_name() + ".WaterSplineMetadata")
    lmain = spans["Ash_See"][0]

    def curve(a, b):
        c = unreal.InterpCurveFloat()
        c.import_text("(Points=(" + ",".join(f"(InVal={i}.000000,OutVal={(a + (b - a) * min(1.0, dpt[i] / lmain)) * M:.6f},"
                                             f"InterpMode=CIM_CurveAuto)" for i in range(n)) + "))")
        return c

    meta.modify()
    meta.set_editor_property("RiverWidth", curve(W0, W1))     # Python-Name ohne Unterstrich (05.10. gemessen)
    meta.set_editor_property("depth", curve(D0, D1))
    hs = comp.get_editor_property("water_heightmap_settings")
    # Uferkamm 6 m breit auf Wasserhöhe (05.10.: mit 2,56 m lag Land an Stromschnellen bis 1 m unter dem Spiegel -> Wasserwand)
    hs.import_text("(BlendMode=AlphaBlend,FalloffSettings=(FalloffMode=Width,FalloffAngle=45.000000,FalloffWidth=2000.000000,"
                   "EdgeOffset=600.000000,ZOffset=16.000000),Effects=(Blurring=(bBlurShape=True,Radius=2)))")
    comp.modify()
    comp.set_editor_property("water_heightmap_settings", hs)
    cs = comp.get_editor_property("curve_settings")
    cs.import_text(f"(bUseCurveChannel=True,ElevationCurveAsset=\"/Script/Engine.CurveFloat'/Water/Curves/FloatCurve.FloatCurve'\","
                   f"ChannelEdgeOffset=0.000000,ChannelDepth={D1 * M:.6f},CurveRampWidth=512.000000)")
    comp.set_editor_property("curve_settings", cs)
    sp.k2_synchronize_and_broadcast_data_change()
    # Seen anlegen/aktualisieren
    for name, lk in lakes.items():
        lvl = levels[name] * M
        lake = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == name), None)
        if lake is None:
            lake = eas.spawn_actor_from_class(unreal.WaterBodyLake, unreal.Vector(lk["c"][0] * M, lk["c"][1] * M, lvl))
            lake.set_actor_label(name)
            lake.set_folder_path("Ash/Wasser")
        lake.modify()
        # Seespiegel = Höhe des Actors (Spline-Punkte eines Sees folgen ihr; 05.10.: nur Punkte setzen ließ den alten Spiegel)
        lake.set_actor_location(unreal.Vector(lk["c"][0] * M, lk["c"][1] * M, lvl), False, False)
        lsp = lake.get_water_spline()
        lsp.clear_spline_points(False)
        for x, y in lk["poly"]:
            lsp.add_spline_point(unreal.Vector(x * M, y * M, lvl), unreal.SplineCoordinateSpace.WORLD, False)
        lsp.set_closed_loop(True, False)
        lsp.update_spline()
        lc = lake.get_water_body_component()
        lc.set_editor_property("water_heightmap_settings", hs)
        rmin = min(math.hypot(x - lk["c"][0], y - lk["c"][1]) for x, y in lk["poly"])
        lcs = lc.get_editor_property("curve_settings")
        lcs.import_text(f"(bUseCurveChannel=True,ElevationCurveAsset=\"/Script/Engine.CurveFloat'/Water/Curves/FloatCurve.FloatCurve'\","
                        f"ChannelEdgeOffset=0.000000,ChannelDepth={LAKES[name]['depth'] * M:.6f},CurveRampWidth={rmin * 0.6 * M:.6f})")
        lc.set_editor_property("curve_settings", lcs)
        lk["level"] = levels[name]
        lk["actor"] = lake
        lsp.k2_synchronize_and_broadcast_data_change()
    state["lakes"] = lakes
    state["samples"] = [(sp.get_location_at_distance_along_spline(s_ * M, unreal.SplineCoordinateSpace.WORLD), s_)
                        for s_ in range(0, int(dpt[-1]) + 1, 4)]
    state["L"], state["lmain"] = dpt[-1], lmain
    for wb in water_bodies():
        wb.get_water_body_component().set_editor_property("affects_landscape", True)
    landscapes_update()
    log(f"Schritt 2: Fluss {dpt[-1]:.0f} m, Quelle {zs[0]:.1f} m, Ende {zs[-1]:.1f} m; Seen " +
        ", ".join(f"{k} Spiegel {v['level']:.1f} m" for k, v in lakes.items()))


def step3():
    # Fluss-Netz und Seen einmal neu aufbauen (neues Wasser bleibt sonst unsichtbar), Landschaft erneut komplett rechnen
    for wb in water_bodies():
        sp = wb.get_water_spline()
        n = sp.get_number_of_spline_points()
        for i in range(n):
            sp.set_location_at_spline_point(i, sp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD),
                                            unreal.SplineCoordinateSpace.WORLD, i == n - 1)
        sp.k2_synchronize_and_broadcast_data_change()
    landscapes_update()


def step4():
    samples, lakes, L, lmain = state["samples"], state["lakes"], state["L"], state["lmain"]
    deleted, lowered, skipped = [], [], []
    for a in list(eas.get_all_level_actors()):
        if not isinstance(a, unreal.StaticMeshActor) or not a.static_mesh_component.static_mesh:
            continue
        if not a.get_actor_label().startswith("S_Fantasy"):      # S7evens eigene Objekte nie anfassen
            continue
        l = a.get_actor_location()
        x, y = l.x / M, l.y / M
        in_lake = any(inside(lk["poly"], x, y) for lk in lakes.values())
        near_lake = any(math.hypot(x - lk["c"][0], y - lk["c"][1]) < 120 for lk in lakes.values())
        d, ds = min((math.hypot(l.x - p.x, l.y - p.y) / M, s) for p, s in samples)
        if d > 35 and not near_lake:
            continue
        half = (W0 + (W1 - W0) * min(1.0, ds / lmain)) / 2
        if "Cliff" in a.static_mesh_component.static_mesh.get_name() and (d < half + 3 or in_lake):
            deleted.append(a.get_actor_label())
            eas.destroy_actor(a)
            continue
        g = ground(x, y)
        c, e = a.get_actor_bounds(False)
        bottom = (c.z - e.z) / M
        if g is not None and bottom - g > 10:
            skipped.append(f"{a.get_actor_label()}({bottom - g:.1f} m)")
        elif g is not None and bottom > g + 0.3:
            a.modify()
            a.set_actor_location(unreal.Vector(l.x, l.y, l.z - (bottom - g + 0.3) * M), False, False)
            lowered.append(f"{a.get_actor_label()}({bottom - g:.1f} m)")
    log(f"Klippen im Bett gelöscht {len(deleted)}: {deleted}")
    log(f"schwebende Meshes gesenkt {len(lowered)}: {lowered}")
    log(f"mehr als 10 m über dem Boden, nicht angefasst {len(skipped)}: {skipped}")
    # Landschafts-Teile ausdrücklich als geändert markieren: neu gerechnete Höhen aus dem Wasser-Layer werden sonst nicht immer
    # mitgespeichert (05.10.: Editor zeigte das neue Bett, das Spiel noch das alte -> Wasserwand an der Mündung)
    for lp in eas.get_all_level_actors():
        if isinstance(lp, unreal.LandscapeProxy):
            lp.modify()
    log(f"{save_if_clean()} FERTIG")


def tick(dt):
    state["t"] += dt
    try:
        if state["step"] == 0 and state["t"] > 0.5:
            step1()
            state["step"], state["t"] = 1, 0.0
        elif state["step"] == 1 and state["t"] > 4 and state["t"] - state.get("last", 0) > 2:
            state["last"] = state["t"]
            ok, bad = landscape_clean()
            if ok:
                step2()
                state["step"], state["t"] = 2, 0.0
            elif state["t"] > 60:
                raise RuntimeError(f"Landschaft nach 60 s nicht ohne altes Flussbett: {bad[:3]}")
        elif state["step"] == 2 and state["t"] > 3:
            step3()
            state["step"], state["t"] = 3, 0.0
        elif state["step"] == 3 and state["t"] > 8:
            unreal.unregister_slate_post_tick_callback(state["h"])
            step4()
    except Exception as ex:
        unreal.unregister_slate_post_tick_callback(state["h"])
        for wb in water_bodies():   # nie ohne Wasser in der Landschaft stehen lassen
            wb.get_water_body_component().set_editor_property("affects_landscape", saved_affects.get(wb.get_actor_label(), True))
        landscapes_update()
        log(f"FEHLER {ex!r} (nichts gespeichert, Wasser wieder in der Landschaft)")
        raise


state["h"] = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet, Ergebnis im Editor-Log (~20 s)")
