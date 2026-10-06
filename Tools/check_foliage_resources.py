# Prüfung Ressourcen als Foliage im Tal (02.10.2026, Tools/setup_foliage_resources.py + place_foliage_test.py):
# Play mit 2 Fenstern auf L_AshValley, Test-Ressourcen östlich vom Brunnen (Fichte, Eiche, Beeren, Moos).
# Aufruf: Tools/run_check.sh Tools/check_foliage_resources.py ASH-FOLCHECK   (Editor offen, kein Play)
# Geprüft (Host und Mitspieler), je Ressource:
#   1. Anfassen: ESRPG tauscht die gemalte Pflanze gegen den Ernte-Blueprint (Baum: SpawnTree wie ein Axthieb; Sammelobjekt:
#      Interact wie die Annäherung des Spielers) – Instanz weg bei Host und Mitspieler, der Mitspieler sieht den Actor
#      (sonst stünde dort alles doppelt).
#   2. Nicht geerntet: nach 60 s wird der Actor wieder zur gemalten Pflanze – Instanz wieder da bei beiden, Actor weg.
#   3. Fichte gefällt: DestructTree → Stumpf, Instanz bleibt weg; Nachwachsen (CheckRespawn 1 s → RespawnTree) → wieder
#      gemalte Fichte bei beiden.
# Speichert nichts.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_MGE"   # prüft die Foliage der alten MGE-Karte (seit 04.10. Archiv; neues Tal: FT_AshTree_* aus plant_valley_forests.py)
TAG = "ASH-FOLCHECK"
R = "/Game/Ash/Items/Resources/"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)


def cls(name):
    return unreal.load_asset(R + name).generated_class()


# Name, Tausch-Teil, Ernte-Blueprint, Art
KINDS = [("Fichte", cls("BP_AshInstanced_Spruce"), cls("BP_AshTree_Spruce"), "tree"),
         ("Eiche", cls("BP_AshInstanced_Oak"), cls("BP_AshTree_Oak"), "tree"),
         ("Beeren", cls("BP_AshInstanced_Berry"), cls("BP_AshCollectable_Berry"), "collect"),
         ("Moos", cls("BP_AshInstanced_Moss"), cls("BP_AshCollectable_Herb_Moss"), "collect")]
AREA = unreal.Vector(2700.0, 2850.0, 0.0)     # Test-Stelle (place_foliage_test.py)
st = {"t": 0.0, "step": 0, "errs": [], "m": {}}


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def near(p):
    return abs(p.x - AREA.x) < 1500 and abs(p.y - AREA.y) < 1500


def instances(w, ic):
    res = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
        for c in a.get_components_by_class(ic):
            for i in range(c.get_instance_count()):
                p = c.get_instance_transform(i, True).translation
                if near(p):
                    res.append((c, i, p))
    return res


def actors(w, harvest):
    """Actors im Test-Bereich (die Paket-5-Einzel-Blueprints im Tal stehen weiter weg)."""
    return [t for t in unreal.GameplayStatics.get_all_actors_of_class(w, harvest) if near(t.get_actor_location())]


def snapshot(label):
    res = {}
    for name, ic, harvest, kind in KINDS:
        res[name] = [(len(instances(w, ic)), len(actors(w, harvest))) for w in worlds()]
    print(f"{TAG} {label}: " + "; ".join(f"{n} Host {v[0][0]}/{v[0][1]} Mitspieler {v[1][0]}/{v[1][1]}" for n, v in res.items())
          + "  (gemalt/Actor)")
    return res


def expect(label, want):
    snap = snapshot(label)
    for name, (painted, act) in want.items():
        for who, (n, a) in zip(("Host", "Mitspieler"), snap[name]):
            if (n, a) != (painted, act):
                err(f"{label} – {name} ({who}): {n} gemalt / {a} Actor, erwartet {painted} / {act}")


def start():
    snap = snapshot("Start")
    st["m"]["n"] = {name: v[0][0] for name, v in snap.items()}
    st["m"]["a"] = {name: v[0][1] for name, v in snap.items()}
    missing = [n for n, c in st["m"]["n"].items() if c < 1]
    if missing:
        err(f"keine Test-Pflanzen für {missing} – erst Tools/place_foliage_test.py")
        st["step"] = len(STEPS) - 1


def touch():
    w = worlds()[0]
    for name, ic, harvest, kind in KINDS:
        c, i, p = instances(w, ic)[0]
        c.call_method("SpawnTree" if kind == "tree" else "Interact", (i,))
        print(f"{TAG} angefasst: {name} bei {round(p.x)},{round(p.y)}")


def want(delta_painted, delta_act, names=None):
    return {n: (st["m"]["n"][n] + delta_painted, st["m"]["a"][n] + delta_act) for n, *_ in KINDS if names is None or n in names}


def after_touch():
    expect("nach dem Anfassen", want(-1, 1))


def after_return():
    expect("nach 60 s ohne Ernten", want(0, 0))


def fell():
    w = worlds()[0]
    c, i, p = instances(w, KINDS[0][1])[0]
    tree = c.call_method("SpawnTree", (i,))
    tree.call_method("DestructTree", (unreal.GameplayStatics.get_player_controller(w, 0),))   # ESRPG: Controller als Verursacher
    st["m"]["tree"] = tree
    print(f"{TAG} Fichte gefällt: {tree.get_editor_property('Destructed')}")


def after_fell():
    expect("nach dem Fällen", want(-1, 1, ["Fichte"]))
    # Nachwachsen über den Timer des Spiels. Direkt aus Python aufgerufen schickt die Engine die Multicast-Nachricht des
    # Foliage-Managers nicht an den Mitspieler (gemessen 02.10., Tools/diag_foliage_client.py)
    st["m"]["tree"].call_method("CheckRespawn", (1.0,))


def after_respawn():
    expect("nach dem Nachwachsen", want(0, 0, ["Fichte"]))


STEPS = [(15.0, start), (16.0, touch), (19.0, after_touch), (82.0, after_return), (83.0, fell), (86.0, after_fell),
         (95.0, after_respawn), (96.0, None)]


def finish():
    unreal.unregister_slate_post_tick_callback(h)
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")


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
