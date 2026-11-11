# Prüfung (09.10., Abnahme cf6: herausgefallenes Teil liegt bei Spieler 1 und 2 an verschiedenen Stellen): 2 Spieler. Der Server lässt
# einen Gegenstand (BP_Item, Test-Tisch) mit Physik aus 2 m Höhe fallen; nach 4 s muss er beim Mitspieler an derselben Stelle liegen
# (BP_Item.ReplicateMovement). Aufruf: Tools/run_check.sh Tools/check_item_sync.py ASH-ITEMSYNC   (Editor offen, kein Play, 2 Spieler)
import json
import unreal

TAG = "ASH-ITEMSYNC"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2})))
ITEM = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item").generated_class()
st = {"t": 0.0, "step": 0, "errs": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def row(it):
    return str(it.get_editor_property("ItemHandle").get_editor_property("row_name"))


def drop():
    items = unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], ITEM)
    it = sorted(items, key=lambda a: row(a))[0]
    st["row"] = row(it)
    p = it.get_actor_location()
    mesh = it.get_editor_property("root_component")
    it.set_actor_location(unreal.Vector(p.x + 150.0, p.y, p.z + 200.0), False, True)
    mesh.set_simulate_physics(True)
    print(f"{TAG} Server lässt {st['row']} fallen (von {p})")


def compare():
    srv = [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], ITEM) if row(a) == st["row"]]
    cli = [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[1], ITEM) if row(a) == st["row"]]
    if not srv or not cli:
        err(f"Gegenstand fehlt (Server {len(srv)}, Mitspieler {len(cli)})")
        return
    ps, pc = srv[0].get_actor_location(), cli[0].get_actor_location()
    d = (ps - pc).length()
    print(f"{TAG} Server {ps.x:.0f}/{ps.y:.0f}/{ps.z:.0f}, Mitspieler {pc.x:.0f}/{pc.y:.0f}/{pc.z:.0f}, Abstand {d:.1f} cm")
    if d > 25.0:
        err(f"Gegenstand liegt beim Mitspieler {d:.0f} cm woanders")


STEPS = [(10.0, drop), (14.0, compare), (15.0, None)]


def tick(dt):
    st["t"] += dt
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = STEPS[st["step"]]
    if st["t"] < t:
        return
    st["step"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
