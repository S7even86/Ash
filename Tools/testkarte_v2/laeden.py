# Testkarte V2 (Regel „Testkarte mitziehen“, 01.11.): im Hof „bauen“ je Stufe eine fertige Fensterwand mit Laden auf einem Fundament (Stroh-Fenster, Holz-Laden, Stein-Bogenläden, Stein-Fenster),
# dazu die große Holz-Fensterwand mit beiden Läden. Läden gehen mit E auf und zu. Schild je Wand, ein Prüfpunkt V2_bauen_Laeden_P. Die Ställe V2_Zucht_<Art> erben die Änderung selbst.
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Bauen/Laeden). Speichert nur, wenn die Karte vorher keine fremden ungespeicherten Änderungen hatte.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/laeden.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
ORDNER = "Bauen/Laeden"
DT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
ABSTAND = 5.0   # Meter zwischen den Wänden; ein Fundament ist 3 m breit
# Wand, Stufe der Wand, [(Laden, Stufe, Andockpunkt der Wand)], Schild
WAENDE = [("wallwindow", "Prim", [("window", "Prim", "WindowSocket")], "Stroh: Fenster"),
          ("wallwindow", "Holz", [("windowl", "Holz", "AshShutterLSocket")], "Holz: Laden"),
          ("wallwindowlarge", "Holz", [("windowl", "Holz", "AshShutterLSocket"), ("windowr", "Holz", "AshShutterRSocket")], "Holz groß: zwei Läden"),
          ("wallwindowarc", "Stein", [("windowlarc", "Stein", "AshShutterLSocket"), ("windowrarc", "Stein", "AshShutterRSocket")], "Stein: Bogenläden"),
          ("wallwindow", "Stein", [("window", "Stein", "WindowSocket")], "Stein: Fenster")]
REIHEN = [(10, -2), (0, -2), (-10, -2), (10, 4), (0, 4), (-10, 4)]             # Mitte der Reihe, lokal in Metern


def teil(form, stufe, tf, label, ziel=None):
    a = eas.spawn_actor_from_class(unreal.EditorAssetLibrary.load_blueprint_class(klasse(form)), tf.translation, tf.rotation.rotator())
    a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=DT, row_name=bauzeile(form, stufe)))
    if ziel:   # wie gebaut: hängt sich beim Start an sein Halteteil (ESRPG ManualBuildTarget)
        a.set_editor_property("ManualBuildTarget", ziel)
    return setzen(a, label, ORDNER)


def punkt(a, name):   # Weltlage eines Andockpunkts über seinen Namen (WindowSocket) oder Merker (WallSocket1.., AshShutterLSocket1), erster Treffer. Nicht startswith: WallSockets ist die Sammelkomponente am Ursprung
    return next(c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name() == name or name in [str(t) for t in c.component_tags]).get_world_transform()


w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    schon_offen = bool(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    versatz = [(i - (len(WAENDE) - 1) / 2) * ABSTAND for i in range(len(WAENDE))]
    frei = None
    for mx, my in REIHEN:
        im_weg = []
        for lx in versatz:
            o = welt("bauen", mx + lx, my)
            im_weg += [a.get_actor_label() for a in eas.get_all_level_actors() if str(a.get_folder_path()).startswith("V2") and abs(a.get_actor_location().x - o.x) < 300 and abs(a.get_actor_location().y - o.y) < 300]
        log(f"Reihe {mx}/{my}: im Weg {im_weg[:6]}")
        if not im_weg:
            frei = (mx, my)
            break
    if not frei:
        log("FAILED keine freie Reihe")
    else:
        mx, my = frei
        def boden(o):
            t = unreal.SystemLibrary.line_trace_single(w, o + unreal.Vector(0, 0, 3000), o - unreal.Vector(0, 0, 3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
            o.z = t.to_tuple()[4].z if t else 0
            return o
        blick = R["bauen"].get("dreh", 0) + (0 if vorn("bauen") > 0 else 180)
        n = 0
        for lx, (wand, stufe, laeden, text) in zip(versatz, WAENDE):
            f_ort = boden(welt("bauen", mx + lx, my))
            fu = teil("foundation", "Holz", unreal.Transform(location=f_ort, rotation=unreal.Rotator(0, 0, blick)), f"V2_Laden_Fundament_{n}")
            wa = teil(wand, stufe, punkt(fu, "WallSocket"), f"V2_Laden_Wand_{n}", fu)
            for j, (la, st_, dock) in enumerate(laeden):
                teil(la, st_, punkt(wa, dock), f"V2_Laden_{n}_{j}", wa)
            schild("bauen", mx + lx, my, f_ort.z + 340, text, f"V2_Schild_Laden_{n}", ORDNER, 30)
            n += 1
        p = welt("bauen", mx, my + 4 * vorn("bauen")); p.z = f_ort.z + 60
        setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_bauen_Laeden_P", ORDNER)
        ok = False if schon_offen else les.save_current_level()
        log(f"PASSED Reihe {frei}: {n} Fensterwände mit Läden, Schilder, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}; fremde Änderungen vorher offen={schon_offen}")
