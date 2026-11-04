# Testkarte V2, Rohbau des kompakten Dorfs (Grundriss in umzug.json › grundriss, S7even 28.10.).
# Pflaster auf Marktplatz und Hauptstraßen, Holzgeländer (House Forge) um jeden Hof mit 6-m-Tor zur Straße, Häuser und Schmiede
# aus den House-Forge-Fertighäusern ohne Metall (houseforge_haeuser.json, S7even 29.10.), ein Holzschild je Raum am Tor, Prüfpunkte
# V2_<Raum>_P1, Startpunkte, Navigation, Angelsteg und der Himmel aus Kapitel 12. Gassen, Höfe, Arena und Wald
# malt landschaft.py in die Landschaft. Braucht die Landschaft in V2.
# Ersetzt nur seine eigenen Teile (Ordner V2/, ohne V2/Umzug und V2/Neu) und bricht ab, sobald dort fremde Teile liegen.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/rohbau.py   → Log ASH-ROHBAU
#   … rohbau.py pruefen   nur melden, welche fremden Teile in den Hausumrissen stehen (ändert nichts)
#   … rohbau.py haeuser   nur Häuser und Zäune ersetzen (der Rest bleibt, fremde Teile in der Karte sind dann erlaubt)
#   … rohbau.py schilder  nur die Raumschilder ersetzen: Holztafel auf Pfahl statt schwebender Schrift (S7even 29.10.)
import unreal, json, math, pathlib, sys
TEIL = sys.argv[1] if len(sys.argv) > 1 else "alles"
TAG = "ASH-ROHBAU"
gr = json.loads((pathlib.Path("G:/Game/Tools/testkarte_v2/umzug.json")).read_text(encoding="utf-8"))
raeume, G = gr["raeume"], gr["grundriss"]
log = lambda t: unreal.log(f"{TAG} {t}")
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EIGEN = lambda a: str(a.get_folder_path()).startswith("V2/") and not str(a.get_folder_path()).startswith(("V2/Umzug", "V2/Neu"))
FREMD_OK = (unreal.WorldSettings, unreal.Brush, unreal.NavigationData, unreal.WorldDataLayers, unreal.LandscapeProxy)
L = lambda p: unreal.load_asset(p)
FELS = L("/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Materials/Stone/MI_Stone_Wall_UVless")
HOLZ = L("/Game/Vendor/FantasyInterior01/Materials/MaterialInstances/MI_WoodenFloor_01")
WUERFEL = L("/Engine/BasicShapes/Cube")
PFLASTER = L("/Game/Vendor/ModularLostRuinKit/Models/Structure/SM_Cobblestone_Floor_6X6")
ZAUN = L("/Game/Vendor/HouseForge_01/Meshes/Wood/SM_Wood_Railings")                     # 3 m, liegt entlang y
HF = json.loads((pathlib.Path("G:/Game/Tools/testkarte_v2/houseforge_haeuser.json")).read_text(encoding="utf-8"))
NAME = {k: v.replace("frei: ", "") for k, v in raeume.items()}
zahl = 0

def neu(cls_oder_mesh, x, y, z, gier, label, ordner, skala=None, mat=None):
    """Teil in Metern (x, y) und cm (z) setzen; Static Mesh oder Klasse."""
    global zahl
    mesh = cls_oder_mesh if isinstance(cls_oder_mesh, unreal.StaticMesh) else None
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor if mesh else cls_oder_mesh, unreal.Vector(x * 100, y * 100, z), unreal.Rotator(0, 0, gier))
    if mesh:
        c = a.static_mesh_component; c.set_static_mesh(mesh)
        if mat:
            for i in range(c.get_num_materials()): c.set_material(i, mat)
    if skala: a.set_actor_scale3d(unreal.Vector(*skala))
    a.set_actor_label(label); a.set_folder_path(ordner); zahl += 1
    return a
