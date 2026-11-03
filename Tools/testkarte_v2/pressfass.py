# Testkarte V2 (Kapitel 16, 02.11., Regel „Testkarte mitziehen“): Pressfass im Werkstatthof (Raum herstellen), vor der Werkbank.
# Station BP_AshPressBarrel, Bauzeile Building_PressBarrel; daneben eine Kiste (Beute Ash_V2_Pressfass: Bau-Gegenstand, Planken, Eisenbarren,
# Pflanzenschnur, Schafgarbe, Fasern), Schild und Prüfpunkt. Hilfen aus neues.py (welt, setzen, schild, vorn).
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Herstellen/Pressfass). Bricht ab bei Play oder wenn nicht V2 offen ist.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/pressfass.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Herstellen/Pressfass"
FASS = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshPressBarrel")

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    v = vorn("herstellen")                     # Tor im Süden: v = +1
    t = setzen(eas.spawn_actor_from_class(FASS, welt("herstellen", 0.0, -10.0 * v), unreal.Rotator(0, 0, R["herstellen"]["dreh"])), "V2_Pressfass", ORDNER)
    t.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), row_name="Building_PressBarrel"))
    k = eas.spawn_actor_from_class(KISTE, welt("herstellen", -3.0, -10.0 * v), unreal.Rotator(0, 0, R["herstellen"]["dreh"]))
    k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Pressfass"))
    setzen(k, "V2_Kiste_Pressfass", ORDNER)
    schild("herstellen", 0.0, -10.0 * v, 220, "Pressfass", "V2_Schild_Pressfass", ORDNER, 45)
    p = welt("herstellen", 0.0, -7.5 * v); p.z = 60
    setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_herstellen_Pressfass_P", ORDNER)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Pressfass, Kiste, Schild, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
