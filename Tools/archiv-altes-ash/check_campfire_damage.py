# Prüfung Feuerschaden an jedem Lagerfeuer (03.10.2026, S7even: „direkt im BP vom Lagerfeuer einbauen, dass es bei
# jedem so ist“). BP_AshCampfire (Kind von ESRPG BP_Building_Campfire) brennt → Hineinlaufen tut weh, 1,3 m daneben nicht;
# aus → kein Schaden. Neu gebaute Lagerfeuer sind BP_AshCampfire (DT_BuildingObjects, Zeile Building_Campfire).
# Play auf L_AshTests_V2 (freies Lagerfeuer in Reihe 2). Aufruf: Tools/run_check.sh Tools/check_campfire_damage.py ASH-FIREDMGCHECK
import unreal

TAG = "ASH-FIREDMGCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
ASH_FIRE = "/Game/Ash/Items/BP_AshCampfire"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)
ITEMS_LIB = "/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_ItemsLibrary"
ITEMS = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items"
esrpg_fire = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Campfire").generated_class()
errs = []


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


# --- ohne Play: Klasse da, Tabelle zeigt auf sie, keine reinen ESRPG-Lagerfeuer mehr auf der Karte ---
fire_cls = unreal.load_asset(ASH_FIRE).generated_class() if eal.does_asset_exist(ASH_FIRE) else None
if fire_cls is None:
    err("BP_AshCampfire fehlt")
dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
row = [r for r in unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt).splitlines() if r.startswith("Building_Campfire,")]
if not row or "BP_AshCampfire" not in row[0]:
    err("DT_BuildingObjects Building_Campfire baut nicht BP_AshCampfire")
plain = [a.get_actor_label() for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_class() == esrpg_fire]
if plain:
    err(f"noch ESRPG-Lagerfeuer ohne Feuerschaden auf der Testkarte: {plain}")
st = {"t": 0.0, "i": 0, "m": {}}


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def host():
    return unreal.GameplayStatics.get_player_controller(worlds()[0], 0).get_controlled_pawn()


def free_fire():
    # das freie Lagerfeuer (Reihe 2, x 1150 / y 0)
    fs = unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], fire_cls)
    return min(fs, key=lambda f: (f.get_actor_location() - unreal.Vector(1150, 0, 0)).length())


def part(a, name):
    return next((c for c in a.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def put(dx):
    f = free_fire()
    loc = f.get_actor_location()
    host().set_actor_location(unreal.Vector(loc.x + dx, loc.y, loc.z + 100.0), False, True)
    return host().get_editor_property("Health")


def measure(label, dx, want_hurt):
    def start():
        st["m"][label] = put(dx)
    def end():
        hp = host().get_editor_property("Health")
        print(f"{TAG} {label}: Leben {st['m'][label]:.1f} → {hp:.1f}")
        hurt = hp < st["m"][label] - 1.0
        if hurt != want_hurt:
            err(f"{label}: {'Schaden' if hurt else 'kein Schaden'}, erwartet {'Schaden' if want_hurt else 'keiner'}")
        host().set_actor_location(unreal.Vector(300.0, -900.0, 100.0), False, True)
    return start, end


def light():
    f = free_fire()
    lib = unreal.get_default_object(unreal.load_asset(ITEMS_LIB).generated_class())
    wood = lib.call_method("MakeItemByHandle", kwargs=dict(
        item_handle=unreal.DataTableRowHandle(data_table=unreal.load_asset(ITEMS), row_name="Component_Wood"),
        amount=5, charges=-1, durability=-1.0, decay=-1.0, world_context=worlds()[0]))
    part(f, "ContainerComponent").call_method("TryAddItem", (wood,))
    f.call_method("TryTurnOn_BPI")
    print(f"{TAG} Lagerfeuer an: {f.get_editor_property('TurnedOn')}")


def douse():
    free_fire().call_method("TryTurnOff_BPI")
    print(f"{TAG} Lagerfeuer aus: {not free_fire().get_editor_property('TurnedOn')}")


s_off, e_off = measure("aus, mitten im Feuer", 0.0, False)
s_near, e_near = measure("an, 1,3 m daneben", -130.0, False)
s_in, e_in = measure("an, mitten im Feuer", 0.0, True)
STEPS = [(10.0, douse), (10.5, s_off), (13.5, e_off), (14.0, light), (14.5, s_near), (17.5, e_near), (18.0, s_in), (21.0, e_in), (22.0, None)]


def tick(dt):
    st["t"] += dt
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: ein Editor im Hintergrund läuft mit 3–15 Bildern/s, die Slate-Zeit misst
    # dann zu kurz); vor dem Play zählt weiter die Slate-Zeit, ein Setzen von st["t"] von außen verankert neu
    _pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if _pw:
        _gt = unreal.GameplayStatics.get_time_seconds(_pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or _gt < st.get("_gt_prev", _gt):
            st["_gt0"] = _gt - (st["t"] - dt)
        st["t"] = _gt - st["_gt0"]
        st["_gt_last"] = st["t"]; st["_gt_prev"] = _gt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


if fire_cls is None:
    print(f"{TAG} FAILED ({len(errs)} Fehler)")
else:
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet")
