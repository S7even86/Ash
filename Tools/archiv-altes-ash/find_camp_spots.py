"""Sucht in der geladenen Karte Plätze für ein Lager (nur lesend, ändert und speichert nichts).
Aufruf: ue_remote.py "find_camp_spots.py [min_m] [max_m] [radius_m]" --project Ash   (Standard 200 400 20)
Kriterien: Abstand zum Dorf (Mittel der PlayerStarts), mind. 100 m vom Kartenrand, flach (Höhenunterschied im Radius),
frei (keine Bäume/Objekte im Radius), Waldrand (Bäume im Ring 25–60 m, gezählt über Instanced-Mesh-Instanzen, weil
die Bäume keine Kollision haben), vom Dorf aus durch Gelände verdeckt (Höhenprofil entlang der Sichtlinie).
Ausgabe: Zeilen ASH-SPOTS ..."""
import math
import sys
import unreal

TAG = "ASH-SPOTS"
min_d = float(sys.argv[1]) * 100 if len(sys.argv) > 1 else 20000.0
max_d = float(sys.argv[2]) * 100 if len(sys.argv) > 2 else 40000.0
radius = float(sys.argv[3]) * 100 if len(sys.argv) > 3 else 2000.0
STEP = 1000.0  # 10-m-Raster
EDGE = 10000.0  # 100 m Abstand zum Kartenrand
TREE_WORDS = ("tree", "spruce", "fir", "oak", "pine", "beech", "birch", "fichte")

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    print(f"{TAG} FAILED PIE läuft")
    raise RuntimeError("PIE")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print(f"{TAG} Karte {world.get_name()}")

starts = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
lands = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.LandscapeProxy)
if not lands:
    print(f"{TAG} FAILED keine Landschaft geladen")
    raise RuntimeError("keine Landschaft")
lo = [1e12, 1e12, 1e12]
hi = [-1e12, -1e12, -1e12]
for l in lands:
    o, e = l.get_actor_bounds(False)
    for i, (oc, ec) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
        lo[i] = min(lo[i], oc - ec)
        hi[i] = max(hi[i], oc + ec)
if starts:
    vx = sum(s.get_actor_location().x for s in starts) / len(starts)
    vy = sum(s.get_actor_location().y for s in starts) / len(starts)
    vz = sum(s.get_actor_location().z for s in starts) / len(starts)
    print(f"{TAG} Dorf (Mittel aus {len(starts)} PlayerStarts) = ({vx/100:.0f}, {vy/100:.0f}) m")
else:
    vx, vy, vz = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2
    print(f"{TAG} keine PlayerStarts geladen – nehme Kartenmitte als Dorf")
print(f"{TAG} Landschaft {len(lands)} Teile, x {lo[0]/100:.0f}..{hi[0]/100:.0f} m, y {lo[1]/100:.0f}..{hi[1]/100:.0f} m")

trees = []
for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
    for comp in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        sm = comp.get_editor_property("static_mesh")
        if sm is None or not any(w in sm.get_name().lower() for w in TREE_WORDS):
            continue
        for k in range(comp.get_instance_count()):
            tr = comp.get_instance_transform(k, True)
            trees.append((tr.translation.x, tr.translation.y))
print(f"{TAG} Bäume (Instanzen) {len(trees)}")
tree_cells = {}
for (tx, ty) in trees:
    key = (int((tx - lo[0]) // STEP), int((ty - lo[1]) // STEP))
    tree_cells[key] = tree_cells.get(key, 0) + 1

z_top, z_bot = hi[2] + 10000.0, lo[2] - 10000.0
nx = int((hi[0] - lo[0]) // STEP) + 1
ny = int((hi[1] - lo[1]) // STEP) + 1
grid = {}  # (i, j) -> (z, is_landscape, normal_z, hit_name)
for i in range(nx):
    for j in range(ny):
        x, y = lo[0] + i * STEP, lo[1] + j * STEP
        hit = unreal.SystemLibrary.line_trace_single(
            world, unreal.Vector(x, y, z_top), unreal.Vector(x, y, z_bot),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        if hit is None:
            continue
        t = hit.to_tuple()
        if not t[0]:
            continue
        loc, normal = t[4], t[7]
        actor = next((v for v in t if isinstance(v, unreal.Actor)), None)
        cname = actor.get_class().get_name() if actor else ""
        grid[(i, j)] = (loc.z, "Landscape" in cname, normal.z, cname)
print(f"{TAG} Raster {nx}x{ny}, Treffer {len(grid)}")

r_cells = int(radius // STEP)
ring_in, ring_out = int(2500 // STEP), int(6000 // STEP)
cands = []
for i in range(0, nx, 2):
    for j in range(0, ny, 2):
        c = grid.get((i, j))
        if not c or not c[1]:
            continue
        x, y = lo[0] + i * STEP, lo[1] + j * STEP
        d = math.hypot(x - vx, y - vy)
        if not (min_d <= d <= max_d):
            continue
        if x < lo[0] + EDGE or x > hi[0] - EDGE or y < lo[1] + EDGE or y > hi[1] - EDGE:
            continue
        zs, inner_block, ring_hits, ring_n, water = [], 0, 0, 0, False
        for di in range(-ring_out, ring_out + 1):
            for dj in range(-ring_out, ring_out + 1):
                r = math.hypot(di, dj)
                g = grid.get((i + di, j + dj))
                if g is None:
                    continue
                if "Water" in g[3] and r <= r_cells:
                    water = True
                tc = tree_cells.get((i + di, j + dj), 0)
                if r <= r_cells:
                    if g[1]:
                        zs.append(g[0])
                    else:
                        inner_block += 1
                    inner_block += tc
                elif ring_in <= r <= ring_out:
                    ring_n += 1
                    ring_hits += 1 if (tc or not g[1]) else 0
        if water or len(zs) < 5:
            continue
        flat = (max(zs) - min(zs)) / 100.0
        inner_free = 1.0 - inner_block / max(1, inner_block + len(zs))
        cover = ring_hits / max(1, ring_n)
        score = -flat * 2.0 + inner_free * 4.0 + cover * 3.0
        cands.append((score, x, y, c[0], d, flat, inner_free, cover))

cands.sort(reverse=True)
picked = []
for cand in cands:
    if all(math.hypot(cand[1] - p[1], cand[2] - p[2]) > 15000 for p in picked):  # mind. 150 m auseinander
        picked.append(cand)
    if len(picked) == 6:
        break
for n, (score, x, y, z, d, flat, free, cover) in enumerate(picked, 1):
    hidden = False
    steps = int(d // STEP)
    for k in range(1, steps):
        f = k / steps
        px, py = vx + (x - vx) * f, vy + (y - vy) * f
        g = grid.get((int(round((px - lo[0]) / STEP)), int(round((py - lo[1]) / STEP))))
        if g and g[1] and g[0] > (vz + 200) + ((z + 200) - (vz + 200)) * f:
            hidden = True
            break
    ang = (math.degrees(math.atan2(y - vy, x - vx)) + 360) % 360
    print(f"{TAG} PLATZ {n}: x={x/100:.0f} y={y/100:.0f} z={z/100:.0f} m | {d/100:.0f} m vom Dorf, Richtung {ang:.0f}° | "
          f"Höhenunterschied {flat:.1f} m | frei {free*100:.0f} % | Bäume ringsum {cover*100:.0f} % | "
          f"vom Dorf {'durch Gelände verdeckt' if hidden else 'Gelände verdeckt nicht'}")
print(f"{TAG} DONE {len(cands)} Kandidaten geprüft")