def mittig(mesh, x, y, z, gier, label, ordner, skala=(1, 1, 1), mat=None):
    """Mesh so setzen, dass die Mitte seines Umrisses bei (x, y) liegt und die Unterkante bei z."""
    b = mesh.get_bounding_box(); cx, cy = (b.min.x + b.max.x) / 2 * skala[0], (b.min.y + b.max.y) / 2 * skala[1]
    d = math.radians(gier)
    return neu(mesh, x - (cx * math.cos(d) - cy * math.sin(d)) / 100, y - (cx * math.sin(d) + cy * math.cos(d)) / 100,
               z - b.min.z * skala[2], gier, label, ordner, skala, mat)
PFAHL = L("/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/WoodenPost/SM_WoodenPost")
TAFEL_HOLZ = L("/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Materials/Wood/MI_Wood_DarkBrown")
def holzschild(text, x, y, gier, ordner):
    """Holzschild: Pfahl (2,2 m) mit dunkler Tafel, helle Schrift auf beiden Seiten; die Vorderseite schaut in Richtung gier."""
    global zahl
    label = f"V2_Holzschild_{text}"
    d = math.radians(gier); dx, dy = math.cos(d), math.sin(d)
    neu(PFAHL, x, y, 0, gier, f"{label}_Pfahl", ordner, (1, 1, 1.45))
    breite = max(1.0, len(text) * 0.075 + 0.25)
    neu(WUERFEL, x + dx * .16, y + dy * .16, 180, gier, f"{label}_Tafel", ordner, (0.04, breite, 0.38), TAFEL_HOLZ)
    for seite, abstand, dreh in (("vorn", .182, 0), ("hinten", .138, 180)):
        a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector((x + dx * abstand) * 100, (y + dy * abstand) * 100, 180), unreal.Rotator(0, 0, gier + dreh))
        t = a.text_render
        t.set_text(unreal.Text(text)); t.set_editor_property("world_size", 13)
        t.set_editor_property("text_render_color", unreal.Color(r=240, g=228, b=200, a=255))
        t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        t.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        a.set_actor_label(f"{label}_Text_{seite}"); a.set_folder_path(ordner); zahl += 1
def pflaster(x, y, groesse, label, ordner):
    s = groesse * 100 / max(PFLASTER.get_bounding_box().max.x - PFLASTER.get_bounding_box().min.x, 1)
    a = mittig(PFLASTER, x, y, 2, 0, label, ordner, (s, s, 1), FELS)
    a.tags = [unreal.Name("IsLandscape")]
def haus(f, label, ordner):
    """Fertighaus aus House Forge, Teil für Teil in den fertigen Weltlagen (houseforge_haeuser.py)."""
    global zahl
    for i, (pfad, (x, y, z), (roll, pitch, yaw), sk) in enumerate(HF[f["info"]]["teile"]):
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z), unreal.Rotator(roll, pitch, yaw))
        a.static_mesh_component.set_static_mesh(L(pfad)); a.set_actor_scale3d(unreal.Vector(*sk))
        if "Stairs" in pfad and "Railing" not in pfad:   # 04.11.: Treppen-Kollision ist 45°, Figur läuft nur bis 44,8° → an der Treppe bis 50° begehbar
            o = unreal.WalkableSlopeOverride(); o.walkable_slope_behavior = unreal.WalkableSlopeBehavior.WALKABLE_SLOPE_INCREASE; o.walkable_slope_angle = 50.0
            a.static_mesh_component.set_walkable_slope_override(o)
        a.set_actor_label(f"{label}_{i + 1:03d}"); a.set_folder_path(f"{ordner}/{f['info']}"); zahl += 1
