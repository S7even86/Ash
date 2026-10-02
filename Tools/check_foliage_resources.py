# Prüfung Ressourcen als Foliage im Tal (02.10.2026, Tools/setup_foliage_resources.py + place_foliage_test.py):
# Play mit 2 Fenstern auf L_AshValley, die drei Test-Fichten (FT_AshTree_Spruce) östlich vom Brunnen.
# Aufruf: Tools/run_check.sh Tools/check_foliage_resources.py ASH-FOLCHECK   (Editor offen, kein Play)
# Geprüft (Host und Mitspieler):
#   1. Anfassen: ESRPG tauscht die gemalte Fichte gegen BP_AshTree_Spruce (SpawnTree) – die Instanz verschwindet bei Host
#      und Mitspieler, der Mitspieler sieht den Baum-Actor (sonst stünden dort zwei Bäume).
#   2. Nicht gefällt: nach 60 s wird der Actor wieder zur gemalten Fichte (ReturnTreeToInstance) – Instanz wieder da,
#      bei beiden, Actor weg.
#   3. Gefällt: DestructTree → Stumpf, Instanz bleibt weg; Nachwachsen (CheckRespawn 1 s → RespawnTree) → wieder gemalte
#      Fichte bei beiden.
# Speichert nichts.
import unreal

MAP = "/Game/Ash/World/Maps/L_AshValley"
TAG = "ASH-FOLCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)
ic_cls = unreal.load_asset("/Game/Ash/Items/Resources/BP_AshInstanced_Spruce").generated_class()
tree_cls = unreal.load_asset("/Game/Ash/Items/Resources/BP_AshTree_Spruce").generated_class()
TEST = unreal.Vector(2260.0, 2850.0, 0.0)     # mittlere Test-Fichte (place_foliage_test.py)
st = {"t": 0.0, "step": 0, "errs": [], "m": {}}


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def near_instances(w):
    """Instanzen des Tausch-Teils im Umkreis von 15 m um die Test-Stelle: [(Bauteil, Index, Ort)]"""
    res = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
        for c in a.get_components_by_class(ic_cls):
            for i in range(c.get_instance_count()):
                p = c.get_instance_transform(i, True).translation
                if abs(p.x - TEST.x) < 1500 and abs(p.y - TEST.y) < 1500:
                    res.append((c, i, p))
    return res


def tree_actors(w):
    return [t for t in unreal.GameplayStatics.get_all_actors_of_class(w, tree_cls)
            if abs(t.get_actor_location().x - TEST.x) < 1500 and abs(t.get_actor_location().y - TEST.y) < 1500]


def snapshot(label):
    out = []
    for w, who in zip(worlds(), ("Host", "Mitspieler")):
        out.append((who, len(near_instances(w)), len(tree_actors(w))))
    print(f"{TAG} {label}: " + ", ".join(f"{who} {n} gemalt / {a} Actor" for who, n, a in out))
    return out


def expect(label, painted, actors):
    for who, n, a in snapshot(label):
        if n != painted or a != actors:
            err(f"{label} ({who}): {n} gemalt / {a} Actor, erwartet {painted} / {actors}")


def pick_middle(w):
    inst = sorted(near_instances(w), key=lambda e: (e[2] - TEST).length())
    return inst[0] if inst else None


def start():
    s = snapshot("Start")
    st["m"]["n"] = s[0][1]
    if s[0][1] < 1:
        err("keine Test-Fichten gefunden – erst Tools/place_foliage_test.py")
        st["step"] = len(STEPS) - 1


def touch():
    c, i, p = pick_middle(worlds()[0])
    st["m"]["actor"] = c.call_method("SpawnTree", (i,))
    print(f"{TAG} angefasst: Instanz {i} bei {round(p.x)},{round(p.y)} → {st['m']['actor']}")


def after_touch():
    expect("nach dem Anfassen", st["m"]["n"] - 1, 1)


def after_return():
    expect("nach 60 s ohne Fällen", st["m"]["n"], 0)


def fell():
    c, i, p = pick_middle(worlds()[0])
    tree = c.call_method("SpawnTree", (i,))
    pc = unreal.GameplayStatics.get_player_controller(worlds()[0], 0)   # ESRPG erwartet den Controller als Verursacher
    tree.call_method("DestructTree", (pc,))
    st["m"]["tree"] = tree
    print(f"{TAG} gefällt: gefällt={tree.get_editor_property('Destructed')}")


def after_fell():
    expect("nach dem Fällen", st["m"]["n"] - 1, 1)
    # Nachwachsen über den Timer des Spiels (CheckRespawn → RespawnTree nach 1 s). Direkt aus Python aufgerufen schickt die
    # Engine die Multicast-Nachricht des Foliage-Managers nicht an den Mitspieler (gemessen 02.10., diag_foliage_client.py)
    st["m"]["tree"].call_method("CheckRespawn", (1.0,))


def after_respawn():
    expect("nach dem Nachwachsen", st["m"]["n"], 0)


STEPS = [(15.0, start), (16.0, touch), (19.0, after_touch), (82.0, after_return), (83.0, fell), (86.0, after_fell),
         (95.0, after_respawn), (96.0, None)]


def finish():
    unreal.unregister_slate_post_tick_callback(h)
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")


def tick(dt):
    st["t"] += dt
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            finish()
        return
    t, fn = STEPS[st["step"]]
    if st["t"] < t:
        return
    st["step"] += 1
    try:
        if fn:
            fn()
        else:
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
