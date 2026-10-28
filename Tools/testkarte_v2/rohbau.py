# Testkarte V2, Aufgabe 2: Rohbau von L_AshTests_V2 nach dem Dorf-Grundriss aus umzug.json.
# Wiese aus 40-m-Platten (Kanten stoßen, nichts überlappt), Gassen knapp darüber und je Stück 4 mm versetzt (kein Flackern),
# Häuser mit 20 cm Holz- oder Steinboden, Marktplatz aus Pflasterplatten, Arena aus Kies, Badeteich als 40 × 40 m Becken.
# Dazu blaue Schilder, Startpunkte, Prüfpunkte V2_<Raum>_P1, Navigation und der Himmel aus Kapitel 12.
# Alle Böden tragen den Tag IsLandscape (ESRPG baut nur darauf). Gibt es die Karte schon, ersetzt der Lauf nur seine eigenen
# Teile (Ordner V2/, ohne V2/Umzug und V2/Neu) und bricht ab, sobald dort fremde Teile liegen (Handarbeit von S7even).
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/rohbau.py   → Log ASH-ROHBAU
import unreal, json, math, pathlib
TAG, ZIEL = "ASH-ROHBAU", "/Game/Ash/Dev/Maps/L_AshTests_V2"
gr = json.loads((pathlib.Path("G:/Game/Tools/testkarte_v2/umzug.json")).read_text(encoding="utf-8"))
raeume, G = gr["raeume"], gr["grundriss"]
log = lambda t: unreal.log(f"{TAG} {t}")
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EIGEN = lambda a: str(a.get_folder_path()).startswith("V2/") and not str(a.get_folder_path()).startswith(("V2/Umzug", "V2/Neu"))
FREMD_OK = (unreal.WorldSettings, unreal.Brush, unreal.NavigationData, unreal.WorldDataLayers, unreal.LandscapeProxy)

def abbruch():
    if ues.get_game_world() or not ues.get_editor_world(): return "Play läuft"
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if [d for d in dirty if not d.endswith("L_AshTests_V2")]: return f"ungespeicherte Karte: {dirty}"
    if unreal.EditorAssetLibrary.does_asset_exist(ZIEL) and ues.get_editor_world().get_name() != "L_AshTests_V2":
        return "L_AshTests_V2 gibt es schon, ist aber nicht offen"

MAT = {k: unreal.load_asset(p) for k, p in {
    "wiese": "/Game/Ash/Dev/Maps/V2_Material/MI_V2_Wiese",
    "erde": "/Game/Ash/Dev/Maps/V2_Material/MI_V2_Gasse",
    "sand": "/Game/Ash/Dev/Maps/V2_Material/MI_V2_Sand",
    "fels": "/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Materials/Stone/MI_Stone_Wall_UVless",
    "holz": "/Game/Vendor/FantasyInterior01/Materials/MaterialInstances/MI_WoodenFloor_01",
    "pflaster": "/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Materials/Stone/MI_Stone_Wall_UVless",
}.items()}
# Raum → (Material, Oberkante in cm); frei_*: keine Fläche, mitte: Pflasterplatten, wasser: Becken
BODEN = {"kleidung": ("holz", 10), "waffen": ("holz", 10), "schlafen": ("holz", 10), "material": ("holz", 10),
         "herstellen": ("fels", 10), "bewegung": ("fels", 10), "kampf": ("sand", 5), "rohstoffe": ("erde", 4), "essen": ("erde", 4)}
BEI = {"Schießbahn 30 m": ("sand", 6), "Schmiede": ("fels", 12), "Angelsteg": ("holz", 40)}
WUERFEL, ZYL = unreal.load_asset("/Engine/BasicShapes/Cube"), unreal.load_asset("/Engine/BasicShapes/Cylinder")
PFLASTER = unreal.load_asset("/Game/Vendor/ModularLostRuinKit/Models/Structure/SM_Cobblestone_Floor_6X6")
NAME = {k: v.replace("frei: ", "") for k, v in raeume.items()}
zahl = 0

def platz(mesh, x, y, oben, sx, sy, sz, gier, mat, label, ordner, boden=True):
    """Würfel/Zylinder mit Oberkante bei `oben` cm; Maße in Metern."""
    global zahl
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x * 100, y * 100, oben - sz * 50), unreal.Rotator(0, 0, gier))
    c = a.static_mesh_component
    c.set_static_mesh(mesh)
    if mat: c.set_material(0, MAT[mat])
    a.set_actor_scale3d(unreal.Vector(sx, sy, sz)); a.set_actor_label(label); a.set_folder_path(ordner)
    if boden:
        a.tags = [unreal.Name("IsLandscape")]; c.set_editor_property("generate_overlap_events", True)
    zahl += 1
    return a
