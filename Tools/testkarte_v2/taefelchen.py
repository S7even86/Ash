# Testkarte V2 (S7even 29.10. „Auf Täfelchen setzen“): Die schwebenden Test-Beschriftungen aus der alten Karte (TextRenderActor in
# V2/Umzug/…) kommen auf kleine Holztäfelchen am Boden. Jede Schrift rückt 0,6 m nach vorn (in Leserichtung, weg vom Gegenstand,
# den sie benennt), steht aufrecht 0,55 m über dem Boden auf einer dunklen Tafel mit kurzem Pfahl; zu große Schrift wird auf 9 cm
# verkleinert. Bewegt nur einmal (Merkmal AshTaefelchen am Text); ein neuer Lauf baut nur die Tafeln neu (Ordner wie der Text).
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/taefelchen.py   → Log ASH-NEU
import unreal, math
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
MGE = "/Game/Vendor/MedievalGameEnvironment/"
PFAHL = unreal.load_asset(MGE + "Megascans/3D_Assets/WoodenPost/SM_WoodenPost")
TAFEL_HOLZ = unreal.load_asset("/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Materials/Wood/MI_Wood_DarkBrown")
WUERFEL = unreal.load_asset("/Engine/BasicShapes/Cube")
MERK = unreal.Name("AshTaefelchen")
VOR, HOEHE, GROESSE = 60, 55, 9.0      # cm nach vorn, cm Schriftmitte über Boden, größte Schriftgröße

def boden(w, x, y, z0):
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, z0 + 300), unreal.Vector(x, y, z0 - 600),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z if hit and hit.to_tuple()[0] else 0.0   # 4 = Location

def teil(mesh, ort, gier, skala, label, ordner, mat=None):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, ort, unreal.Rotator(0, 0, gier))
    c = a.static_mesh_component; c.set_static_mesh(mesh); a.set_actor_scale3d(skala)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    if mat:
        for i in range(c.get_num_materials()): c.set_material(i, mat)
    a.set_actor_label(label); a.set_folder_path(ordner)

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
elif True: log("FAILED gesperrt: Seit S7evens Umbau (d954e1166) sind Tafeln von Hand gesetzt, gelöscht und ergänzt; ein Lauf baute alle neu und holte gelöschte zurück")
else:
    alt = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("V2_Taefelchen_")]
    for a in alt: eas.destroy_actor(a)
    texte = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.TextRenderActor) and str(a.get_folder_path()).startswith("V2/Umzug/")]
    neu_bewegt, leer = 0, []
    for i, a in enumerate(texte):
        t = a.text_render; text = str(t.get_editor_property("text")).strip()
        if not text: leer.append(a.get_actor_label()); continue
        gier = a.get_actor_rotation().yaw; d = math.radians(gier); fx, fy = math.cos(d), math.sin(d)
        p = a.get_actor_location()
        if MERK not in a.tags:
            x, y = p.x + fx * VOR, p.y + fy * VOR
            a.set_actor_location_and_rotation(unreal.Vector(x, y, boden(w, x, y, p.z) + HOEHE), unreal.Rotator(0, 0, gier), False, False)
            if t.get_editor_property("world_size") > GROESSE: t.set_editor_property("world_size", GROESSE)
            t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            t.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            a.tags = list(a.tags) + [MERK]; neu_bewegt += 1
        p = a.get_actor_location(); gr = t.get_editor_property("world_size")
        zeilen = text.replace("<br>", "\n").split("\n")
        breite = max(25, max(len(z) for z in zeilen) * gr * 0.62 + 10); hoehe = len(zeilen) * gr * 1.15 + 6
        ordner, label = str(a.get_folder_path()), f"V2_Taefelchen_{i + 1:03d}"
        teil(WUERFEL, unreal.Vector(p.x - fx * 2.2, p.y - fy * 2.2, p.z), gier, unreal.Vector(0.03, breite / 100, hoehe / 100),
             f"{label}_Tafel", ordner, TAFEL_HOLZ)
        pb = PFAHL.get_bounding_box(); unten = p.z - HOEHE; sz = (HOEHE - hoehe / 2 + 2) / (pb.max.z - pb.min.z)
        teil(PFAHL, unreal.Vector(p.x - fx * 5.5, p.y - fy * 5.5, unten - pb.min.z * sz), gier, unreal.Vector(0.55, 0.55, sz), f"{label}_Pfahl", ordner)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Täfelchen: {len(texte) - len(leer)} Schriften auf Tafeln, davon {neu_bewegt} neu versetzt; leer {leer}; {len(alt)} alte Tafelteile ersetzt; gespeichert={ok}")