def zaun(k, f, ordner):
    """Zaunfelder entlang des Hofrands, 6-m-Lücke als Tor auf der Seite `tor`."""
    b = ZAUN.get_bounding_box(); lang = (b.max.y - b.min.y) / 100
    felder = []
    if f["form"] == "kreis":
        n = max(8, int(2 * math.pi * f["r"] / lang))
        tor_w = math.pi / 2 if f.get("tor") == "s" else -math.pi / 2
        for i in range(n):
            w = 2 * math.pi * (i + .5) / n
            if abs(math.atan2(math.sin(w - tor_w), math.cos(w - tor_w))) * f["r"] < 3: continue
            felder.append((f["x"] + f["r"] * math.cos(w), f["y"] + f["r"] * math.sin(w), math.degrees(w) + 90))
    else:
        x0, x1, y0, y1 = f["x"] - f["b"] / 2, f["x"] + f["b"] / 2, f["y"] - f["h"] / 2, f["y"] + f["h"] / 2
        for seite, (ax, ay, bx, by) in {"n": (x0, y0, x1, y0), "s": (x0, y1, x1, y1), "w": (x0, y0, x0, y1), "o": (x1, y0, x1, y1)}.items():
            laenge = math.dist((ax, ay), (bx, by)); n = max(1, round(laenge / lang))
            for i in range(n):
                t = (i + .5) / n; x, y = ax + (bx - ax) * t, ay + (by - ay) * t
                if seite == f.get("tor") and abs(x - f["x"]) < 3: continue
                felder.append((x, y, 0 if seite in "ns" else 90))
    for i, (x, y, gier) in enumerate(felder):
        mittig(ZAUN, x, y, 0, gier + 90, f"V2_Zaun_{k}_{i + 1}", ordner)
def torpfosten(k, f, ordner):
    """Zwei kräftige Pfosten (2,4 m) an den Enden der Torlücke; Lücke wie in zaun() aus den ausgelassenen Feldern."""
    b = ZAUN.get_bounding_box(); lang = (b.max.y - b.min.y) / 100
    if f["form"] == "kreis":
        n = max(8, int(2 * math.pi * f["r"] / lang)); tor_w = math.pi / 2 if f.get("tor") == "s" else -math.pi / 2
        aus = [2 * math.pi * (i + .5) / n for i in range(n)
               if abs(math.atan2(math.sin(2 * math.pi * (i + .5) / n - tor_w), math.cos(2 * math.pi * (i + .5) / n - tor_w))) * f["r"] < 3]
        d = [math.atan2(math.sin(w - tor_w), math.cos(w - tor_w)) for w in aus]
        enden = [tor_w + min(d) - math.pi / n, tor_w + max(d) + math.pi / n]
        punkte = [(f["x"] + f["r"] * math.cos(w), f["y"] + f["r"] * math.sin(w)) for w in enden]
    else:
        x0, x1 = f["x"] - f["b"] / 2, f["x"] + f["b"] / 2
        y = f["y"] + (f["h"] / 2 if f.get("tor") == "s" else -f["h"] / 2)
        n = max(1, round((x1 - x0) / lang)); feld = (x1 - x0) / n
        aus = [i for i in range(n) if abs(x0 + (i + .5) * feld - f["x"]) < 3]
        punkte = [(x0 + min(aus) * feld, y), (x0 + (max(aus) + 1) * feld, y)]
    for i, (x, y) in enumerate(punkte):
        mittig(PFAHL, x, y, 0, 0, f"V2_Torpfosten_{k}_{i + 1}", ordner, (1.5, 1.5, 1.6))
def tor_punkt(f, abstand):
    """Punkt vor dem Tor, `abstand` m außerhalb, und die Blickrichtung nach außen (Grad)."""
    hb = f["r"] if f["form"] == "kreis" else f["h"] / 2
    s = 1 if f.get("tor") == "s" else -1
    return f["x"], f["y"] + s * (hb + abstand), 90 if s > 0 else -90

def schilder():
    """Raumschilder: je Hof eine Holztafel 1,5 m vor dem Tor, 4,5 m neben der Torlücke, Vorderseite zur Straße; Marktplatz am Südrand;
    Beiwerk draußen (Kampfstrecke, Wolfsfeld, Hang) an seinem Rand."""
    m = G["raeume"]["mitte"]
    for i, (k, f) in enumerate(G["raeume"].items()):
        ordner = f"V2/{i:02d}_{NAME[k].split(',')[0].replace(' ', '_')}"
        if k == "mitte": holzschild("0 Marktplatz", 0, -m["r"] - 1, -90, ordner)
        else:
            x, y, blick = tor_punkt(f, 1.5)
            holzschild(f"{i} {NAME[k]}", x + 4.5, y, blick, ordner)
    for f in G["beiwerk"]:
        if f.get("draussen") or f["info"].startswith("Hang"): holzschild(f["info"], f["x"], f["y"] + f["h"] / 2 + 1, 90, "V2/Beiwerk")
