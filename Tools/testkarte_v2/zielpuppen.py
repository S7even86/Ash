# Testkarte V2 (29.10., Regel „Testkarte mitziehen“): Zielattrappen BP_AshTrainingDummy (Tools/setup_trainingdummy.py, add_trainingdummy.mjs).
# Drei an der Schießbahn in 10, 20 und 30 m vom Schützentisch (x −41,4 m), in einer eigenen Spur neben den Scheiben, Blick zum Schützen;
# drei im Kampf-Hof (Westteil, Blick zum Tor). Je Gruppe ein Schild und ein Prüfpunkt. Gebaut gesetzt (Bauzeile Building_Dummy, Built).
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Zielpuppen). Bricht ab bei Play oder wenn nicht V2 offen ist.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/zielpuppen.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Zielpuppen"
PUPPE = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshTrainingDummy")
BAU = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
SCHUETZE_X = -41.4                     # Schützentische der Schießbahn (Weltmeter)

def puppe(x, y, gier, label):
    a = eas.spawn_actor_from_class(PUPPE, unreal.Vector(x * 100, y * 100, 0), unreal.Rotator(roll=0, pitch=0, yaw=gier))
    a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=BAU, row_name="Building_Dummy"))
    a.set_editor_property("Built", True)
    eas.set_actor_transform(a, a.get_actor_transform())          # Bau-Skript mit Zeile neu laufen lassen
    setzen(a, label, ORDNER)

def text(t, x, y, gier, label):
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x * 100, y * 100, 230), unreal.Rotator(roll=0, pitch=0, yaw=gier))
    c = a.text_render; c.set_text(unreal.Text(t)); c.set_editor_property("world_size", 45)
    c.set_editor_property("text_render_color", unreal.Color(r=40, g=90, b=230, a=255))
    c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    setzen(a, label, ORDNER)

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    for m in (10, 20, 30):
        puppe(SCHUETZE_X + m, -9.5, 180, f"V2_Zielpuppe_Schiessbahn_{m}m")
        text(f"{m} m", SCHUETZE_X + m, -9.5, 180, f"V2_Schild_Zielpuppe_{m}m")
    for i, x in enumerate((-40, -36, -32)):
        puppe(x, -72, 90, f"V2_Zielpuppe_Kampf_{i + 1}")
    text("Zielattrappen", -36, -69.5, 90, "V2_Schild_Zielpuppen_Kampf")
    for label, x, y in (("V2_waffen_Zielpuppen_P", SCHUETZE_X + 2, -9.5), ("V2_kampf_Zielpuppen_P", -36, -67)):
        p = unreal.Vector(x * 100, y * 100, 60)
        setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), label, ORDNER)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} 6 Zielattrappen, 4 Schilder, 2 Prüfpunkte; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
