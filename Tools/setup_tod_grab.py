# Paket 7e (Plan docs/superpowers/plans/2026-10-10-paket-7e-tod-grab.md): legt die Ash-Assets für Tod/Grab an und setzt Werte.
# Teile: grab, aufwachen, boden, anzeige (ohne Angabe: alle). Mehrfach ausführbar; speichert nur eigene Assets. Logik: add_tod_grab.mjs.
# Aufruf: "<Engine-Python>" Tools/ue_remote.py "G:/Game/Tools/setup_tod_grab.py [Teil …]" --project Ash --timeout 300  (kein Play!)
import sys, unreal

TAG = "ASH-TODSETUP"
PARTS = [a for a in sys.argv[1:] if not a.startswith("--")] or ["grab", "aufwachen", "boden", "anzeige"]
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal, bel = unreal.EditorAssetLibrary, unreal.BlueprintEditorLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
SAVE = []
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
PSTATE = "/Game/Ash/Core/BP_AshPlayerState"
GRAVE = "/Game/Ash/Items/BP_AshGrave"
GAMEMODE = "/Game/Ash/Core/BP_AshGameMode"
# Vorabtest (a): Elternklasse des PlayerState; (d): Item-Struktur der Grab-Liste
PSTATE_PARENT = "/Script/Engine.PlayerState"   # Vorabtest (a): ESRPG hat keinen eigenen PlayerState
ITEM_STRUCT = "/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_ItemData.STR_ItemData"   # LocalItems = Array of STR Item Data (10.10. gelesen)
GRAVE_MESH = "/Game/Ash/Items/SM_AshLootSack"   # Annahme 1: Jutesack, verkleinert (Tools/make_sack_mesh.py, Handtest 10.10.)


# Pin-Typen wie Tools/setup_windows.py (Z. 41–59, dort erprobt)
def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


def obj(cls):
    return f'(PinCategory="object",PinSubCategoryObject="{cls}")'


def struct(path):
    return f'(PinCategory="struct",PinSubCategoryObject="{path}")'


def array(t):
    return t[:-1] + ",ContainerType=Array)"


BOOL, INT, FLOAT = '(PinCategory="bool")', '(PinCategory="int")', '(PinCategory="real",PinSubCategory="double")'
VEC = struct("/Script/CoreUObject.Vector")
ACTOR, PSTATE_T = obj("/Script/Engine.Actor"), obj("/Script/Engine.PlayerState")
CONTROLLER, PCON = obj("/Script/Engine.Controller"), obj("/Script/Engine.PlayerController")
ITEMS = array(struct(ITEM_STRUCT))


def child(path, parent):
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_class(None, parent) if parent.startswith("/Script")
                              else unreal.load_asset(parent).generated_class())
        tools.create_asset(path.rsplit("/", 1)[1], path.rsplit("/", 1)[0], None, f)
        print(f"{TAG} angelegt {path}")
    SAVE.append(path)
    return unreal.load_asset(path)


def ensure_vars(bp, items):
    have = [str(n) for n in bel.list_member_variable_names(bp)]
    for name, t in items:
        if name not in have and not bel.add_member_variable(bp, name, pin(t)):
            raise RuntimeError(f"{TAG}: Variable {bp.get_name()}.{name} nicht angelegt")


def ensure_functions(bp, funcs):
    for name, ins, outs in funcs:
        if bel.find_graph(bp, name):
            continue
        ed = unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(bp, name))
        for n, t in ins:
            ed.add_graph_input_parameter(n, pin(t))
        for n, t in outs:
            ed.add_graph_output_parameter(n, pin(t))
        print(f"{TAG} Funktion {bp.get_name()}.{name}")


def defaults(path, values):
    cdo = unreal.get_default_object(unreal.load_asset(path).generated_class())
    for k, v in values.items():
        cdo.set_editor_property(k, v)