def bauen():
    alle = []
    for f in list(G["raeume"].values()) + G["beiwerk"] + G.get("strassen", []):
        r = f.get("r"); b, h = (2 * r, 2 * r) if r else (f["b"], f["h"])
        alle += [(f["x"] - b / 2, f["y"] - h / 2), (f["x"] + b / 2, f["y"] + h / 2)]
    m = G["raeume"]["mitte"]
    # Pflaster: Marktplatz und Hauptstraßen in 5-m-Feldern
    for i in range(-3, 4):
        for j in range(-3, 4):
            if math.hypot(i * 5, j * 5) <= m["r"] - 1.5: pflaster(m["x"] + i * 5, m["y"] + j * 5, 5, f"V2_Pflaster_Platz_{i + 3}_{j + 3}", "V2/00_Mitte")
    for n, s in enumerate(t for t in G.get("strassen", []) if t["art"] == "pflaster"):
        nx, ny = max(1, round(s["b"] / 5)), max(1, round(s["h"] / 5))
        for i in range(nx):
            for j in range(ny):
                x, y = s["x"] - s["b"] / 2 + (i + .5) * s["b"] / nx, s["y"] - s["h"] / 2 + (j + .5) * s["h"] / ny
                if math.hypot(x - m["x"], y - m["y"]) < m["r"] - 1: continue
                pflaster(x, y, 5.1, f"V2_Pflaster_Strasse_{n + 1}_{i}_{j}", "V2/Strassen")
    # Höfe: Zaun mit Tor, Schild vor dem Tor, Prüfpunkt in der Mitte
    for i, (k, f) in enumerate(G["raeume"].items()):
        ordner = f"V2/{i:02d}_{NAME[k].split(',')[0].replace(' ', '_')}"
        if k != "mitte" and not k.startswith("frei"): zaun(k, f, ordner); torpfosten(k, f, ordner)
        neu(unreal.TargetPoint, f["x"], f["y"], 60, 0, f"V2_{k}_P1", ordner)
    for h in G.get("haeuser", []): haus(h, f"V2_Haus_{h['info']}", "V2/Haeuser")
    for f in G["beiwerk"]:
        if f["info"] == "Schmiede": haus(f, "V2_Haus_Schmiede", "V2/Haeuser")
        elif f["info"] == "Angelsteg":
            a = neu(WUERFEL, f["x"], f["y"], 30, f.get("dreh", 0), "V2_Angelsteg", "V2/Beiwerk", (f["b"], f["h"], .2), HOLZ)
            a.tags = [unreal.Name("IsLandscape")]
        elif f.get("draussen") or f["info"].startswith("Hang"): pass   # Schild: schilder()
    schilder()
    for i, y in enumerate((-4, 4)):
        neu(unreal.PlayerStart, 0, y, 120, 0, f"V2_Start_{i + 1}", "V2/Welt")
    xs, ys = [p[0] for p in alle], [p[1] for p in alle]
    nav = neu(unreal.NavMeshBoundsVolume, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 0, 0, "V2_Navigation", "V2/Welt")
    nav.set_actor_scale3d(unreal.Vector((max(xs) - min(xs) + 20) / 2, (max(ys) - min(ys) + 20) / 2, 12))
    for pfad, label in (("/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky.Ultra_Dynamic_Sky_C", "V2_Himmel_UDS"),
                        ("/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather.Ultra_Dynamic_Weather_C", "V2_Wetter_UDW"),
                        ("/Game/Ash/Systems/Weather/BP_AshSkyDriver_UDS.BP_AshSkyDriver_UDS_C", "V2_Himmel_Treiber")):
        cls = unreal.load_class(None, pfad)
        if cls: neu(cls, 0, 0, 300, 0, label, "V2/Himmel")
        else: log(f"Himmel-Teil fehlt: {pfad}")

