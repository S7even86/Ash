# Testkarte V2 (Kapitel 16, 29.10., Regel „Testkarte mitziehen“): Lagerfeuer mit Kochtopf im Bauernhof (Raum essen).
# Neues Lagerfeuer (BP_AshCampfire, Warzone-Modell) rechts in der Hofmitte (frei, 9 m Abstand zu allem), darauf der Kochtopf mit Dreibein (BP_AshCookingPot, steht wie
# eingerastet in der Feuermitte -> Lagerfeuer-Stufe 2 mit Topfgerichten); daneben eine Kiste (Beute Ash_V2_Kochtopf: Topf, Lagerfeuer,
# Zutaten, je ein fertiges Gericht), Schild und Prüfpunkt. Hilfen aus neues.py. Ersetzt beim erneuten Lauf nur seine eigenen Teile
# (Ordner V2/Neu/Essen/Kochtopf). Bricht ab bei Play oder wenn nicht V2 offen ist. Speichert nur die Karte.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/kochtopf.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Essen/Kochtopf"
FEUER = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshCampfire")
TOPF = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/CookingPot/BP_AshCookingPot")

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    v = vorn("essen")
    ort = welt("essen", 10, -3)
    nah = [a.get_actor_label() for a in eas.get_all_level_actors() if (a.get_actor_location() - ort).length() < 300 and not a.get_actor_label().startswith("Landscape")]
    if nah: log(f"Hinweis: in 3 m Umkreis stehen {nah[:8]}")
    setzen(eas.spawn_actor_from_class(FEUER, ort, unreal.Rotator(0, 0, 0)), "V2_Kochtopf_Lagerfeuer", ORDNER).set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), row_name="Building_Campfire"))
    setzen(eas.spawn_actor_from_class(TOPF, ort, unreal.Rotator(0, 0, 0)), "V2_Kochtopf_Topf", ORDNER).set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), row_name="Ash_CookingPot"))
    k = eas.spawn_actor_from_class(KISTE, welt("essen", 13, -3), unreal.Rotator(0, 0, R["essen"]["dreh"] + (0 if v > 0 else 180)))
    k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Kochtopf"))
    setzen(k, "V2_Kiste_Kochtopf", ORDNER)
    schild("essen", 10, -3, 290, "Lagerfeuer mit Kochtopf", "V2_Schild_Kochtopf", ORDNER, 45)
    p = welt("essen", 10, -6); p.z = 60
    setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_essen_Kochtopf_P", ORDNER)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Lagerfeuer mit Kochtopf, Kiste, Schild, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
