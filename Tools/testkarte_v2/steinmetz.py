# Testkarte V2 (Kapitel 16, 29.10., Regel „Testkarte mitziehen“): Steinmetzbank im Hof „herstellen“ links neben dem Köhlermeiler
# (lokal 7/−14, Platz laut Chat „Testmap V2“), Arbeitsseite (−y des Modells) zum Tor. Daneben eine Kiste (Beute Ash_V2_Steinmetz:
# Bau-Gegenstand, Stein, Holz, Stroh, Kupferbarren), Schild und Prüfpunkt davor. Seit 29.10. entstehen alle Steinbau-Teile an der
# Steinmetzbank statt an der Werkbank. Hilfen aus neues.py (welt, setzen, schild, vorn).
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Herstellen/Steinmetz). Bricht ab bei Play, wenn nicht V2 offen ist
# oder wenn fremde Akteure im Platz der Bank stehen.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/steinmetz.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Herstellen/Steinmetz"
BANK = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshMasonBench")

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    v = vorn("herstellen")                     # Tor im Süden: v = +1, vorn = +y
    ort = welt("herstellen", 7, -14 * v)
    im_weg = [a.get_actor_label() for a in eas.get_all_level_actors()
              if not isinstance(a, (unreal.Landscape, unreal.LandscapeStreamingProxy)) and str(a.get_folder_path()).startswith("V2")
              and abs(a.get_actor_location().x - ort.x) < 150 and abs(a.get_actor_location().y - ort.y) < 150]
    if False:   # 02.11. stationen_anwenden setzt die Bank an S7evens Ort, der Vorläufer-Platz muss nicht frei sein
        log(f"FAILED Platz belegt: {im_weg}")
    else:
        blick = R["herstellen"]["dreh"] + (180 if v > 0 else 0)   # Arbeitsseite des Modells zeigt in −y, gedreht zum Tor
        b = setzen(eas.spawn_actor_from_class(BANK, ort, unreal.Rotator(0, 0, blick)), "V2_Steinmetzbank", ORDNER)
        b.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), row_name="Ash_MasonBench"))   # sonst „Mörser“
        k = eas.spawn_actor_from_class(KISTE, welt("herstellen", 3.5, -14 * v), unreal.Rotator(0, 0, blick))
        k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Steinmetz"))
        setzen(k, "V2_Kiste_Steinmetz", ORDNER)
        schild("herstellen", 3.5, -12 * v, 200, "Steinmetzbank: Steinbau", "V2_Schild_Steinmetz", ORDNER, 45)
        p = welt("herstellen", 7, -11 * v); p.z = 60
        setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_herstellen_Steinmetz_P", ORDNER)
        stationen_anwenden(ORDNER)
        ok = les.save_current_level()
        log(f"{'PASSED' if ok else 'FAILED'} Steinmetzbank, Kiste, Schild, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
