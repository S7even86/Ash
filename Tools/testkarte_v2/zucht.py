# Testkarte V2 (Tier-Kapitel, Regel „Testkarte mitziehen“; seit 02.11. ein Stall, S7even: der Holzstall): ein Stall auf der östlichen Tierwiese, Gehege 39 × 60 m am Ende der Oststraße, je Art ein Paar, Trog, Zaunring und Tor, Schild und Prüfpunkt V2_zucht_P.
# Die Spielregel lässt höchstens 40 m von der Stallmitte bis zum Zaun zu (MissGehege in Tools/archiv-altes-ash/add_wolf.mjs): Ecke hier 35,8 m. Zaunfelder sind 3 m lang, darum 39 statt 40 m.
# Vor dem Tor steht zusätzlich ein Trog außerhalb (V2_Trog_Aussen) als Gegenprobe. Dazu eine Kiste mit Futter, Stall, Zäunen, Tor und Trögen zum eigenen Bauen.
# Ersetzt beim erneuten Lauf nur Ordner V2/Neu/Zucht und räumt Sammelgut aus V2/Neu/Rohstoffe aus der Gehegefläche. Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/zucht.py   → Log ASH-ZUCHTKARTE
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
X, Y = 12950.0, 0.0       # Stallmitte; Westzaun bei x 110 m
FELD = 300.0
NX, NY = 13, 20           # Zaunfelder je Seite
HX, HY = NX * FELD / 2, NY * FELD / 2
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
    weg = 0
    for a in eas.get_all_level_actors():
        p = a.get_actor_location()
        if str(a.get_folder_path()) == "V2/Neu/Zucht":
            eas.destroy_actor(a)
        elif str(a.get_folder_path()) == "V2/Neu/Rohstoffe" and abs(p.x - X) < HX + 150 and abs(p.y - Y) < HY + 150:
            eas.destroy_actor(a)
            weg += 1
    s = bau("BP_AshStall_Holz", "Ash_Stall_Holz", X, Y, 0, "V2_Zucht")
    # je Art ein Paar: StartArt kennt nur eine Art, darum die Zahlen direkt an den fünf Zucht-Bausteinen dieses Stalls
    # jedes Setzen baut die Bausteine des Actors neu auf, also vor jedem Schritt neu holen
    zucht = lambda: s.get_components_by_class(unreal.load_asset(O + "AC_AshZucht").generated_class())
    for i in range(5):
        for wert in ("Females", "Males"):
            zucht()[i].set_editor_property(wert, 1)
    arten = [(str(z.get_editor_property("Art")), z.get_editor_property("Females"), z.get_editor_property("Males")) for z in zucht()]
    bau("BP_AshTrog", "Ash_Trog", X + 900, Y + 1500, 0, "V2_Trog_Zucht")
    for n in range(NX):
        f = -HX + FELD / 2 + n * FELD
        bau("BP_AshZaun", "Ash_Zaun", X + f, Y - HY, 0, f"V2_Zaun_Zucht_S{n}")
        bau("BP_AshZaun", "Ash_Zaun", X + f, Y + HY, 0, f"V2_Zaun_Zucht_N{n}")
    for n in range(NY):
        f = -HY + FELD / 2 + n * FELD
        bau("BP_AshZaun", "Ash_Zaun", X + HX, Y + f, 90, f"V2_Zaun_Zucht_O{n}")
        if n == NY // 2:      # Tor auf der Westseite, gegenüber der Oststraße
            bau("BP_AshZaunTor", "Ash_ZaunTor", X - HX, Y + f, 90, "V2_Tor_Zucht")
        else:
            bau("BP_AshZaun", "Ash_Zaun", X - HX, Y + f, 90, f"V2_Zaun_Zucht_W{n}")
    for n, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        bau("BP_AshZaunPfosten", "Ash_ZaunPfosten", X + sx * HX, Y + sy * HY, 0, f"V2_Pfosten_Zucht_{n}")
    sx, tx = X - HX - 100, X - HX - 300
    t = ablage(eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(sx, Y - 500, boden(sx, Y - 500) + 300), unreal.Rotator(roll=0, pitch=0, yaw=180)), "V2_Schild_Zucht")
    t.text_render.set_editor_property("text", "Holzstall: alle fünf Arten")
    t.text_render.set_editor_property("world_size", 70.0)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    t.text_render.set_editor_property("text_render_color", BLAU)
    ablage(eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(tx, Y, boden(tx, Y) + 200)), "V2_zucht_P")
    bau("BP_AshTrog", "Ash_Trog", tx, Y + 700, 0, "V2_Trog_Aussen")
    k = ablage(eas.spawn_actor_from_class(KISTE, unreal.Vector(tx, Y - 700, boden(tx, Y - 700))), "V2_Kiste_Zucht")
    k.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=BEUTE, row_name="Ash_V2_Zucht"))
    o, e = s.get_actor_bounds(False)
    print(TAG, "Stall Mitte", o, "halb", e)
    print(TAG, "Arten", arten, "Sammelgut entfernt", weg, "gespeichert", les.save_current_level())
