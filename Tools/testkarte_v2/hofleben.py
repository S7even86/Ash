# Testkarte V2 (S7even 29.10., „Karte schöner“, Punkt 3 „Höfe beleben“): Requisiten an den Häusern und Grün an den Zäunen.
#  Schmiede: Holzstapel, Hackklotz mit Scheiten, Schubkarre · Waffenkammer: Waffenständer, Fässer · Werkstatt: Leiter, Eimer
#  Bauernhaus: Heuhaufen, Heuballen, Trog, Eimer · Schneiderhaus: Kiste, Korb, Kleiderständer (Westwand) · Hütte: Holzstapel, Eimer
#  Zäune: Sträucher, Farn und hohes Gras außen am Zaun der Höfe (nicht an den Toren), ohne Kollision.
# Jedes Teil wird nur gesetzt, wenn es kein fremdes Teil berührt (Tische, Stationen, Beete, Kleiderständer, Schilder …); sonst steht
# es im Log unter „übersprungen“. Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Hofleben).
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/hofleben.py   → Log ASH-NEU
import unreal, math, random, json, pathlib
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Hofleben"
G = json.loads(pathlib.Path("G:/Game/Tools/testkarte_v2/umzug.json").read_text(encoding="utf-8"))["grundriss"]
V = "/Game/Vendor/"
M = {"holz": "LakeTown/Meshes/SM_WoodPileA", "holz2": "LakeTown/Meshes/SM_WoodPileB", "scheite": "FantasyInterior01/Meshes/SM_Firewood_01",
     "klotz": "MedievalGameEnvironment/Megascans/3D_Assets/WoodStump/SM_WoodStump", "karre": "MedievalGameEnvironment/Megascans/3D_Assets/WoodenWheelbarrow/SM_WoodenWheelbarrow",
     "trog": "MedievalGameEnvironment/Megascans/3D_Assets/OldWoodenTrough/SM_OldWoodenTrough", "eimer": "MedievalGameEnvironment/Megascans/3D_Assets/OldWoodenBucketA/SM_OldWoodenBucketA",
     "heuhaufen": "Windmills/Meshes/SM_Haystack_01", "heuballen": "Windmills/Meshes/SM_HayBale02", "waffen": "Dungeon/Swords/Meshes/SM_Medieval_Weapons_Rack_01",
     "fass": "MedievalGameEnvironment/Megascans/3D_Assets/WoodenBarrelB/SM_WoodenBarrelB", "leiter": "MedievalGameEnvironment/Megascans/3D_Assets/Ladder/SM_Ladder",
     "korb": "FantasyInterior01/Meshes/SM_Basket_01",
     "staender": "FantasyInterior01/Meshes/SM_CoatRack_01", "kiste": "FantasyInterior01/Meshes/SM_Crate_01",
     "strauch": "MAEOakForest/Meshes/Environments/Bushes/Mock_Privet/SM_MockPrivet_a", "farn": "MedievalGameEnvironment/Megascans/3D_Plants/FernB/SM_FernB_01",
     "farn2": "MAEOakForest/Meshes/Environments/GroundPlants/Male_Fern/SM_Male_Fern_a", "gras": "ModularLostRuinKit/Models/Nature/Foliage/SM_Fol_Grass_Hay_Set1",
     "besen": "MedievalGameEnvironment/Megascans/3D_Plants/DeadBroomBush/SM_DeadBroomBush_V3"}
H = {h["info"]: h for h in G["haeuser"] + [b for b in G["beiwerk"] if b["info"] == "Schmiede"]}
# Requisiten je Haus: (Modell, längs, vor, Gier zum Haus, Maßstab) – längs entlang der Vorderwand (m, + = rechts vom Blick aus dem Haus),
# vor = Abstand vor der Vorderwand (m); Vorderseite = Seite zum Hoftor
REQ = {"Schmiede": [("holz", 2.6, 1.2, 0, 1.0), ("klotz", -1.8, 2.2, 0, 1.0), ("scheite", -1.0, 2.4, 30, 1.0), ("karre", -3.2, 3.6, 120, 1.0)],
       "Waffenkammer": [("waffen", -5.5, 1.0, 0, 1.0), ("waffen", -3.6, 1.0, 0, 1.0), ("fass", -7.5, 1.0, 0, 1.0), ("fass", -7.4, 1.8, 0, 1.0)],
       "Werkstatt": [("leiter", -6.5, 0.4, 0, 1.0), ("eimer", -5.2, 0.8, 0, 1.0), ("fass", 6.6, 1.0, 0, 1.0)],
       "Bauernhaus": [("heuhaufen", 5.2, 3.0, 0, 0.8), ("heuballen", 3.4, 1.5, 70, 0.7), ("trog", -4.5, 1.6, 0, 1.0), ("eimer", -3.0, 1.2, 0, 1.0)],
       "Hütte": [("holz2", 3.4, 0.8, 0, 0.8), ("eimer", -2.6, 1.0, 0, 1.0)]}
