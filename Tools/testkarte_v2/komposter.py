# Testkarte V2 (Kapitel 16, 30.10., Regel „Testkarte mitziehen“): Komposter (BP_AshCompostBin, Lattenkasten; voll mit Erdhügel, solange
# Zutaten oder Dünger im Fach liegen) im Hof „essen“ bei den Feldern: erster von fünf Plätzen, an dem eine Linie Erde trifft und 1,5 m nichts
# steht. Kiste (Beute Ash_V2_Kompost: Komposter, 20 Fasern, 6 verdorbenes Fleisch), Schild und Prüfpunkt. Hilfen aus neues.py. Ersetzt
# beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Essen/Kompost). Speichert nur die Karte.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/komposter.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Essen/Kompost"
KOMPOST = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Systems/Farming/BP_AshCompostBin")

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    v = vorn("essen")
    platz = None
    for lx, ly in ((3, -11), (-3, -11), (14, -6), (-9, -11), (3, -5)):           # erster Platz mit Erde darunter und 1,5 m frei
        ort = welt("essen", lx, ly)
        treffer = unreal.SystemLibrary.line_trace_single(w, ort + unreal.Vector(0, 0, 3000), ort - unreal.Vector(0, 0, 3000),
                                                         unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        boden = treffer.to_tuple()[9] if treffer else None                   # getroffener Akteur
        nah = [a.get_actor_label() for a in eas.get_all_level_actors() if str(a.get_folder_path()).startswith("V2") and (a.get_actor_location() - ort).length() < 150]
        log(f"Platz {lx}/{ly}: Boden {boden.get_class().get_name() if boden else None}, in 1,5 m {nah[:5]}")
        if boden is not None and "Landscape" in boden.get_class().get_name() and not nah:
            platz = (lx, ly)
            break
    if platz is None:
        log("FAILED kein freier Platz mit Erde gefunden")
    else:
        lx, ly = platz
        ort.z = treffer.to_tuple()[4].z                                      # Auftreffpunkt
        s = setzen(eas.spawn_actor_from_class(KOMPOST, ort, unreal.Rotator(0, 0, R["essen"].get("dreh", 0))), "V2_Komposter", ORDNER)
        s.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), row_name="Building_CompostBin"))
        k = eas.spawn_actor_from_class(KISTE, welt("essen", lx, ly + 2.5 * (-v)), unreal.Rotator(0, 0, R["essen"].get("dreh", 0) + (180 if v > 0 else 0)))
        k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Kompost"))
        setzen(k, "V2_Kiste_Kompost", ORDNER)                     # Kiste fest auf dem Uferstreifen (29.10.: lx−3 lag im Teich)
        schild("essen", lx + 1.5, ly, 200, "Komposter", "V2_Schild_Kompost", ORDNER, 45)
        p = welt("essen", lx, ly + 2.5 * v); p.z = 60
        setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_essen_Kompost_P", ORDNER)
        ok = les.save_current_level()
        log(f"{'PASSED' if ok else 'FAILED'} Komposter, Kiste, Schild, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