def form(f, oben, dicke, mat, label, ordner):
    if f["form"] == "kreis": return platz(ZYL, f["x"], f["y"], oben, 2 * f["r"], 2 * f["r"], dicke, 0, mat, label, ordner)
    if f["form"] == "poly":   # vorerst Ellipse über den Umriss, der freie Umriss kommt mit der Landschaft
        xs, ys = [p[0] for p in f["punkte"]], [p[1] for p in f["punkte"]]
        return platz(ZYL, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, oben, max(xs) - min(xs), max(ys) - min(ys), dicke, 0, mat, label, ordner)
    return platz(WUERFEL, f["x"], f["y"], oben, f["b"], f["h"], dicke, f["dreh"], mat, label, ordner)
def schild(text, x, y, ordner, z=450):
    """Ein Schild, die Schrift schaut zum Marktplatz (in der Mitte nach Süden)."""
    global zahl
    gier = math.degrees(math.atan2(-y, -x)) if math.hypot(x, y) > 1 else 90
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x * 100, y * 100, z), unreal.Rotator(0, 0, gier))
    t = a.text_render
    t.set_text(unreal.Text(text)); t.set_editor_property("world_size", 160)
    t.set_editor_property("text_render_color", unreal.Color(r=40, g=90, b=230, a=255))
    t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    a.set_actor_label(f"V2_Schild_{text}"); a.set_folder_path(ordner)
    zahl += 1
def punkt(cls, label, x, y, z, ordner):
    global zahl
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x * 100, y * 100, z), unreal.Rotator(0, 0, 0))
    a.set_actor_label(label); a.set_folder_path(ordner); zahl += 1
    return a
def ecken(f):
    if f["form"] == "kreis": return [(f["x"] + s * f["r"], f["y"] + t * f["r"]) for s in (-1, 1) for t in (-1, 1)]
    if f["form"] == "poly": return [tuple(p) for p in f["punkte"]]
    w = math.hypot(f["b"], f["h"]) / 2
    return [(f["x"] + s * w, f["y"] + t * w) for s in (-1, 1) for t in (-1, 1)]

