# Testkarte V2 (Kapitel 16, 31.10., Regel „Testkarte mitziehen“): Kleiderpuppe BP_AshMannequin im Hof „kleidung“: eine leere zum Anziehen, eine fertig mit dem Woll-Set
# (Vorgabe aus Beute Ash_V2_Kleidung_Wool). Kiste (Beute Ash_V2_Puppe: Puppe und Zutaten), Schild, Prüfpunkt. Erste freie Reihe aus REIHEN; sonst Abbruch.
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Kleidung/Puppe). Speichert nur, wenn die Karte vorher keine fremden ungespeicherten Änderungen hatte.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/kleiderpuppe.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Kleidung/Puppe"
DT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
PUPPE = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshMannequin")
REIHEN = [(-5, -9), (5, -9), (-5, -14), (5, -14), (-5, 14), (5, 14)]

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    schon_offen = bool(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    frei = REIHEN[0]   # 02.11. Der Endort kommt aus stationen.json, die Suche nach einer freien Reihe entfällt
    for mx, my in []:
        im_weg = []
        for lx in (-2, 2, 5):
            o = welt("kleidung", mx + lx, my)
            im_weg += [a.get_actor_label() for a in eas.get_all_level_actors() if str(a.get_folder_path()).startswith("V2") and abs(a.get_actor_location().x - o.x) < 180 and abs(a.get_actor_location().y - o.y) < 180]
        log(f"Reihe {mx}/{my}: im Weg {im_weg[:6]}")
        if not im_weg:
            frei = (mx, my)
            break
    if not frei:
        log("FAILED keine freie Reihe")
    else:
        mx, my = frei
        blick = R["kleidung"].get("dreh", 0) + (0 if vorn("kleidung") > 0 else 180)   # der Körper schaut in +y
        for lx, kurz, vorgabe, name in ((-2, "Leer", None, "Kleiderpuppe"), (2, "Wolle", "Ash_V2_Kleidung_Wool", "Kleiderpuppe mit Wolle")):
            a = setzen(eas.spawn_actor_from_class(PUPPE, welt("kleidung", mx + lx, my), unreal.Rotator(0, 0, blick)), "V2_Puppe_" + kurz, ORDNER)
            a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=DT, row_name="Building_Mannequin"))
            if vorgabe:
                a.set_editor_property("EquipmentPresetHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name=vorgabe))
            schild("kleidung", mx + lx, my, 215, name, "V2_Schild_Puppe_" + kurz, ORDNER, 30)
        k = eas.spawn_actor_from_class(KISTE, welt("kleidung", mx + 5, my), unreal.Rotator(0, 0, blick))
        k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Puppe"))
        setzen(k, "V2_Kiste_Puppe", ORDNER)
        p = welt("kleidung", mx, my + 3.5 * vorn("kleidung")); p.z = 60
        setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_kleidung_Puppe_P", ORDNER)
        stationen_anwenden(ORDNER)
        ok = False if schon_offen else les.save_current_level()
        log(f"PASSED Reihe {frei}: zwei Puppen, Kiste, Schilder, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}; fremde Änderungen vorher offen={schon_offen}")
