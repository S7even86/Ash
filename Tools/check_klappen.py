# Prüfung (09.10., S7even: Kategorien im Herstellen zuklappbar): Herstellen von Hand öffnen, sichtbare Rezepte zählen, Gruppe 0
# (Werkzeug) per Kopf-Aktion zuklappen -> ihre Einträge weg, Kopf bleibt mit „+“; wieder aufklappen -> alle wieder da.
# Aufruf: Tools/run_check.sh Tools/check_klappen.py ASH-KLAPP   (Editor offen, kein Play; 1 Spieler, Einstellung danach zurück)
import json
import unreal

TAG = "ASH-KLAPP"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
HDR = unreal.load_asset("/Game/Ash/UI/Windows/WBP_AshGroupHeader").generated_class()
st = {"t": 0.0, "step": 0, "errs": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def hud():
    w = unreal.EditorLevelLibrary.get_pie_worlds(False)[0]
    return unreal.GameplayStatics.get_player_controller(w, 0).get_hud().get_editor_property("HUD")


def groups():
    """[(Kopf-Gruppe, Kopf-Zeichen, sichtbare Einträge darunter)]"""
    box = hud().get_editor_property("CraftingList").get_editor_property("BlueprintsBox")
    out = []
    for i in range(box.get_children_count()):
        c = box.get_child_at(i)
        if c.get_class() == HDR:
            out.append([c.get_editor_property("Group"), str(c.get_editor_property("Arrow").get_text()), 0])
        elif out and c.is_visible():
            out[-1][2] += 1
    return out


def open_craft():
    hud().call_method("AshOpenWindow", ("Inventar",))


def craft():
    hud().call_method("WindowAction", ("Craft",))


def snap(key):
    def f():
        st[key] = groups()
        print(f"{TAG} {key}: {st[key]}")
    return f


def toggle():
    hud().call_method("WindowAction", ("Grp0",))


def check_shut():
    g = groups()
    print(f"{TAG} zu: {g}")
    g0 = [x for x in g if x[0] == 0]
    if not g0 or g0[0][2] != 0 or g0[0][1] != "+":
        err(f"Gruppe Werkzeug nicht zugeklappt: {g0}")
    others = {x[0]: x[2] for x in g if x[0] != 0}
    if others != {x[0]: x[2] for x in st["offen"] if x[0] != 0}:
        err("andere Gruppen haben sich verändert")


def check_open():
    g = groups()
    print(f"{TAG} wieder auf: {g}")
    if [x[2] for x in g] != [x[2] for x in st["offen"]] or any(x[1] != "–" for x in g):
        err("nach dem Aufklappen nicht wie vorher")


STEPS = [(5.0, open_craft), (6.0, craft), (7.5, snap("offen")), (7.6, toggle), (8.5, check_shut), (8.6, toggle), (9.5, check_open), (10.0, None)]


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