if "grab" in PARTS:
    ps = child(PSTATE, PSTATE_PARENT)
    ensure_vars(ps, [("AshGraves", array(ACTOR)), ("AshGraveLocation", VEC), ("bAshHasGrave", BOOL), ("AshKeptEquipment", ITEMS)])
    ensure_functions(ps, [("AddGrave", [("Grave", ACTOR)], []), ("RemoveGrave", [("Grave", ACTOR)], []), ("RefreshNewestGrave", [], []),
                          ("NoteDeath", [("Items", ITEMS)], []), ("TakeKeptEquipment", [], [("Items", ITEMS)])])
    bel.compile_blueprint(ps)
    gm_cdo = unreal.get_default_object(unreal.load_asset(GAMEMODE).generated_class())
    gm_cdo.set_editor_property("player_state_class", ps.generated_class())
    bel.compile_blueprint(unreal.load_asset(GAMEMODE))
    SAVE.append(GAMEMODE)

    gr = child(GRAVE, "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer")
    ensure_vars(gr, [("OwnerState", PSTATE_T), ("GraveDays", INT)])
    ensure_functions(gr, [("AshInit", [("Owner", PSTATE_T)], []), ("AshCheckEmpty", [], [])])
    bel.compile_blueprint(gr)
    # Modell am geerbten Bauteil des KINDES setzen (nie die Eltern-Vorlage): Outer muss die Kindklasse sein
    MESH_COMP = "Mesh"   # Vorabtest (d)
    for hnd in sds.k2_gather_subobject_data_for_blueprint(gr):
        obj = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(hnd), gr)
        if obj and obj.get_name().replace("_GEN_VARIABLE", "") == MESH_COMP:
            if obj.get_outer() != gr.generated_class() and gr.generated_class().get_name() not in obj.get_path_name():
                raise RuntimeError(f"{TAG}: {MESH_COMP} gehört nicht zum Kind – Abbruch")
            obj.set_editor_property("static_mesh", unreal.load_asset(GRAVE_MESH))
            # ohne Physik: der ESRPG-Sack fällt sonst aus der Figur heraus und rollt weg (10.10.: 2,4 m daneben, 1,3 m hoch);
            # AshMakeDeathLoot setzt das Grab auf den Boden unter der Figur
            bi = obj.get_editor_property("body_instance")
            bi.set_editor_property("simulate_physics", False)
            obj.set_editor_property("body_instance", bi)
    # S7even 10.10.: Grab verschwindet nach GraveDays Spieltagen (3); DestroyTime = Tage × Tageslänge des Wettermanagers
    # (Vorabtest: DayLengthMinutes 60 -> 10 800 s). Bei geänderter Tageslänge dieses Skript erneut laufen lassen.
    day_min = unreal.get_default_object(unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()).get_editor_property("DayLengthMinutes")
    days = unreal.get_default_object(gr.generated_class()).get_editor_property("GraveDays") or 3
    defaults(GRAVE, {"ContainerName": unreal.Text("Grab"), "GraveDays": days, "DestroyTime": float(days * day_min * 60.0)})
    print(f"{TAG} Grab verschwindet nach {days} Spieltagen = {days * day_min * 60.0:.0f} s")
    bel.compile_blueprint(gr)

    ch = unreal.load_asset(PLAYER)
    ensure_vars(ch, [("AfterRespawnDelay", FLOAT)])
    ensure_functions(ch, [("AshAfterRespawn", [], []), ("AshNoteDeath", [], [])])
    bel.compile_blueprint(ch)
    defaults(PLAYER, {"AfterRespawnDelay": 0.0})   # Vorabtest (b): PlayerState beim Aufruf gesetzt
    SAVE.append(PLAYER)

if "aufwachen" in PARTS:
    ps = unreal.load_asset(PSTATE)
    ensure_vars(ps, [("AshWakeSpot", ACTOR), ("AshWakeLocation", VEC), ("AshWakeKind", INT)])
    ensure_functions(ps, [("SetWakeSpot", [("Spot", ACTOR)], []), ("CheckWakeSpot", [], [])])
    bel.compile_blueprint(ps)
    ch = unreal.load_asset(PLAYER)
    ensure_functions(ch, [("AshMoveToWakeSpot", [], [])])
    bel.compile_blueprint(ch)
    SAVE += [PSTATE, PLAYER, "/Game/Ash/Systems/Survival/AC_AshFatigue"]

