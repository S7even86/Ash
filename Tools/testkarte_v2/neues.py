# Testkarte V2: neue Teile, die es auf der alten Karte nicht gab.
#  - Raum Kleidung: je Rüstungsset ein Kleiderständer (Holzpuppe mit dem Set) und davor eine Kiste mit genau diesem Set
#    (Beute-Zeilen Ash_V2_Kleidung_<Set> in Tools/ash_tables/ash_loot_slice.csv), dazu die Spiegel-Ecke mit Licht und drei Kamera-Punkten.
#  - Raum Bewegung: Zaun 1 m, Mauer 1,5 m, Kante 2 m mit Schildern.
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu). Bricht ab bei Play oder wenn nicht V2 offen ist.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/neues.py   → Log ASH-NEU
import unreal, json, csv, math, pathlib
TAG = "ASH-NEU"
u = json.loads(pathlib.Path("G:/Game/Tools/testkarte_v2/umzug.json").read_text(encoding="utf-8"))
R = u["grundriss"]["raeume"]
kleidung = {r["row"]: r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_kleidung.csv", encoding="utf-8"))}
SETS = [("Linen", "Leinen"), ("Wool", "Wolle"), ("Leather", "Leder"), ("Rogue", "Schurke"), ("Chain", "Kette"), ("Paladin", "Paladin"), ("Civil", "Bürger")]
SLOTS = ("Body", "Legs", "Feet", "Hands", "Head")      # je Slot das Hauptstück, ohne B-Fassungen
log = lambda t: unreal.log(f"{TAG} {t}")
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
HOLZ = unreal.load_asset("/Game/Vendor/FantasyInterior01/Materials/MaterialInstances/MI_WoodenFloor_01")
FELS = unreal.load_asset("/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Materials/Stone/MI_Stone_Wall_UVless")
WUERFEL = unreal.load_asset("/Engine/BasicShapes/Cube")
KOERPER = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
KISTE = unreal.EditorAssetLibrary.load_blueprint_class("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1")
BEUTE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")

def welt(raum, lx, ly):
    """Punkt im Raum (lokal in Metern, x entlang der langen Seite) → Welt in cm, mit Drehung des Raums."""
    f = R[raum]; d = math.radians(f.get("dreh", 0))
    return unreal.Vector((f["x"] + lx * math.cos(d) - ly * math.sin(d)) * 100, (f["y"] + lx * math.sin(d) + ly * math.cos(d)) * 100, 0)
def setzen(a, label, ordner):
    a.set_actor_label(label); a.set_folder_path(f"V2/Neu/{ordner}")
    return a
def platte(raum, lx, ly, sx, sy, sz, mat, label, ordner, z0=0):
    p = welt(raum, lx, ly); p.z = z0 + sz * 50
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, p, unreal.Rotator(0, 0, R[raum].get("dreh", 0)))
    c = a.static_mesh_component; c.set_static_mesh(WUERFEL); c.set_material(0, mat)
    a.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    return setzen(a, label, ordner)
def vorn(raum):
    """+1, wenn das Tor des Raums im Süden liegt (Blick nach +Y), sonst −1: alles schaut zum Tor."""
    return 1 if R[raum].get("tor", "s") == "s" else -1
def schild(raum, lx, ly, z, text, label, ordner, groesse=60):
    """Ein Schild, die Schrift schaut zum Tor des Raums (gedreht mit dem Raum)."""
    p = welt(raum, lx, ly); p.z = z
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, p, unreal.Rotator(0, 0, R[raum].get("dreh", 0) + 90 * vorn(raum)))
    t = a.text_render
    t.set_text(unreal.Text(text)); t.set_editor_property("world_size", groesse)
    t.set_editor_property("text_render_color", unreal.Color(r=40, g=90, b=230, a=255))
    t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    setzen(a, label, ordner)

def stationen_anwenden(ordner):
    """Setzt die Teile dieses Ordners an den Ort aus stationen.json (S7evens Umbau d954e1166, check_stationen.py)."""
    teile = json.load(open("G:/Game/Tools/testkarte_v2/stationen.json", encoding="utf-8"))[ordner]
    for a in eas.get_all_level_actors():
        if str(a.get_folder_path()) == f"V2/Neu/{ordner}":
            if a.get_actor_label() not in teile:
                raise RuntimeError(f"{a.get_actor_label()} fehlt in stationen.json")
            ort, rot = teile[a.get_actor_label()]
            a.set_actor_location_and_rotation(unreal.Vector(*ort), unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]), False, False)
