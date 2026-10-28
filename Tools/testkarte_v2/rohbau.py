# Testkarte V2, Aufgabe 2 (grob): legt L_AshTests_V2 nach dem Dorf-Grundriss aus umzug.json an.
# Boden, Raumflächen, Gassen, blaue Schilder, Startpunkte, Prüfpunkte V2_<Raum>_P1, Navigation, Himmel aus Kapitel 12.
# Bricht ab, wenn Play läuft, eine Karte ungespeichert ist oder L_AshTests_V2 schon existiert (nie über Handarbeit laufen).
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/rohbau.py   → Log ASH-ROHBAU
import unreal, json, math, pathlib
TAG, ZIEL = "ASH-ROHBAU", "/Game/Ash/Dev/Maps/L_AshTests_V2"
gr = json.loads((pathlib.Path("G:/Game/Tools/testkarte_v2/umzug.json")).read_text(encoding="utf-8"))
raeume, G = gr["raeume"], gr["grundriss"]
log = lambda t: unreal.log(f"{TAG} {t}")

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
def abbruch():
    if ues.get_game_world(): return "Play läuft"
    if unreal.EditorAssetLibrary.does_asset_exist(ZIEL): return "L_AshTests_V2 gibt es schon"
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty: return f"ungespeicherte Karte: {dirty}"

MAT = {k: unreal.load_asset(p) for k, p in {
    "gras": "/Game/Vendor/Brushify/DesignPacks/MasterMaterial/Presets/Landscape/MI_Grass",
    "erde": "/Game/Vendor/UltimateFarming/Materials/MI_Ground",
    "sand": "/Game/Vendor/Brushify/Materials/Landscape/ProceduralMeshes/Rocks/Pebbles_01/MI_Pebbles_01_beach",
    "fels": "/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Materials/Stone/MI_Stone_Wall_UVless",
    "pflaster": "/Game/Vendor/MedievalGameEnvironment/Megascans/Surfaces/Cobblestone/MI_Cobblestone",
    "holz": "/Game/Vendor/FantasyInterior01/Materials/MaterialInstances/MI_WoodenFloor_01",
}.items()}
BODEN = {"mitte": "pflaster", "kleidung": "holz", "waffen": "holz", "kampf": "sand", "rohstoffe": "erde",
         "herstellen": "fels", "bauen": "gras", "essen": "erde", "wasser": "fels", "bewegung": "fels",
         "schlafen": "holz", "material": "holz"}            # frei_*: keine Fläche, nur Schild und Punkt
BEI = {"Schießbahn 30 m": "sand", "Schmiede": "fels", "Angelsteg": "holz"}
WUERFEL, ZYL = unreal.load_asset("/Engine/BasicShapes/Cube"), unreal.load_asset("/Engine/BasicShapes/Cylinder")
NAME = {k: v.replace("frei: ", "") for k, v in raeume.items()}

zahl = 0
def flaeche(mesh, x, y, z, sx, sy, sz, gier, mat, label, ordner):
    global zahl
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x * 100, y * 100, z), unreal.Rotator(0, 0, gier))
    c = a.static_mesh_component
    c.set_static_mesh(mesh); c.set_material(0, MAT[mat])
    a.set_actor_scale3d(unreal.Vector(sx, sy, sz)); a.set_actor_label(label); a.set_folder_path(ordner)
    zahl += 1
    return a
def form(f, z, dicke, mat, label, ordner):
    if f["form"] == "kreis": return flaeche(ZYL, f["x"], f["y"], z, 2 * f["r"], 2 * f["r"], dicke, 0, mat, label, ordner)
    if f["form"] == "poly":   # grob: Ellipse über den Umriss, der freie Umriss kommt beim Feinbau
        xs, ys = [p[0] for p in f["punkte"]], [p[1] for p in f["punkte"]]
        return flaeche(ZYL, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, z, max(xs) - min(xs), max(ys) - min(ys), dicke, 0, mat, label, ordner)
    return flaeche(WUERFEL, f["x"], f["y"], z, f["b"], f["h"], dicke, f["dreh"], mat, label, ordner)
def schild(text, x, y, ordner, z=450):
    global zahl
    for i, gier in enumerate((0, 180)):     # zwei Seiten, von beiden Richtungen lesbar
        a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x * 100, y * 100, z), unreal.Rotator(0, 0, gier))
        t = a.text_render
        t.set_editor_property("text", text); t.set_editor_property("world_size", 160)
        t.set_editor_property("text_render_color", unreal.Color(r=40, g=90, b=230, a=255))
        t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        a.set_actor_label(f"V2_Schild_{text}_{i + 1}"); a.set_folder_path(ordner)
        zahl += 1
