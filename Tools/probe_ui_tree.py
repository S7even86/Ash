# Messsonde (nur lesen): Widget-Baum des Ladebildschirms und des Hauptmenü-Ladeteils im Play (1 Spieler), mit Klasse, Sichtbarkeit,
# Slot-Art und Größe. Aufruf: Tools/run_check.sh Tools/probe_ui_tree.py ASH-TREE
import json
import unreal

TAG = "ASH-TREE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
MAIN = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshMainMenu").generated_class()
st = {"t": 0.0, "step": 0}


def w():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def walk(wd, depth=0, maxd=7):
    if wd is None or depth > maxd:
        return
    try:
        slot = wd.get_editor_property("slot")
        sname = slot.get_class().get_name() if slot else "-"
    except Exception:
        sname = "?"
    extra = ""
    try:
        if isinstance(wd, unreal.TextBlock):
            extra = " „" + str(wd.get_text())[:40] + "“"
    except Exception:
        pass
    print(f"{TAG} {'  ' * depth}{wd.get_name()} [{wd.get_class().get_name()}] {str(wd.get_visibility()).split('.')[-1][:18]} slot {sname}{extra}")
    if isinstance(wd, unreal.UserWidget):
        try:
            walk(wd.get_editor_property("widget_tree").get_editor_property("root_widget"), depth + 1, maxd)
        except Exception as e:
            print(f"{TAG} {'  ' * depth}  (Baum nicht lesbar: {e})")
        return
    if isinstance(wd, unreal.PanelWidget):
        for i in range(wd.get_children_count()):
            walk(wd.get_child_at(i), depth + 1, maxd)
    elif isinstance(wd, unreal.ContentWidget):
        walk(wd.get_content(), depth + 1, maxd)


def root_of(wd):
    while wd.get_parent() is not None:
        wd = wd.get_parent()
    return wd


def loading():
    ls = unreal.GameplayStatics.get_game_instance(w()).call_method("AddLoadingScreen", (True, 1.0))
    print(f"{TAG} === Ladebildschirm")
    walk(root_of(ls.get_editor_property("LoadingScreenImage")))
    ls.remove_from_parent()


def menu():
    pc = unreal.GameplayStatics.get_player_controller(w(), 0)
    m = unreal.get_default_object(unreal.WidgetLibrary).call_method("Create", (w(), MAIN, pc))
    m.add_to_viewport(0)
    st["m"] = m


def load():
    st["m"].call_method("MenuChosen", ("Load",))


def dump_menu():
    print(f"{TAG} === Hauptmenü nach Laden")
    walk(root_of(st["m"].get_editor_property("LoadGameMenuSP")), 0, 7)


STEPS = [(5.0, loading), (6.0, menu), (7.0, load), (8.0, dump_menu), (9.0, None)]


def tick(dt):
    st["t"] += dt
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
            print(f"{TAG} PASSED (nur Messung)")
        return
    t, fn = STEPS[st["step"]]
    if st["t"] < t:
        return
    st["step"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        print(f"{TAG} Ausnahme {e}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
