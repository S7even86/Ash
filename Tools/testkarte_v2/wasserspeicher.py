# Testkarte V2 (Kapitel 16, 29.10., Regel „Testkarte mitziehen“): Wasserspeicher (BP_AshWaterStorage, Regenfänger mit offenem Fass) im
# Wasser-Hof nahe dem Brunnen: erster von fünf Plätzen, an dem eine Linie Erde (Landschaft) trifft und 1,5 m nichts steht; sonst Abbruch (der Brunnen lag auf lokal 0/−16 schon einmal im Badeteich). Kiste (Beute Ash_V2_Wasserspeicher: Wasserspeicher,
# Holz, Leder, Trinkschlauch, Tonkrug), Schild und Prüfpunkt. Hilfen aus neues.py. Ersetzt beim erneuten Lauf nur seine eigenen Teile
# (Ordner V2/Neu/Wasser/Wasserspeicher). Speichert nur die Karte.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/wasserspeicher.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Wasser/Wasserspeicher"
SPEICHER = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshWaterStorage")

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    v = vorn("wasser")
    platz = None
    for lx, ly in ((17, -11), (16, 8), (14, -14), (12, 12), (18, -6)):           # erster Platz mit Erde darunter und 1,5 m frei
        ort = welt("wasser", lx, ly)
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
        s = setzen(eas.spawn_actor_from_class(SPEICHER, ort, unreal.Rotator(0, 0, R["wasser"].get("dreh", 0) + (0 if v > 0 else 180))), "V2_Wasserspeicher", ORDNER)
        s.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), row_name="Building_WaterStorage"))
        k = eas.spawn_actor_from_class(KISTE, welt("wasser", 18.5, -7.5), unreal.Rotator(0, 0, R["wasser"].get("dreh", 0) + (0 if v > 0 else 180)))
        k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Wasserspeicher"))
        setzen(k, "V2_Kiste_Wasserspeicher", ORDNER)                     # Kiste fest auf dem Uferstreifen (29.10.: lx−3 lag im Teich)
        schild("wasser", lx, ly, 320, "Wasserspeicher", "V2_Schild_Wasserspeicher", ORDNER, 45)
        p = welt("wasser", lx - 2, ly + 2); p.z = 60
        setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_wasser_Wasserspeicher_P", ORDNER)
        ok = les.save_current_level()
        log(f"{'PASSED' if ok else 'FAILED'} Wasserspeicher, Kiste, Schild, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