def punkt(cls, label, x, y, z, ordner):
    global zahl
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x * 100, y * 100, z), unreal.Rotator(0, 0, 0))
    a.set_actor_label(label); a.set_folder_path(ordner); zahl += 1
    return a

def bauen():
    global zahl
    if not les.new_level(ZIEL, False):
        log("FAILED neue Karte ließ sich nicht anlegen")
        return
    # Ausdehnung wie auf der Raum-Seite
    def ecken(f):
        if f["form"] == "kreis": return [(f["x"] + s * f["r"], f["y"] + t * f["r"]) for s in (-1, 1) for t in (-1, 1)]
        if f["form"] == "poly": return [tuple(p) for p in f["punkte"]]
        w = max(f["b"], f["h"]) / 2 * 1.1
        return [(f["x"] + s * w, f["y"] + t * w) for s in (-1, 1) for t in (-1, 1)]
    alle = [p for f in list(G["raeume"].values()) + G["beiwerk"] for p in ecken(f)]
    x0, x1 = min(p[0] for p in alle) - 20, max(p[0] for p in alle) + 20
    y0, y1 = min(p[1] for p in alle) - 20, max(p[1] for p in alle) + 20
    flaeche(WUERFEL, (x0 + x1) / 2, (y0 + y1) / 2, -50, x1 - x0, y1 - y0, 1, 0, "gras", "V2_Boden", "V2/Welt")

    # Gassen: dieselbe weiche Kurve wie auf der Seite, als Kette flacher Platten
    for n, g in enumerate(G["gassen"]):
        kurve = [tuple(g[0])]
        for i in range(1, len(g) - 1):
            a = kurve[-1]; b = g[i]; c = ((g[i][0] + g[i + 1][0]) / 2, (g[i][1] + g[i + 1][1]) / 2)
            kurve += [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * b[1] + t * t * c[1]) for t in (.25, .5, .75, 1)]
        kurve.append(tuple(g[-1]))
        for i, (a, b) in enumerate(zip(kurve, kurve[1:])):
            lang = math.dist(a, b)
            if lang < .5: continue
            flaeche(WUERFEL, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1, lang + 1, 6, .04, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), "erde", f"V2_Gasse_{n + 1}_{i + 1}", "V2/Gassen")
        for i, p in enumerate(kurve):   # runde Gelenke
            flaeche(ZYL, p[0], p[1], 1, 6, 6, .04, 0, "erde", f"V2_Gasse_{n + 1}_Gelenk_{i + 1}", "V2/Gassen")

    for i, (k, f) in enumerate(G["raeume"].items()):
        ordner = f"V2/{i:02d}_{NAME[k].split(',')[0].replace(' ', '_')}"
        if k in BODEN: form(f, 5, .1, BODEN[k], f"V2_{k}_Flaeche", ordner)
        schild(f"{i} {NAME[k]}", f["x"], f["y"], ordner)
        punkt(unreal.TargetPoint, f"V2_{k}_P1", f["x"], f["y"], 60, ordner)
    for f in G["beiwerk"]:
        if f["info"] in BEI: form(f, 30 if f["info"] == "Angelsteg" else 8, .1, BEI[f["info"]], f"V2_{f['info']}", "V2/Beiwerk")
        else: schild(f["info"], f["x"], f["y"], "V2/Beiwerk", z=300)

    for i, y in enumerate((-4, 4)):
        punkt(unreal.PlayerStart, f"V2_Start_{i + 1}", 0, y, 120, "V2/Welt")
    nav = punkt(unreal.NavMeshBoundsVolume, "V2_Navigation", (x0 + x1) / 2, (y0 + y1) / 2, 0, "V2/Welt")
    nav.set_actor_scale3d(unreal.Vector((x1 - x0) / 2, (y1 - y0) / 2, 10))

    # Himmel aus Kapitel 12: Ultra Dynamic Sky, Ultra Dynamic Weather, Treiber am Wettermanager
    for pfad, label in (("/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky.Ultra_Dynamic_Sky_C", "V2_Himmel_UDS"),
                        ("/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather.Ultra_Dynamic_Weather_C", "V2_Wetter_UDW"),
                        ("/Game/Ash/Systems/Weather/BP_AshSkyDriver_UDS.BP_AshSkyDriver_UDS_C", "V2_Himmel_Treiber")):
        cls = unreal.load_class(None, pfad)
        if cls: punkt(cls, label, 0, 0, 300, "V2/Himmel")
        else: log(f"Himmel-Teil fehlt: {pfad}")

    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} {zahl} Teile, gespeichert={ok}, Karte {ZIEL}")

grund = abbruch()
if grund: log(f"FAILED abgebrochen, nichts verändert: {grund}")
else: bauen()
