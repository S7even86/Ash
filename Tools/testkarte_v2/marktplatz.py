# Testkarte V2 (S7even 29.10.: „überlege, wie du die Karte optisch noch etwas schöner anpassen kannst“ → Punkt 1 „Marktplatz beleben“).
# Mitte: Brunnen aus Medieval Game Environment (Steinsockel, Gerüst, Schindeldach, Kurbel, Eimer; am 29.10. so zusammengesetzt und
# geprüft, 1,25-fach), zwei Bänke links und rechts davon. Vier Marktstände (Stoffdach abwechselnd hell/rot, Modular Medieval Town) mit
# Tisch, Fässern, Kiste und an einem Stand Heuballen, als Windrad am Rand der Straßen: Die Hofecken liegen bei ±8 m, frei ist nur der
# Platz über den Straßen (je 10 m) und der 3-m-Streifen bis zum Hofzaun – jeder Stand steht in diesem Streifen und ragt 1,4 m in die
# Straße (0,55 m Luft zum Zaun). Die Startpunkte (0, ±4) bleiben frei.
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Marktplatz). Bricht ab bei Play oder wenn nicht V2 offen ist.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/marktplatz.py   → Log ASH-NEU
import unreal, math
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Marktplatz"
MGE, WI = "/Game/Vendor/MedievalGameEnvironment/", "/Game/Vendor/Modular_MedievalTown_WI/Meshes/Props/"
BRUNNEN = [(MGE + "Meshes/SM_WellBase", -70), (MGE + "Meshes/Well/SM_MainWell", 0), (MGE + "Meshes/Well/SM_WellShingles", 0),
           (MGE + "Megascans/3D_Assets/OldWellCrank/SM_OldWellCrank", 105), (MGE + "Meshes/Well/SM_WellDetailPieces", 0)]
DACH = [WI + "SM_Canopy_2", WI + "SM_Canopy_3"]
TISCH, BANK = WI + "SM_Table_1", WI + "SM_Bench"
FASS = [MGE + "Megascans/3D_Assets/WoodenBarrelA/SM_WoodenBarrelA", MGE + "Megascans/3D_Assets/WoodenBarrelB/SM_WoodenBarrelB",
        MGE + "Megascans/3D_Assets/BarrelOnStand/SM_BarrelOnStand"]
KISTE_M = "/Game/Vendor/FantasyInterior01/Meshes/SM_Crate_01"
HEU = "/Game/Vendor/Windmills/Meshes/SM_HayBale01"
n = 0

def teil(pfad, x, y, z, gier, label, skala=1.0):
    """Modell mit der Mitte seines Umrisses bei (x, y) m und Unterkante bei z cm (Brunnenteile: Drehpunkt + z)."""
    global n
    m = unreal.load_asset(pfad)
    if not m: raise RuntimeError(f"Modell fehlt: {pfad}")
    b = m.get_bounding_box(); cx, cy = (b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2
    d = math.radians(gier)
    ort = unreal.Vector(x * 100 - skala * (cx * math.cos(d) - cy * math.sin(d)), y * 100 - skala * (cx * math.sin(d) + cy * math.cos(d)), z - skala * b.min.z)
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, ort, unreal.Rotator(roll=0, pitch=0, yaw=gier))
    a.static_mesh_component.set_static_mesh(m); a.set_actor_scale3d(unreal.Vector(skala, skala, skala))
    setzen(a, f"V2_Markt_{label}", ORDNER); n += 1
    return a

def finde(name, wurzel):
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    f = [d for d in ar.get_assets_by_path(wurzel, recursive=True) if str(d.asset_name) == name and str(d.asset_class_path.asset_name) == "StaticMesh"]
    return str(f[0].package_name) if f else None

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    KISTE_M = finde("SM_Crate_01", "/Game/Vendor/FantasyInterior01") or KISTE_M
    HEU = finde("SM_HayBale01", "/Game/Vendor/Windmills") or HEU
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    # Brunnen: Teile teilen sich den Drehpunkt (z = Verschiebung in cm), darum ohne Umriss-Mitte setzen
    for pfad, dz in BRUNNEN:
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, dz * 1.25), unreal.Rotator(roll=0, pitch=0, yaw=0))
        a.static_mesh_component.set_static_mesh(unreal.load_asset(pfad)); a.set_actor_scale3d(unreal.Vector(1.25, 1.25, 1.25))
        setzen(a, f"V2_Markt_Brunnen_{pfad.split('/')[-1]}", ORDNER); n += 1
    teil(BANK, -3.4, 0, 0, 90, "Bank_West")
    teil(BANK, 3.4, 0, 0, -90, "Bank_Ost")
    # Stand: Mitte (x, y), Längsachse gier; Beiwerk in Stand-Koordinaten (längs, quer; quer + = zum Hofzaun)
    STAENDE = [(10.6, 5.55, 0, 1), (-10.6, -5.55, 180, 1), (-5.55, 10.6, 90, -1), (5.55, -10.6, -90, -1)]   # 0,55 m Luft zum Hofzaun
    def lokal(cx, cy, g, a, c):
        d = math.radians(g); return cx + a * math.cos(d) - c * math.sin(d), cy + a * math.sin(d) + c * math.cos(d)
    for i, (cx, cy, g, q) in enumerate(STAENDE):
        teil(DACH[i % 2], cx, cy, 0, g, f"Stand_{i + 1}")
        teil(TISCH, cx, cy, 0, g + 90, f"Stand_{i + 1}_Tisch")
        for j, (a, c, art) in enumerate(((3.3, 0.9, 0), (3.6, -0.1, 1 if i % 2 else 2))):
            x, y = lokal(cx, cy, g, a * q, c * q); teil(FASS[art], x, y, 0, 25 * i + 40 * j, f"Stand_{i + 1}_Fass{j + 1}")
        x, y = lokal(cx, cy, g, -3.3 * q, 0.7 * q); teil(KISTE_M, x, y, 0, 20 + 30 * i, f"Stand_{i + 1}_Kiste")
    for j, (a, c, dreh) in enumerate(((-3.4, -0.4, 70), (-3.9, 0.9, 20))):
        x, y = lokal(*STAENDE[1][:3], a, c); teil(HEU, x, y, 0, dreh, f"Heu_{j + 1}", 0.5)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Marktplatz: {n} Teile (Brunnen, 2 Bänke, 4 Stände mit Tisch, Fässern, Kiste, Heu); {len(alt)} alte ersetzt; gespeichert={ok}")
