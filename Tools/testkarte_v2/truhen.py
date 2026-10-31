# Testkarte V2 (Kapitel 16, 31.10., Regel „Testkarte mitziehen“): die drei Truhen (klein, mittel, groß) nebeneinander im Hof „bauen“, Vorderseite (+y) zum Tor.
# Daneben eine Kiste (Beute Ash_V2_Truhen: alle drei Truhen und ihre Zutaten), je Truhe ein Schild, davor ein Prüfpunkt. Erste freie Reihe aus REIHEN; sonst Abbruch.
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Bauen/Truhen). Speichert nur, wenn die Karte vorher keine fremden ungespeicherten Änderungen hatte.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/truhen.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Bauen/Truhen"
DT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
TRUHEN = [("BP_AshChest", "Building_Chest", "Kleine Truhe", "Klein", -5), ("BP_AshChestMedium", "Ash_ChestMedium", "Truhe", "Mittel", 0), ("BP_AshStorageChest", "Building_StorageChest", "Große Truhe", "Gross", 5.5)]
REIHEN = [(10, 12), (10, -12), (0, 12), (0, -12), (12, 6), (12, -6)]             # Mitte der Reihe, lokal in Metern

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    schon_offen = bool(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    frei = None
    for mx, my in REIHEN:
        im_weg = []
        for lx in (-5, 0, 5.5, 9.5):
            o = welt("bauen", mx + lx, my)
            im_weg += [a.get_actor_label() for a in eas.get_all_level_actors() if str(a.get_folder_path()).startswith("V2") and abs(a.get_actor_location().x - o.x) < 220 and abs(a.get_actor_location().y - o.y) < 220]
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
        for bp, zeile, name, kurz, lx in TRUHEN:
            a = setzen(eas.spawn_actor_from_class(unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/" + bp), boden(welt("bauen", mx + lx, my)), unreal.Rotator(0, 0, blick)), "V2_Truhe_" + kurz, ORDNER)
            a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=DT, row_name=zeile))
            schild("bauen", mx + lx, my, 190, name, "V2_Schild_Truhe_" + kurz, ORDNER, 40)
        k = eas.spawn_actor_from_class(KISTE, boden(welt("bauen", mx + 9.5, my)), unreal.Rotator(0, 0, blick))
        k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Truhen"))
        setzen(k, "V2_Kiste_Truhen", ORDNER)
        schild("bauen", mx + 9.5, my, 160, "Truhen und Zutaten", "V2_Schild_Kiste_Truhen", ORDNER, 30)
        p = welt("bauen", mx, my + 4 * vorn("bauen")); p.z = 60
        setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_bauen_Truhen_P", ORDNER)
        ok = False if schon_offen else les.save_current_level()
        log(f"PASSED Reihe {frei}: drei Truhen, Kiste, Schilder, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}; fremde Änderungen vorher offen={schon_offen}")
