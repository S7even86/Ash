# Testkarte V2 (29.10., Regel „Testkarte mitziehen“): Zielattrappen BP_AshTrainingDummy (Tools/archiv-altes-ash/setup_trainingdummy.py, add_trainingdummy.mjs).
# Schießbahn (S7even 29.10.: „tausche die selbstgebauten Zielscheiben gegen die Puppen aus, wieder unterschiedliche Längen und einen
# Startpunkt, dass man weiß, wo 0 m ist“): Startbalken quer über die Bahn bei x −40 m mit Schild „0 m · Start“, Puppen bei 5, 10, 15, 20,
# 25 und 30 m in drei versetzten Spuren (keine verdeckt die nächste), Blick zum Schützen, je ein Entfernungsschild; die alten Scheiben
# (Ash_Schiessstand_Scheibe/Staender/Schild_*, aus L_AshTests umgezogen) werden entfernt, auch nach einem neuen Umzug-Lauf.
# Drei im Kampf-Hof (Westteil, Blick zum Tor). Je Gruppe ein Schild und ein Prüfpunkt. Gebaut gesetzt (Bauzeile Building_Dummy, Built).
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Zielpuppen). Bricht ab bei Play oder wenn nicht V2 offen ist.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/zielpuppen.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Zielpuppen"
PUPPE = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Ash/Items/BP_AshTrainingDummy")
BAU = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
START_X = -40.0                        # 0-m-Linie vor den Schützentischen (x −41,4 m), Weltmeter
BAHN_Y = (-11.0, -15.0, -19.0)          # Spuren über die Bahnbreite (y −21 bis −9)
HOLZ = unreal.load_asset("/Game/Vendor/FantasyInterior01/Materials/MaterialInstances/MI_WoodenFloor_01")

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
    weg = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(("Ash_Schiessstand_Scheibe_", "Ash_Schiessstand_Staender_", "Ash_Schiessstand_Schild_"))]
    for a in weg: eas.destroy_actor(a)
    balken = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(START_X * 100, -1500, 4), unreal.Rotator(0, 0, 0))
    balken.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
    balken.static_mesh_component.set_material(0, HOLZ)
    balken.set_actor_scale3d(unreal.Vector(0.25, 12.5, 0.08))
    balken.tags = [unreal.Name("IsLandscape")]
    setzen(balken, "V2_Schiessbahn_Startbalken", ORDNER)
    text("0 m · Start", START_X, -15, 180, "V2_Schild_Schiessbahn_Start")
    for i, m in enumerate((5, 10, 15, 20, 25, 30)):
        y = BAHN_Y[i % 3]
        puppe(START_X + m, y, 180, f"V2_Zielpuppe_Schiessbahn_{m}m")
        text(f"{m} m", START_X + m, y, 180, f"V2_Schild_Zielpuppe_{m}m")
    for i, x in enumerate((-40, -36, -32)):
        puppe(x, -72, 90, f"V2_Zielpuppe_Kampf_{i + 1}")
    text("Zielattrappen", -36, -69.5, 90, "V2_Schild_Zielpuppen_Kampf")
    for label, x, y in (("V2_waffen_Zielpuppen_P", START_X - 0.5, -15), ("V2_kampf_Zielpuppen_P", -36, -67)):
        p = unreal.Vector(x * 100, y * 100, 60)
        setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), label, ORDNER)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} 9 Zielattrappen, Startbalken, 8 Schilder, 2 Prüfpunkte; {len(alt)} alte Teile ersetzt, {len(weg)} alte Scheiben-Teile entfernt; gespeichert={ok}")
