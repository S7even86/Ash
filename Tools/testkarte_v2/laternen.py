# Testkarte V2 (S7even 29.10., „Karte schöner“, Punkt 6 „Abendlicht“): Laternen an den gepflasterten Hauptstraßen und an den
# vier Eingängen des Marktplatzes. Je Laterne ein Holzpfahl (2,9 m, Medieval Game Environment SM_WoodenPost), oben der Wandarm mit
# Halter (MGE SM_LanternPost, nur Holzarm), am Armende hängt die Laterne (MGE SM_ManMade_Lantern_01) mit warmem Punktlicht ohne Schatten.
# Die Karte hat echten Tag und Nacht (Wettermanager + Ultra Dynamic Sky), darum keine feste Abendzeit.
# Ein/Aus nach Tageszeit: an jedem Licht der UDS-Baustein Light_Day-Night_Toggle (Light On At Night, schaltet in der Dämmerung).
# Teile, die ein fremdes Teil berühren würden, werden übersprungen (Prüfung wie hofleben.py). Ersetzt beim erneuten Lauf nur seine
# eigenen Teile (Ordner V2/Neu/Laternen).
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/laternen.py   → Log ASH-NEU
import unreal, math
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
hsrc = open("G:/Game/Tools/testkarte_v2/hofleben.py", encoding="utf-8").read()
ORDNER = "Laternen"
exec(hsrc[hsrc.index("def fremde_kaesten"):hsrc.index("def setze")].replace('"V2/Neu/" + ORDNER', '"V2/Neu/Laternen"'))
MGE = "/Game/Vendor/MedievalGameEnvironment/"
PFAHL = unreal.load_asset(MGE + "Megascans/3D_Assets/WoodenPost/SM_WoodenPost")
ARM = unreal.load_asset(MGE + "Meshes/Houses/MODULAR_ASSETS/SM_LanternPost")   # Holzarm entlang −y (1 m), ohne Laterne
LAMPE = unreal.load_asset(MGE + "Meshes/Lantern/SM_ManMade_Lantern_01")          # hängt vom Drehpunkt 47 cm nach unten
HOEHE = 290            # cm, Oberkante Pfahl
SPITZE = (-96, -2)     # cm im Arm: (y, z) Aufhängepunkt am Armende
SCHALTER = unreal.load_asset("/Game/UltraDynamicSky/Blueprints/Utilities/Light_Day-Night_Toggle").generated_class()
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
n, weg = 0, []

def laterne(x, y, gier, name, kaesten):
    """Pfahl bei (x, y) m; der Arm zeigt nach gier (lokal −y gedreht)."""
    global n
    pb = PFAHL.get_bounding_box(); sz = HOEHE / (pb.max.z - pb.min.z)
    d = math.radians(gier)
    for schub in (0, 2.5, -2.5, 5, -5):     # belegt: entlang der Straße ausweichen
        px, py = x + schub * math.cos(d), y + schub * math.sin(d)
        p = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(px * 100, py * 100, -pb.min.z * sz), unreal.Rotator(0, 0, gier))
        p.static_mesh_component.set_static_mesh(PFAHL); p.set_actor_scale3d(unreal.Vector(1.4, 1.4, sz))
        if frei(p, kaesten): break
        eas.destroy_actor(p)
    else:
        weg.append(name); return
    x, y = px, py
    setzen(p, f"V2_Laterne_{name}_Pfahl", ORDNER)
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x * 100, y * 100, HOEHE - 8), unreal.Rotator(0, 0, gier))
    a.static_mesh_component.set_static_mesh(ARM); setzen(a, f"V2_Laterne_{name}_Arm", ORDNER)
    ort = unreal.Vector(x * 100 - SPITZE[0] * math.sin(d), y * 100 + SPITZE[0] * math.cos(d), HOEHE - 8 + SPITZE[1])
    h = eas.spawn_actor_from_class(unreal.StaticMeshActor, ort, unreal.Rotator(0, 0, gier))
    h.static_mesh_component.set_static_mesh(LAMPE); setzen(h, f"V2_Laterne_{name}_Lampe", ORDNER)
    ort.z -= 25
    l = eas.spawn_actor_from_class(unreal.PointLight, ort, unreal.Rotator(0, 0, 0))
    c = l.point_light_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_intensity(30); c.set_attenuation_radius(1300); c.set_cast_shadows(False)
    c.set_light_color(unreal.LinearColor(1.0, 0.62, 0.32, 1.0)); c.set_editor_property("source_radius", 12)
    wurzel = SDS.k2_gather_subobject_data_for_instance(l)[0]
    _, fehler = SDS.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel, new_class=SCHALTER))
    if str(fehler): log(f"Schalter fehlt an {name}: {fehler}")
    setzen(l, f"V2_Laterne_{name}_Licht", ORDNER); n += 1

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    kaesten = fremde_kaesten()
    # Hauptstraßen (Pflaster 10 m breit, Hofzäune bei ±8 m): Pfahl bei ±5,6 m, alle 20 m die Seite wechseln, Arm zur Straßenmitte
    for i, s in enumerate((24, 44, 64, 84, 104)):
        q = 1 if i % 2 == 0 else -1
        laterne(s, 5.6 * q, 0 if q > 0 else 180, f"Ost_{s}", kaesten)
        laterne(-s, -5.6 * q, 0 if q < 0 else 180, f"West_{s}", kaesten)
        laterne(5.6 * q, s, -90 if q > 0 else 90, f"Sued_{s}", kaesten)
        laterne(-5.6 * q, -s, -90 if q < 0 else 90, f"Nord_{s}", kaesten)
    # Marktplatz: an jedem Straßeneingang eine (Stände liegen bei ±10,6 m)
    for name, x, y, g in (("Markt_S", 5.6, 15.5, -90), ("Markt_N", -5.6, -15.5, 90), ("Markt_O", 15.5, -5.6, 180), ("Markt_W", -15.5, 5.6, 0)):
        laterne(x, y, g, name, kaesten)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Laternen: {n} gesetzt, {len(weg)} übersprungen {weg}; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