def umrisse():
    return [(f["info"], f["x"], f["y"], f["b"], f["h"]) for f in G["haeuser"] + [b for b in G["beiwerk"] if b["info"] == "Schmiede"]]
def im_haus(a):
    o, e = a.get_actor_bounds(False); x, y = o.x / 100, o.y / 100
    return [n for n, hx, hy, b, h in umrisse() if abs(x - hx) < b / 2 + e.x / 100 - .3 and abs(y - hy) < h / 2 + e.y / 100 - .3]
def nur_haeuser():
    alt = [a for a in eas.get_all_level_actors() if EIGEN(a) and (str(a.get_folder_path()).startswith("V2/Haeuser") or a.get_actor_label().startswith("V2_Zaun_"))]
    for a in alt: eas.destroy_actor(a)
    for i, (k, f) in enumerate(G["raeume"].items()):
        if k != "mitte" and not k.startswith("frei"): zaun(k, f, f"V2/{i:02d}_{NAME[k].split(',')[0].replace(' ', '_')}")
    for h in G["haeuser"]: haus(h, f"V2_Haus_{h['info']}", "V2/Haeuser")
    for f in G["beiwerk"]:
        if f["info"] == "Schmiede": haus(f, "V2_Haus_Schmiede", "V2/Haeuser")
    return len(alt)

w = ues.get_editor_world()
if ues.get_game_world() or not w or w.get_name() != "L_AshTests_V2": log("FAILED abgebrochen: Play läuft oder V2 nicht offen")
elif not any(isinstance(a, unreal.Landscape) for a in eas.get_all_level_actors()): log("FAILED abgebrochen: keine Landschaft in V2 (Anleitung §60)")
elif TEIL == "pruefen":
    treffer = [(a.get_actor_label(), str(a.get_folder_path()), im_haus(a)) for a in eas.get_all_level_actors()
               if not str(a.get_folder_path()).startswith(("V2/Haeuser",)) and not isinstance(a, FREMD_OK + (unreal.TargetPoint,))
               and not a.get_actor_label().startswith(("V2_Zaun_", "V2_Pflaster", "V2_Himmel", "V2_Wetter", "V2_Navigation")) and im_haus(a)]
    for t in treffer: log(f"IM HAUS {t}")
    log(f"PASSED pruefen: {len(treffer)} Teile in Hausumrissen")
elif TEIL == "schilder":
    alt = [a for a in eas.get_all_level_actors() if EIGEN(a) and a.get_actor_label().startswith(("V2_Schild_", "V2_Holzschild_"))
           and not str(a.get_folder_path()).startswith("V2/Haeuser")]
    for a in alt: eas.destroy_actor(a)
    schilder(); ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} schilder: {zahl} Teile, {len(alt)} alte Schilder ersetzt, gespeichert={ok}")
elif TEIL == "torpfosten":
    alt = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("V2_Torpfosten_")]
    for a in alt: eas.destroy_actor(a)
    for i, (k, f) in enumerate(G["raeume"].items()):
        if k != "mitte" and not k.startswith("frei") and f.get("tor"): torpfosten(k, f, f"V2/{i:02d}_{NAME[k].split(',')[0].replace(' ', '_')}")
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} torpfosten: {zahl} Pfosten, {len(alt)} alte ersetzt, gespeichert={ok}")
elif TEIL == "haeuser":
    n = nur_haeuser(); ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} haeuser: {zahl} Teile, {n} alte ersetzt, gespeichert={ok}")
else:
    fremd = [a.get_actor_label() for a in eas.get_all_level_actors()
             if not str(a.get_folder_path()).startswith("V2/") and not isinstance(a, FREMD_OK) and a.get_class().get_name() != "GameplayDebuggerPlayerManager"]
    if fremd: log(f"FAILED fremde Teile in der Karte, nichts ersetzt: {fremd[:12]}")
    else:
        alt = [a for a in eas.get_all_level_actors() if EIGEN(a)]
        for a in alt: eas.destroy_actor(a)
        bauen()
        ok = les.save_current_level()
        log(f"{'PASSED' if ok else 'FAILED'} {zahl} Teile, {len(alt)} alte eigene ersetzt, gespeichert={ok}")
