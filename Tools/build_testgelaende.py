# Testgelände-Rohbau auf L_AshTests (Roadmap Schritt B, S7even 08.10.: „gemischt, du stellst den Rohbau“; Räume größer, Teile mit
# umziehen). Stellt Wände (4 m, Durchgänge 4 m), Raum-Schilder und eine Bau-Rampe (15°, IsLandscape) auf, zieht Bett/Schlafrolle/
# Standfackel, Dach+Feuer (Paket 6) und die 9 Test-Kisten samt Schildern in ihre Räume, vergrößert die Navigation.
# ACHTUNG seit 09.10.: S7even baut von Hand weiter (8 Wände entfernt: Wand_003-005, 009, 010, 052, 060, 061). Ein neuer Lauf
# stellt alle Wände wieder her und setzt die Umzüge zurück – nur nach Rücksprache ausführen.
# Wiederholbar: alles mit Tag AshTestgelaende wird vorher entfernt, Umzüge setzen feste Ziele. Becken, Kampftest, Stationen,
# Erntestellen, Übungsplatz und Kampfecke bleiben stehen.
# Aufruf: ue_remote.py G:/Game/Tools/build_testgelaende.py --timeout 300   (Editor offen, L_AshTests geladen, kein Play)
import unreal

TAG = "ASH-TESTGELAENDE"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
MARK = "AshTestgelaende"
WALL_H, WALL_T, DOOR = 400.0, 40.0, 400.0
CUBE = "/Engine/BasicShapes/Cube"
WALL_MI = "/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Materials/Stone/MI_Stone_Wall_UVless"

# Raum: Name, x0, x1, y0, y1, Boden-z (Wände von z bis z+Höhe), Schildtext
ROOMS = {
    "Wasser": (-3300, -300, -1500, 1500, -400, "WASSER"),
    "Start": (-300, 450, -1800, 1600, 0, "START"),
    "Schlafen": (-1100, 2000, -3900, -1800, 0, "SCHLAFEN"),
    "Kampf": (450, 2000, -1800, -800, 0, "KAMPF"),
    "Herstellen": (450, 2000, -800, 1600, 0, "HERSTELLEN"),
    "Ausruestung": (-300, 2000, 1600, 3200, 0, "AUSRÜSTUNG"),
    "Ernte": (2000, 4800, -1300, 1300, 0, "ERNTE"),
    "Klima": (4800, 5950, -1300, 1300, 0, "KLIMA"),
    "Bauen": (2000, 6800, 1300, 3900, 0, "BAUEN"),
    "Spaeter1": (2000, 3200, -3900, -1300, 0, "SPÄTER: TIERE"),
    "Spaeter2": (3200, 4400, -3900, -1300, 0, "SPÄTER: TOD / GRAB"),
    "Spaeter3": (4400, 5600, -3900, -1300, 0, "SPÄTER: DORF"),
    "Spaeter4": (5600, 6800, -3900, -1300, 0, "SPÄTER: ZAUBER"),
}
DOORS = [("Start", "Wasser"), ("Start", "Herstellen"), ("Start", "Kampf"), ("Start", "Schlafen"), ("Start", "Ausruestung"),
         ("Herstellen", "Kampf"), ("Herstellen", "Ernte"), ("Herstellen", "Ausruestung"), ("Ausruestung", "Bauen"),
         ("Ernte", "Bauen"), ("Ernte", "Klima"), ("Ernte", "Spaeter1"), ("Ernte", "Spaeter2"), ("Schlafen", "Spaeter1"),
         ("Spaeter1", "Spaeter2"), ("Spaeter2", "Spaeter3"), ("Spaeter3", "Spaeter4"), ("Klima", "Spaeter3"), ("Bauen", "Klima")]
OUTER_DOORS = [("x", 5950, 0.0)]          # Klima Ostwand bei y 0: Weg zu Übungsplatz und Kampfecke
MOVES = {  # Label -> Ziel (x, y, z)
    # 19.10. (S7even: „Schießstand in Raum Schlafen, Betten woanders hin“): Schlafen zieht nach Später 3 (Dorf), Versatz (+4300, +50)
    "Ash_Test_P6_Standfackel": (4600, -2250, 0), "Ash_Test_P6_Bett": (5000, -2650, 0), "Ash_Test_P6_Schlafrolle": (5400, -2650, 0),
    "Ash_Test_P6_Dach": (5370, -700, 320), "Ash_Test_P6_Feuer_Dach": (5370, -700, 0),
}
CHESTS = ["RohHolz", "RohStein", "RohTier", "Steinwerkzeug", "Metall", "Kleidung", "Wasser", "Bauteile", "Plaene"]
CHEST_POS = [(300, 1850), (300, 2150), (300, 2450), (300, 2750), (300, 3050), (1100, 1850), (1100, 2150), (1100, 2450), (1100, 2750)]

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: bitte {MAP} öffnen")

actors = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
old = [a for a in eas.get_all_level_actors() if MARK in [str(t) for t in a.tags]]
for a in old:
    eas.destroy_actor(a)
print(f"{TAG} alte Rohbau-Teile entfernt: {len(old)}")

cube = unreal.load_asset(CUBE)
wall_mi = unreal.load_asset(WALL_MI)


