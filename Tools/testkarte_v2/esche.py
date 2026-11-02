# Testkarte V2 (S7even 02.11.: Eschenholz braucht eine Quelle): zwei fällbare Eschen BP_AshTree_Ash im Hof „rohstoffe“, östlich der Baum-Musterreihen, mit Schild und Prüfpunkt V2_rohstoffe_Esche_P.
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Rohstoffe_Esche). Speichert nicht: erst ansehen, dann speichern.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/esche.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Rohstoffe_Esche"
KLASSE = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/Resources/BP_AshTree_Ash")
w = ues.get_editor_world()
if ues.get_game_world() or not w or w.get_name() != "L_AshTests_V2":
    log("FAILED Play läuft oder V2 nicht offen")
else:
    for a in eas.get_all_level_actors():
        if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}":
            eas.destroy_actor(a)
    for n, (lx, ly) in enumerate(((40, -2), (40, 10))):
        setzen(eas.spawn_actor_from_class(KLASSE, welt("rohstoffe", lx, ly), unreal.Rotator(0, 0, 0)), f"V2_Esche_{n + 1}", ORDNER)
    schild("rohstoffe", 40, -7, 220, "Esche: gibt Eschenholz", "V2_Schild_Esche", ORDNER, 45)
    p = welt("rohstoffe", 36, -7); p.z = 60
    setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_rohstoffe_Esche_P", ORDNER)
    log(f"PASSED Esche: 2 Bäume bei {[round(v) for v in (welt('rohstoffe', 40, -2).x, welt('rohstoffe', 40, -2).y)]}, NICHT gespeichert")
