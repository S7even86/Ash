# Testkarte V2 (Tier-Kapitel 30.10., Regel „Testkarte mitziehen“): je Tierart eine Zuchtstelle auf der östlichen Tierwiese mit Schild und Prüfpunkt V2_zucht_<Art>_P, dazu eine Kiste mit Futter und Bau-Trögen.
# Ersetzt beim erneuten Lauf nur Ordner V2/Neu/Zucht. Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/zucht.py   → Log ASH-ZUCHTKARTE
import unreal

TAG = "ASH-ZUCHTKARTE"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
BLAU = unreal.Color(r=40, g=110, b=255, a=255)
KISTE = unreal.EditorAssetLibrary.load_blueprint_class("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1")
BEUTE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
BAU = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
w = ues.get_editor_world()


def boden(x, y):
    t = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 8000), unreal.Vector(x, y, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    return t.to_tuple()[4].z if t else 0.0


def ablage(a, label):
    a.set_actor_label(label)
    a.set_folder_path("V2/Neu/Zucht")
    return a


if ues.get_game_world() or not w or w.get_name() != "L_AshTests_V2":
    unreal.log(f"{TAG} FAILED Play läuft oder falsche Karte")
else:
    for a in eas.get_all_level_actors():
        if str(a.get_folder_path()) == "V2/Neu/Zucht":
            eas.destroy_actor(a)
    for i, art in enumerate(("Huhn", "Schwein", "Rind", "Schaf", "Ziege")):
        x, y = 10500.0, -15000.0 + i * 5500.0
        z = boden(x, y)
        s = ablage(eas.spawn_actor_from_class(unreal.EditorAssetLibrary.load_blueprint_class(f"/Game/Ash/Systems/Farming/BP_AshZucht_{art}"), unreal.Vector(x, y, z)), f"V2_Zucht_{art}")
        s.set_editor_property("Built", True)
        s.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=BAU, row_name=f"Ash_Zucht_{art}"))
        t = ablage(eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z + 300), unreal.Rotator(roll=0, pitch=0, yaw=180)), f"V2_Schild_Zucht_{art}")
        t.text_render.set_editor_property("text", f"Zucht {art}")
        t.text_render.set_editor_property("world_size", 70.0)
        t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        t.text_render.set_editor_property("text_render_color", BLAU)
        ablage(eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x - 800, y, boden(x - 800, y) + 200)), f"V2_zucht_{art}_P")
    k = ablage(eas.spawn_actor_from_class(KISTE, unreal.Vector(10500.0, -15500.0, boden(10500.0, -15500.0))), "V2_Kiste_Zucht")
    k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Zucht"))
    print(TAG, "gespeichert", les.save_current_level())
