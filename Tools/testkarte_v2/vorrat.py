# Testkarte V2 (Kapitel 16, 29.10., Regel „Testkarte mitziehen“): Vorrat im Hof „essen“ links neben dem Bienenkorb (lokal 9/−11),
# Vorderseite (−y des Modells) zum Tor im Norden. Daneben eine Kiste (Beute Ash_V2_Vorrat: Bau-Gegenstand, Holz, Fasern, Stroh, dazu
# Beeren und Steinpilze zum Vergleich: im Vorrat verderben sie viermal langsamer), Schild und Prüfpunkt davor. Hilfen aus neues.py.
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Essen/Vorrat). Bricht ab bei Play, wenn nicht V2 offen ist
# oder wenn fremde Akteure im Platz des Regals stehen.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/vorrat.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Essen/Vorrat"
REGAL = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshLarder")

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    v = vorn("essen")                          # Tor im Norden: v = −1, vorn = −y
    ort = welt("essen", 9, -11)
    im_weg = [a.get_actor_label() for a in eas.get_all_level_actors()
              if not isinstance(a, (unreal.Landscape, unreal.LandscapeStreamingProxy)) and str(a.get_folder_path()).startswith("V2")
              and abs(a.get_actor_location().x - ort.x) < 150 and abs(a.get_actor_location().y - ort.y) < 120]
    if im_weg:
        log(f"FAILED Platz belegt: {im_weg}")
    else:
        blick = R["essen"]["dreh"] + (180 if v > 0 else 0)   # Vorderseite des Modells zeigt in −y, gedreht zum Tor
        r = setzen(eas.spawn_actor_from_class(REGAL, ort, unreal.Rotator(0, 0, blick)), "V2_Vorrat", ORDNER)
        r.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), row_name="Ash_Larder"))   # sonst „Kühlschrank“
        k = eas.spawn_actor_from_class(KISTE, welt("essen", 5.5, -11), unreal.Rotator(0, 0, blick))
        k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Vorrat"))
        setzen(k, "V2_Kiste_Vorrat", ORDNER)
        schild("essen", 5.5, -13, 200, "Vorrat", "V2_Schild_Vorrat", ORDNER, 45)
        p = welt("essen", 9, -14); p.z = 60
        setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_essen_Vorrat_P", ORDNER)
        ok = les.save_current_level()
        log(f"{'PASSED' if ok else 'FAILED'} Vorrat, Kiste, Schild, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