def bauen():
    teich = G["raeume"]["wasser"]
    land = any(isinstance(a, unreal.Landscape) for a in eas.get_all_level_actors())
    alle = [p for f in list(G["raeume"].values()) + G["beiwerk"] for p in ecken(f)]
    if not land:   # ohne Landschaft: Wiese aus 40-m-Platten, genau eine Platte auf dem Teich bleibt frei (Becken)
        gx, gy = teich["x"] - 20, teich["y"] - 20
        i0, i1 = math.floor((min(p[0] for p in alle) - 20 - gx) / 40), math.ceil((max(p[0] for p in alle) + 20 - gx) / 40)
        j0, j1 = math.floor((min(p[1] for p in alle) - 20 - gy) / 40), math.ceil((max(p[1] for p in alle) + 20 - gy) / 40)
        for i in range(i0, i1):
            for j in range(j0, j1):
                if (i, j) == (0, 0): continue
                platz(WUERFEL, gx + i * 40 + 20, gy + j * 40 + 20, 0, 40, 40, 1, 0, "wiese", f"V2_Wiese_{i}_{j}", "V2/Welt/Wiese")
        # Becken: Grund 5,2 m tief, vier Wände bis zur Wiese (mit Landschaft gräbt landschaft.py eine Mulde)
        ordner = "V2/08_Wasser"
        platz(WUERFEL, teich["x"], teich["y"], -520, 40, 40, .2, 0, "fels", "V2_Teich_Grund", ordner)
        for n, (dx, dy, sx, sy) in enumerate(((-20.15, 0, .3, 40.6), (20.15, 0, .3, 40.6), (0, -20.15, 40, .3), (0, 20.15, 40, .3))):
            platz(WUERFEL, teich["x"] + dx, teich["y"] + dy, 0, sx, sy, 5.4, 0, "fels", f"V2_Teich_Wand_{n + 1}", ordner, boden=False)

    # Gassen: weiche Kurve wie auf der Seite, Stücke von höchstens 6 m, abwechselnd 4 mm höher
    stueck = 0
    for n, g in enumerate(G["gassen"] if not land else []):
        kurve = [tuple(g[0])]
        for i in range(1, len(g) - 1):
            a, b, c = kurve[-1], g[i], ((g[i][0] + g[i + 1][0]) / 2, (g[i][1] + g[i + 1][1]) / 2)
            kurve += [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * b[1] + t * t * c[1]) for t in (.25, .5, .75, 1)]
        kurve.append(tuple(g[-1]))
        fein = [kurve[0]]
        for a, b in zip(kurve, kurve[1:]):
            k = max(1, math.ceil(math.dist(a, b) / 6))
            fein += [(a[0] + (b[0] - a[0]) * s / k, a[1] + (b[1] - a[1]) * s / k) for s in range(1, k + 1)]
        for i, (a, b) in enumerate(zip(fein, fein[1:])):
            lang = math.dist(a, b)
            if lang < .3: continue
            stueck += 1
            platz(WUERFEL, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 2 + .4 * (stueck % 2), lang + .8, 6, .04,
                  math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), "erde", f"V2_Gasse_{n + 1}_{i + 1}", "V2/Gassen")

    # Marktplatz aus Pflasterplatten 6 × 6 m, nur Platten mit Mitte im Kreis
    m = G["raeume"]["mitte"]; o, e = PFLASTER.get_bounding_box().min, PFLASTER.get_bounding_box().max
    sx, sy = 600 / max(e.x - o.x, 1), 600 / max(e.y - o.y, 1)
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, y = m["x"] + i * 6, m["y"] + j * 6
            if math.hypot(i * 6, j * 6) > m["r"] - 2: continue
            a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x * 100 - (o.x + e.x) / 2 * sx, y * 100 - (o.y + e.y) / 2 * sy, 8 - e.z), unreal.Rotator(0, 0, 0))
            a.static_mesh_component.set_static_mesh(PFLASTER); a.set_actor_scale3d(unreal.Vector(sx, sy, 1))
            for k in range(a.static_mesh_component.get_num_materials()): a.static_mesh_component.set_material(k, MAT["pflaster"])
            a.set_actor_label(f"V2_Pflaster_{i + 3}_{j + 3}"); a.set_folder_path("V2/00_Mitte"); a.tags = [unreal.Name("IsLandscape")]
            global zahl; zahl += 1

    for i, (k, f) in enumerate(G["raeume"].items()):
        ordner = f"V2/{i:02d}_{NAME[k].split(',')[0].replace(' ', '_')}"
        if k in BODEN and not (land and BODEN[k][0] in ("erde", "sand")): form(f, BODEN[k][1], .2, BODEN[k][0], f"V2_{k}_Flaeche", ordner)
        schild(f"{i} {NAME[k]}", f["x"], f["y"], ordner)
        punkt(unreal.TargetPoint, f"V2_{k}_P1", f["x"], f["y"], 60, ordner)
    for f in G["beiwerk"]:
        if f["info"] in BEI and not (land and BEI[f["info"]][0] == "sand"): form(f, BEI[f["info"]][1], .2, BEI[f["info"]][0], f"V2_{f['info']}", "V2/Beiwerk")
        else: schild(f["info"], f["x"], f["y"], "V2/Beiwerk", z=300)

    for i, y in enumerate((-4, 4)):
        punkt(unreal.PlayerStart, f"V2_Start_{i + 1}", 0, y, 120, "V2/Welt")
    xs, ys = [p[0] for p in alle], [p[1] for p in alle]
    nav = punkt(unreal.NavMeshBoundsVolume, "V2_Navigation", (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 0, "V2/Welt")
    nav.set_actor_scale3d(unreal.Vector((max(xs) - min(xs) + 20) / 2, (max(ys) - min(ys) + 20) / 2, 12))
    for pfad, label in (("/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky.Ultra_Dynamic_Sky_C", "V2_Himmel_UDS"),
                        ("/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather.Ultra_Dynamic_Weather_C", "V2_Wetter_UDW"),
                        ("/Game/Ash/Systems/Weather/BP_AshSkyDriver_UDS.BP_AshSkyDriver_UDS_C", "V2_Himmel_Treiber")):
        cls = unreal.load_class(None, pfad)
        if cls: punkt(cls, label, 0, 0, 300, "V2/Himmel")
        else: log(f"Himmel-Teil fehlt: {pfad}")

grund = abbruch()
if grund: log(f"FAILED abgebrochen, nichts verändert: {grund}")
else:
    neu = not unreal.EditorAssetLibrary.does_asset_exist(ZIEL)
    if neu and not les.new_level(ZIEL, False): log("FAILED neue Karte ließ sich nicht anlegen")
    else:
        fremd = [a.get_actor_label() for a in eas.get_all_level_actors()
                 if not str(a.get_folder_path()).startswith("V2/") and not isinstance(a, FREMD_OK) and a.get_class().get_name() != "GameplayDebuggerPlayerManager"]
        if fremd: log(f"FAILED fremde Teile in der Karte, nichts ersetzt: {fremd[:12]}")
        else:
            alt = [a for a in eas.get_all_level_actors() if EIGEN(a)]
            for a in alt: eas.destroy_actor(a)
            bauen()
            ok = les.save_current_level()
            log(f"{'PASSED' if ok else 'FAILED'} {zahl} Teile, {len(alt)} alte eigene ersetzt, gespeichert={ok}, Karte {ZIEL}")
