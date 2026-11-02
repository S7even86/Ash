# Testkarte V2 (Kapitel 16, 29.10., Regel „Testkarte mitziehen“): Gerbgestell im Schneiderhof (Raum kleidung).
# BP_AshTanningRack an freier Stelle (lokal 7/−9, gemessen 10 m Abstand), leerer Rahmen; während gegerbt wird zeigt es die Haut
# (AC_AshCraftLook). Daneben eine Kiste (Beute Ash_V2_Gerbgestell: Gestell, Felle, Eichenholz, 2 Leder), Schild und Prüfpunkt.
# Hilfen aus neues.py. Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Kleidung/Gerbgestell). Speichert nur die Karte.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/gerbgestell.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Kleidung/Gerbgestell"
GESTELL = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshTanningRack")

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    v = vorn("kleidung")
    ort = welt("kleidung", 7, -9)
    nah = [a.get_actor_label() for a in eas.get_all_level_actors() if (a.get_actor_location() - ort).length() < 300 and not a.get_actor_label().startswith("Landscape")]
    if nah: log(f"Hinweis: in 3 m Umkreis stehen {nah[:8]}")
    b = setzen(eas.spawn_actor_from_class(GESTELL, ort, unreal.Rotator(0, 0, R["kleidung"]["dreh"] + (0 if v > 0 else 180))), "V2_Gerbgestell", ORDNER)
    b.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), row_name="Ash_TanningRack"))   # sonst Name der Vorlage („Mörser“)
    k = eas.spawn_actor_from_class(KISTE, welt("kleidung", 11, -9), unreal.Rotator(0, 0, R["kleidung"]["dreh"] + (0 if v > 0 else 180)))
    k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Gerbgestell"))
    setzen(k, "V2_Kiste_Gerbgestell", ORDNER)
    schild("kleidung", 7, -9, 300, "Gerbgestell", "V2_Schild_Gerbgestell", ORDNER, 45)
    p = welt("kleidung", 7, -12); p.z = 60
    setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_kleidung_Gerbgestell_P", ORDNER)
    stationen_anwenden(ORDNER)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Gerbgestell, Kiste, Schild, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
