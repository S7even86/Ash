# Testkarte V2 (Kapitel 16, 29.10., Regel „Testkarte mitziehen“): Bienenkorb im Hof „essen“, vordere rechte Ecke (lokal 17/−12, freier Block
# laut Chat „Testmap V2“), Flugloch zum Tor (−y). Daneben eine Kiste (Beute Ash_V2_Bienen: Bau-Gegenstand, Stroh, Fasern, Holz, Schafgarbe,
# etwas Honig und Wachs), Schild und Prüfpunkt vor dem Flugloch. Hilfen aus neues.py (welt, setzen, schild, vorn).
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Essen/Bienen). Bricht ab bei Play oder wenn nicht V2 offen ist.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/bienen.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Essen/Bienen"
KORB = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshBeeSkep")

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    v = vorn("essen")                          # Tor im Norden: v = −1, vorn = −y
    blick = R["essen"]["dreh"] + (0 if v > 0 else 180)   # Flugloch des Modells zeigt in +y, gedreht zum Tor
    m = setzen(eas.spawn_actor_from_class(KORB, welt("essen", 17, -12), unreal.Rotator(0, 0, blick)), "V2_Bienenkorb", ORDNER)
    m.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), row_name="Ash_BeeSkep"))   # sonst Name der Vorlage („Mörser“)
    k = eas.spawn_actor_from_class(KISTE, welt("essen", 17, -9.5), unreal.Rotator(0, 0, blick))
    k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Bienen"))
    setzen(k, "V2_Kiste_Bienen", ORDNER)
    schild("essen", 15, -12, 200, "Bienenkorb", "V2_Schild_Bienen", ORDNER, 45)
    p = welt("essen", 17, -14.5); p.z = 60
    setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_essen_Bienen_P", ORDNER)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Bienenkorb, Kiste, Schild, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