def kleiderstaender():
    n = 0
    for i, (key, name) in enumerate(SETS):
        lx, ordner = -13.5 + i * 4.5, f"Kleidung/{name}"
        v = vorn("kleidung")            # Puppen und Kisten schauen zum Tor, die Kiste steht davor
        platte("kleidung", lx, -5 * v, .9, .9, .12, HOLZ, f"V2_Staender_{key}_Sockel", ordner)
        p = welt("kleidung", lx, -5 * v); p.z = 12
        rot = unreal.Rotator(0, 0, R["kleidung"]["dreh"] + (0 if v > 0 else 180))
        teile = [("Koerper", KOERPER)] + [(s, unreal.load_asset(kleidung[f"Ash_Cloth_{key}_{s}"]["mesh"])) for s in SLOTS if f"Ash_Cloth_{key}_{s}" in kleidung]
        for s, mesh in teile:
            if not mesh: log(f"Modell fehlt: {key} {s}"); continue
            a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, p, rot)
            c = a.skeletal_mesh_component
            c.set_skeletal_mesh_asset(mesh)
            if s == "Koerper":            # Holzpuppe: Körper ohne Kopf, ganz in Holz
                for m in range(c.get_num_materials()): c.set_material(m, HOLZ)
            setzen(a, f"V2_Staender_{key}_{s}", ordner); n += 1
        k = eas.spawn_actor_from_class(KISTE, welt("kleidung", lx, -1.5 * v), rot)
        k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name=f"Ash_V2_Kleidung_{key}"))
        setzen(k, f"V2_Kiste_Kleidung_{key}", ordner)
        schild("kleidung", lx, -5 * v, 230, name, f"V2_Schild_Staender_{key}", ordner, 45)
    return n

def spiegel_ecke():
    mitte = welt("kleidung", 13, 6); mitte.z = 0
    setzen(eas.spawn_actor_from_class(unreal.TargetPoint, mitte, unreal.Rotator(0, 0, 0)), "V2_Kleidung_Spiegel", "Kleidung/Spiegel")
    platte("kleidung", 13, 6, 2.5, 2.5, .05, HOLZ, "V2_Kleidung_Spiegel_Boden", "Kleidung/Spiegel")
    for name, winkel in (("vorn", 90), ("seitlich", 0), ("hinten", -90)):
        w = math.radians(winkel + R["kleidung"]["dreh"])
        p = unreal.Vector(mitte.x + 280 * math.cos(w), mitte.y + 280 * math.sin(w), 150)
        blick = unreal.MathLibrary.find_look_at_rotation(p, unreal.Vector(mitte.x, mitte.y, 120))
        setzen(eas.spawn_actor_from_class(unreal.CameraActor, p, blick), f"V2_Kleidung_Kamera_{name}", "Kleidung/Spiegel")
    w = math.radians(60 + R["kleidung"]["dreh"])
    p = unreal.Vector(mitte.x + 220 * math.cos(w), mitte.y + 220 * math.sin(w), 260)
    licht = eas.spawn_actor_from_class(unreal.RectLight, p, unreal.MathLibrary.find_look_at_rotation(p, unreal.Vector(mitte.x, mitte.y, 120)))
    licht.rect_light_component.set_editor_property("intensity", 8.0)
    setzen(licht, "V2_Kleidung_Licht", "Kleidung/Spiegel")

def kletterstrecke():
    for lx, sx, sz, mat, text, label in ((-14, .15, 1.0, HOLZ, "Zaun 1 m", "Zaun"), (-4, .6, 1.5, FELS, "Mauer 1,5 m", "Mauer"),
                                         (7, 4, 2.0, FELS, "Kante 2 m", "Kante")):
        platte("bewegung", lx, 0, sx, 8, sz, mat, f"V2_Bewegung_{label}", "Bewegung")
        schild("bewegung", lx, 5, sz * 100 + 60, text, f"V2_Schild_Bewegung_{label}", "Bewegung", 50)
    schild("bewegung", 18, 0, 200, "Ausdauer: Runde um den Marktplatz", "V2_Schild_Bewegung_Ausdauer", "Bewegung", 50)

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()).startswith("V2/Neu")]
    for a in alt: eas.destroy_actor(a)
    n = kleiderstaender(); spiegel_ecke(); kletterstrecke()
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} 7 Kleiderständer ({n} Modelle), Spiegel-Ecke, Kletterstrecke; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
