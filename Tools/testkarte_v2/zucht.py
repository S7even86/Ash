# Testkarte V2 (Tier-Kapitel, Regel „Testkarte mitziehen“; seit 31.10. Gehege): je Tierart ein fertiges Gehege auf der östlichen Tierwiese mit Stall, Trog, Zaunring und Tor, Startpaar, Schild und Prüfpunkt V2_zucht_<Art>_P.
# Beim Huhn steht zusätzlich ein Trog außerhalb (V2_Trog_Aussen) als Gegenprobe. Dazu eine Kiste mit Futter, Stall, Zäunen, Tor und Trögen zum eigenen Bauen.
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
O = "/Game/Ash/Systems/Farming/"
w = ues.get_editor_world()


def boden(x, y):
    t = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 8000), unreal.Vector(x, y, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    return t.to_tuple()[4].z if t else 0.0


def ablage(a, label):
    a.set_actor_label(label)
    a.set_folder_path("V2/Neu/Zucht")
    return a


def bau(klasse, zeile, x, y, gier, label):
    a = ablage(eas.spawn_actor_from_class(unreal.EditorAssetLibrary.load_blueprint_class(O + klasse), unreal.Vector(x, y, boden(x, y)), unreal.Rotator(roll=0, pitch=0, yaw=gier)), label)
    a.set_editor_property("Built", True)
    a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=BAU, row_name=zeile))
    return a


if ues.get_game_world() or not w or w.get_name() != "L_AshTests_V2":
    unreal.log(f"{TAG} FAILED Play läuft oder falsche Karte")
else:
    for a in eas.get_all_level_actors():
        if str(a.get_folder_path()) == "V2/Neu/Zucht":
            eas.destroy_actor(a)
    for i, art in enumerate(("Huhn", "Schwein", "Rind", "Schaf", "Ziege")):
        x, y = 10500.0, -15000.0 + i * 5500.0
        s = bau("BP_AshStall", "Ash_Stall", x, y, 0, f"V2_Zucht_{art}")
        s.set_editor_property("StartArt", art)
        bau("BP_AshTrog", "Ash_Trog", x + 350, y - 350, 0, f"V2_Trog_{art}")
        # Ring aus 12 Feldern (Seite 12 m), auf der Westseite in der Mitte das Tor
        for n, f in enumerate((-400.0, 0.0, 400.0)):
            bau("BP_AshZaun", "Ash_Zaun", x + f, y - 600, 0, f"V2_Zaun_{art}_S{n}")
            bau("BP_AshZaun", "Ash_Zaun", x + f, y + 600, 0, f"V2_Zaun_{art}_N{n}")
            bau("BP_AshZaun", "Ash_Zaun", x + 600, y + f, 90, f"V2_Zaun_{art}_O{n}")
            if f == 0.0:
                bau("BP_AshZaunTor", "Ash_ZaunTor", x - 600, y, 90, f"V2_Tor_{art}")
            else:
                bau("BP_AshZaun", "Ash_Zaun", x - 600, y + f, 90, f"V2_Zaun_{art}_W{n}")
        t = ablage(eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x - 700, y, boden(x - 700, y) + 300), unreal.Rotator(roll=0, pitch=0, yaw=180)), f"V2_Schild_Zucht_{art}")
        t.text_render.set_editor_property("text", f"Zucht {art}")
        t.text_render.set_editor_property("world_size", 70.0)
        t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        t.text_render.set_editor_property("text_render_color", BLAU)
        ablage(eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x - 1100, y, boden(x - 1100, y) + 200)), f"V2_zucht_{art}_P")
    bau("BP_AshTrog", "Ash_Trog", 10500.0 - 1000.0, -15000.0 + 700.0, 0, "V2_Trog_Aussen")
    k = ablage(eas.spawn_actor_from_class(KISTE, unreal.Vector(9000.0, -15000.0, boden(9000.0, -15000.0))), "V2_Kiste_Zucht")
    k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Zucht"))
    print(TAG, "gespeichert", les.save_current_level())
