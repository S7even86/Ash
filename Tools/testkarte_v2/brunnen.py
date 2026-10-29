# Testkarte V2 (Kapitel 16, 29.10., Regel „Testkarte mitziehen“): baubarer Brunnen im Wasser-Hof (runder Hof um den Badeteich).
# BP_AshWell am trockenen Ostrand (lokal 20/0; 29.10.: lokal 0/−16 lag im Badeteich – Boden per Linie gemessen, Hof mit Testmap V2 abgesprochen), Kiste (Beute Ash_V2_Brunnen:
# Brunnen, Baustoffe, leerer Trinkschlauch, Tonkrug, 2 leere Krüge), Schild und Prüfpunkt. Hilfen aus neues.py. Ersetzt beim
# erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Wasser/Brunnen). Speichert nur die Karte.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/brunnen.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Wasser/Brunnen"
GESTELL = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshWell")

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    v = vorn("wasser")
    ort = welt("wasser", 20, 0)
    nah = [a.get_actor_label() for a in eas.get_all_level_actors() if (a.get_actor_location() - ort).length() < 300 and not a.get_actor_label().startswith("Landscape")]
    if nah: log(f"Hinweis: in 3 m Umkreis stehen {nah[:8]}")
    b = setzen(eas.spawn_actor_from_class(GESTELL, ort, unreal.Rotator(0, 0, 0)), "V2_Brunnen", ORDNER)
    b.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), row_name="Ash_Well"))   # sonst Name der Vorlage („Mörser“)
    k = eas.spawn_actor_from_class(KISTE, welt("wasser", 18, 4), unreal.Rotator(0, 0, R["wasser"].get("dreh", 0) + (0 if v > 0 else 180)))
    k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Brunnen"))
    setzen(k, "V2_Kiste_Brunnen", ORDNER)
    schild("wasser", 20, 0, 320, "Brunnen", "V2_Schild_Brunnen", ORDNER, 45)
    p = welt("wasser", 17, -2); p.z = 60
    setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_wasser_Brunnen_P", ORDNER)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Brunnen, Kiste, Schild, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
