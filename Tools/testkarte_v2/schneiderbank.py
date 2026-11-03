# Testkarte V2 (Kapitel 16, 29.10., Regel „Testkarte mitziehen“): Schneiderbank im Schneiderhof (Raum kleidung).
# Station BP_AshTailorBench vorn links im Hof, Schrift/Schubladen zum Tor; daneben eine Kiste (Beute Ash_V2_Schneiderbank:
# Bau-Gegenstand, Holz, Fasern, Leinen, Wolle, Leder, Sehnen), Schild und Prüfpunkt. Hilfen aus neues.py (welt, setzen, schild, vorn).
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Kleidung/Schneiderbank). Bricht ab bei Play oder wenn nicht V2 offen ist.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/schneiderbank.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Kleidung/Schneiderbank"
BANK = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshTailorBench")

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    v = vorn("kleidung")                       # Tor im Norden: v = −1, vorn = −y
    blick = R["kleidung"]["dreh"] + (0 if v > 0 else 180)   # Modell-Vorderseite zeigt in +y, gedreht zum Tor
    b = setzen(eas.spawn_actor_from_class(BANK, welt("kleidung", -12, 10 * v), unreal.Rotator(0, 0, blick)), "V2_Schneiderbank", ORDNER)
    b.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects"), row_name="Ash_TailorBench"))   # sonst Name der Vorlage („Mörser“)
    k = eas.spawn_actor_from_class(KISTE, welt("kleidung", -7, 10 * v), unreal.Rotator(0, 0, blick))
    k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Schneiderbank"))
    setzen(k, "V2_Kiste_Schneiderbank", ORDNER)
    schild("kleidung", -12, 10 * v, 200, "Schneiderbank", "V2_Schild_Schneiderbank", ORDNER, 45)
    p = welt("kleidung", -12, 12.5 * v); p.z = 60
    setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_kleidung_Schneiderbank_P", ORDNER)
    stationen_anwenden(ORDNER)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Schneiderbank, Kiste, Schild, Prüfpunkt; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