def box(label, folder, cx, cy, cz, sx, sy, sz, rot=None, landscape=False):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(cx, cy, cz), rot or unreal.Rotator(roll=0, pitch=0, yaw=0))
    c = a.static_mesh_component
    c.set_static_mesh(cube)
    c.set_material(0, wall_mi)
    a.set_actor_scale3d(unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    a.tags = [unreal.Name(MARK)] + ([unreal.Name("IsLandscape")] if landscape else [])
    return a


# --- Wände: alle Raumkanten in Stücke zwischen allen Knickpunkten zerlegen, doppelte zusammenfassen, Türen aussparen ---
def edges():
    out = []
    for n, (x0, x1, y0, y1, z, _) in ROOMS.items():
        out += [("x", x0, y0, y1, z), ("x", x1, y0, y1, z), ("y", y0, x0, x1, z), ("y", y1, x0, x1, z)]
    return out


def shared(a, b):
    ax0, ax1, ay0, ay1, _, _ = ROOMS[a]
    bx0, bx1, by0, by1, _, _ = ROOMS[b]
    for xa in (ax0, ax1):
        if xa in (bx0, bx1):
            lo, hi = max(ay0, by0), min(ay1, by1)
            if hi - lo >= DOOR + 100:
                return ("x", xa, (lo + hi) / 2)
    for ya in (ay0, ay1):
        if ya in (by0, by1):
            lo, hi = max(ax0, bx0), min(ax1, bx1)
            if hi - lo >= DOOR + 100:
                return ("y", ya, (lo + hi) / 2)
    raise RuntimeError(f"{TAG}: {a} und {b} grenzen nicht aneinander")


doors = [shared(a, b) for a, b in DOORS] + OUTER_DOORS
segs = {}
for axis, pos, lo, hi, z in edges():
    cuts = {lo, hi}
    for ax2, p2, l2, h2, _ in edges():          # Knickpunkte anderer Kanten auf dieser Linie
        if ax2 == axis and p2 == pos:
            cuts |= {l2, h2}
        elif ax2 != axis and l2 <= pos <= h2:
            cuts.add(p2)
    for d_ax, d_pos, d_mid in doors:
        if d_ax == axis and d_pos == pos:
            cuts |= {d_mid - DOOR / 2, d_mid + DOOR / 2}
    pts = sorted(c for c in cuts if lo <= c <= hi)
    for s, e in zip(pts, pts[1:]):
        if e - s < 1:
            continue
        mid = (s + e) / 2
        if any(d_ax == axis and d_pos == pos and abs(mid - d_mid) < DOOR / 2 for d_ax, d_pos, d_mid in doors):
            continue
        key = (axis, pos, round(s), round(e))
        segs[key] = min(segs.get(key, z), z)
for i, ((axis, pos, s, e), z) in enumerate(sorted(segs.items())):
    length = e - s + WALL_T
    if axis == "x":
        box(f"Ash_Test_Wand_{i:03d}", "Testgelaende/Waende", pos, (s + e) / 2, z + WALL_H / 2, WALL_T, length, WALL_H)
    else:
        box(f"Ash_Test_Wand_{i:03d}", "Testgelaende/Waende", (s + e) / 2, pos, z + WALL_H / 2, length, WALL_T, WALL_H)
print(f"{TAG} Wände: {len(segs)} Stücke, Türen: {len(doors)}")

# --- Raum-Schilder: Kopie des vorhandenen Schilds (Lage/Farbe/Größe), an der Westseite jedes Raums, lesbar von Westen ---
proto = actors["Ash_Test_Schild_Werkbank"]
for n, (x0, x1, y0, y1, z, text) in ROOMS.items():
    s = eas.duplicate_actor(proto)
    s.set_actor_location(unreal.Vector(x0 + 120, (y0 + y1) / 2, z + 330), False, False)
    s.text_render.set_text(unreal.Text(text))
    s.set_actor_label(f"Ash_Test_Schild_Raum_{n}")
    s.set_folder_path("Testgelaende/Schilder")
    s.tags = [unreal.Name(MARK)]
print(f"{TAG} Raum-Schilder: {len(ROOMS)}")

# --- Bau-Rampe 15° im Bau-Raum (Platte mit IsLandscape, ESRPG baut nur auf Landschaft) ---
length, width, thick = 1200.0, 800.0, 40.0
rise = length * 0.2588                       # sin 15°
box("Ash_Test_Bau_Rampe", "Testgelaende", 5600, 2600, rise / 2, length, width, thick, unreal.Rotator(roll=0, pitch=15, yaw=0), True)

# --- Umzüge ---
for label, (x, y, z) in MOVES.items():
    actors[label].set_actor_location(unreal.Vector(x, y, z), False, False)
for name, (x, y) in zip(CHESTS, CHEST_POS):
    ch, sg = actors[f"Ash_Test_Kiste_{name}"], actors[f"Ash_Test_Schild_Kiste_{name}"]
    off = sg.get_actor_location() - ch.get_actor_location()
    ch.set_actor_location(unreal.Vector(x, y, 0), False, False)
    sg.set_actor_location(unreal.Vector(x + off.x, y + off.y, off.z), False, False)
print(f"{TAG} umgezogen: {len(MOVES)} Paket-6-Teile, {len(CHESTS)} Kisten mit Schildern")

# --- Navigation über die ganze Landschaft + Becken ---
nav = actors["Ash_Test_Navigation"]
o, e = nav.get_actor_bounds(False)
want_c, want_e = unreal.Vector(1750, 0, -25), unreal.Vector(5150, 4000, 500)
sc = nav.get_actor_scale3d()
nav.set_actor_scale3d(unreal.Vector(sc.x * want_e.x / e.x, sc.y * want_e.y / e.y, sc.z * want_e.z / e.z))
nav.set_actor_location(want_c, False, False)
print(f"{TAG} Navigation: {nav.get_actor_bounds(False)[1]}")
print(f"{TAG} gespeichert: {les.save_current_level()}")