# Vor dem Schneiderhaus stehen die Kleiderständer (y ≈ 33) → dessen Requisiten an die Seitenwände (Weltlage x, y in m, Gier, Maßstab)
#  (Westwand; an der Ostwand liegt der Bildbereich der Spiegel-Kameras)
#  (SM_Fabric01/02 sind Tischdecken und schweben ohne Tisch, darum Kiste und Korb)
SEITLICH = [("kiste", -34.4, 42.0, 15, 1.0), ("korb", -34.6, 44.2, 0, 1.0), ("staender", -34.4, 39.5, 90, 1.0)]
PFLANZEN = ["strauch", "farn", "farn2", "gras", "gras", "besen"]
n, weg = 0, []

def mesh(k):
    m = unreal.load_asset(V + M[k])
    if not m: raise RuntimeError(f"Modell fehlt: {M[k]}")
    return m

def fremde_kaesten():
    aus = []
    for a in eas.get_all_level_actors():
        f, l = str(a.get_folder_path()), a.get_actor_label()
        if isinstance(a, (unreal.LandscapeProxy, unreal.Brush, unreal.WorldSettings)) or f.startswith(("V2/Neu/" + ORDNER, "V2/Himmel", "V2/Welt", "Ash/Wasser")) \
           or l.startswith(("V2_Zaun_", "V2_Pflaster", "V2_Wald_")) or "Ocean" in a.get_class().get_name() or "River" in a.get_class().get_name():
            continue
        o, e = a.get_actor_bounds(False)
        if e.x < 2000 and e.y < 2000 and (e.x > 5 or e.y > 5): aus.append((o, e))
    return aus

def frei(a, kaesten, rand=10.0):
    o, e = a.get_actor_bounds(False)
    return not any(abs(o.x - k.x) < e.x + ke.x - rand and abs(o.y - k.y) < e.y + ke.y - rand and abs(o.z - k.z) < e.z + ke.z for k, ke in kaesten)

def setze(k, x, y, gier, skala, label, kaesten, kollision=True):
    global n
    m = mesh(k); b = m.get_bounding_box()
    cx, cy = (b.min.x + b.max.x) / 2 * skala, (b.min.y + b.max.y) / 2 * skala
    d = math.radians(gier)
    ort = unreal.Vector(x * 100 - (cx * math.cos(d) - cy * math.sin(d)), y * 100 - (cx * math.sin(d) + cy * math.cos(d)), -b.min.z * skala)
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, ort, unreal.Rotator(roll=0, pitch=0, yaw=gier))
    a.static_mesh_component.set_static_mesh(m); a.set_actor_scale3d(unreal.Vector(skala, skala, skala))
    if not kollision: a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    if not frei(a, kaesten):
        weg.append(label); eas.destroy_actor(a); return None
    setzen(a, f"V2_Hof_{label}", ORDNER); n += 1
    return a

def hof_von(f):
    for r in G["raeume"].values():
        if r["form"] == "rect" and abs(f["x"] - r["x"]) <= r["b"] / 2 and abs(f["y"] - r["y"]) <= r["h"] / 2: return r

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    kaesten = fremde_kaesten()
    # 1) Requisiten vor den Häusern: Blickrichtung aus dem Haus = zum Hoftor (s: +y, n: −y)
    for name, liste in REQ.items():
        f = H[name]; v = 1 if hof_von(f)["tor"] == "s" else -1
        front = f["y"] + v * f["h"] / 2
        for i, (k, laengs, vor, gier, skala) in enumerate(liste):
            setze(k, f["x"] - v * laengs, front + v * vor, gier + (0 if v > 0 else 180), skala, f"{name}_{k}_{i + 1}", kaesten)
    for i, (k, x, y, gier, skala) in enumerate(SEITLICH):
        setze(k, x, y, gier, skala, f"Schneiderhaus_{k}_{i + 1}", kaesten)
    # 2) Grün außen an den Hofzäunen, alle 5–9 m, nicht in der Torlücke (±4 m) und nicht auf der Torseite neben dem Schild
    zufall = random.Random(2911)
    for k, r in G["raeume"].items():
        if r["form"] != "rect" or k == "mitte" or k.startswith("frei"): continue
        x0, x1, y0, y1 = r["x"] - r["b"] / 2, r["x"] + r["b"] / 2, r["y"] - r["h"] / 2, r["y"] + r["h"] / 2
        for seite, (ax, ay, bx, by, nx, ny) in {"n": (x0, y0, x1, y0, 0, -1), "s": (x0, y1, x1, y1, 0, 1), "w": (x0, y0, x0, y1, -1, 0), "o": (x1, y0, x1, y1, 1, 0)}.items():
            laenge = math.dist((ax, ay), (bx, by)); t = zufall.uniform(1.5, 4.0)
            while t < laenge - 1.5:
                x, y = ax + (bx - ax) * t / laenge + nx * 0.9, ay + (by - ay) * t / laenge + ny * 0.9
                if not (seite == r.get("tor") and abs(x - r["x"]) < 9):
                    p = zufall.choice(PFLANZEN)
                    setze(p, x, y, zufall.uniform(0, 360), zufall.uniform(0.7, 1.1), f"Gruen_{k}_{seite}_{int(t)}", kaesten, kollision=False)
                t += zufall.uniform(5.0, 9.0)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Hofleben: {n} Teile gesetzt, {len(weg)} übersprungen {weg[:25]}; {len(alt)} alte ersetzt; gespeichert={ok}")