if "boden" in PARTS:
    DOWNED = "/Game/Ash/Systems/Combat/AC_AshDowned"
    if not eal.does_asset_exist(DOWNED):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.ActorComponent)
        tools.create_asset("AC_AshDowned", "/Game/Ash/Systems/Combat", None, f)
    dn = unreal.load_asset(DOWNED)
    ensure_vars(dn, [("bDowned", BOOL), ("DownedStart", FLOAT), ("ReviveProgress", FLOAT), ("Helper", PCON),
                     ("HelperLastPing", FLOAT), ("LastInstigator", CONTROLLER), ("bAnyStanding", BOOL),
                     ("NextPing", FLOAT), ("DebugHoldUntil", FLOAT),
                     ("DownedSeconds", FLOAT), ("ReviveHoldSeconds", FLOAT), ("ReviveHealth", FLOAT), ("ReviveRange", FLOAT),
                     ("PingInterval", FLOAT), ("PingTimeout", FLOAT),
                     ("HelpTarget", ACTOR), ("HelpSeen", FLOAT), ("GiveUpHeld", FLOAT), ("DebugGiveUpUntil", FLOAT), ("GiveUpSeconds", FLOAT)])
    ensure_functions(dn, [("CanGoDown", [], [("bCan", BOOL)]), ("EnterDowned", [("Instigator", CONTROLLER)], []),
                          ("HelperPing", [("HelperPC", PCON)], []), ("ServerTick", [], []), ("Revive", [], []), ("Expire", [], []),
                          ("OnRep_bDowned", [], []), ("ClientTick", [], []), ("AshStartClientTick", [], []),
                          ("DebugHoldRevive", [("Seconds", FLOAT)], []), ("DebugGiveUp", [("Seconds", FLOAT)], [])])
    bel.compile_blueprint(dn)
    defaults(DOWNED, {"DownedSeconds": 30.0, "ReviveHoldSeconds": 3.0, "ReviveHealth": 0.25, "ReviveRange": 250.0,
                      "PingInterval": 0.25, "PingTimeout": 1.0, "GiveUpSeconds": 1.5})   # Review 7e: 1 s statt 0,5 s – ein verspäteter Ping setzt nicht gleich auf 0
    ch = unreal.load_asset(PLAYER)
    handles = sds.k2_gather_subobject_data_for_blueprint(ch)
    names = [sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(x)).get_name().replace("_GEN_VARIABLE", "")
             for x in handles if sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(x))]
    if "AshDowned" not in names:
        hnd, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=dn.generated_class(), blueprint_context=ch))
        if not sdl.is_handle_valid(hnd):
            raise RuntimeError(f"{TAG}: AshDowned nicht angehängt: {fail}")
        sds.rename_subobject(hnd, unreal.Text("AshDowned"))
    # Bauteil repliziert (sonst kommt bDowned beim Mitspieler nie an – 10.10. gemessen)
    for x in sds.k2_gather_subobject_data_for_blueprint(ch):
        o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(x), ch)
        if o and o.get_name().replace("_GEN_VARIABLE", "") == "AshDowned":
            o.set_is_replicated(True)
            print(f"{TAG} AshDowned repliziert: {o.get_editor_property('replicates')}")
    ensure_vars(ch, [("AshNewHealth", FLOAT)])
    ensure_functions(ch, [("AshHealthZero", [("InstigatedBy", CONTROLLER)], []), ("AshIsDowned", [], [("bDown", BOOL)])])
    bel.compile_blueprint(ch)
    SAVE += [DOWNED, PLAYER]

if "anzeige" in PARTS:
    SAVE += ["/Game/Ash/UI/Windows/WBP_AshDowned", "/Game/Ash/UI/Windows/WBP_AshDeathScreen", "/Game/Ash/Core/BFL_AshUI",
             "/Game/Ash/UI/Windows/WBP_AshMapView"]

for path in dict.fromkeys(SAVE):
    a = unreal.load_asset(path)
    a.modify()
    if not eal.save_loaded_asset(a, only_if_is_dirty=False):
        raise RuntimeError(f"{TAG}: {path} nicht gespeichert")
print(f"{TAG} fertig: {PARTS}, gespeichert {[p.rsplit('/', 1)[1] for p in dict.fromkeys(SAVE)]}")
