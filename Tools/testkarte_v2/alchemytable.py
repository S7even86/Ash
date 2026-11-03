# Testkarte V2 (Kapitel 16, 02.11., Regel „Testkarte mitziehen“): Alchemiestation im Werkstatthof (Raum herstellen), rechts vom Mörser.
# Station BP_AshAlchemyTable mit der Schubladenseite (Modell lokal −x) zum Tor im Süden, lange Seite entlang x; links daneben eine Kiste
# (Beute Ash_V2_Alchemiestation: Bau-Gegenstand, Holz, Eisenbarren, Glasflaschen, Schafgarbe, Brennnessel, Kräuterbasis, verdorbenes
# Fleisch, Fasern), Schild und Prüfpunkt. Hilfen aus neues.py (welt, setzen, schild, vorn). Der ESRPG-Kessel stand nie auf V2.
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Herstellen/Alchemie). Bricht ab bei Play oder wenn nicht V2 offen ist.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/alchemytable.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Herstellen/Alchemie"
TISCH = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshAlchemyTable")

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    v = vorn("herstellen")                     # Tor im Süden: v = +1
    blick = R["herstellen"]["dreh"] + 90 * v   # lokal −x (Schubladen) zeigt nach −y, zum Tor
    t = setzen(eas.spawn_actor_from_class(TISCH, welt("herstellen", 9.5, -4.5 * v), unreal.Rotator(0, 0, blick)), "V2_Alchemiestation", ORDNER)
    t.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), row_name="Ash_AlchemyTable"))   # sonst Name der Vorlage („Mörser“)
    k = eas.spawn_actor_from_class(KISTE, welt("herstellen", 6.3, -4.5 * v), unreal.Rotator(0, 0, R["herstellen"]["dreh"]))
    k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Alchemiestation"))
    setzen(k, "V2_Kiste_Alchemiestation", ORDNER)
    schild("herstellen", 9.5, -4.5 * v, 220, "Alchemiestation", "V2_Schild_Alchemiestation", ORDNER, 45)
    p = welt("herstellen", 9.5, -7.5 * v); p.z = 60
    setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_herstellen_Alchemiestation_P", ORDNER)
    stationen_anwenden(ORDNER)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Alchemiestation, Kiste, Schild, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
