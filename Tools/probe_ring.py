# Messsonde (nur lesen/aufrufen): Ring-Wechsel Inventar → Herstellen → Berufe im Play (1 Spieler); druckt nach jedem Schritt das
# offene Fenster, CraftView, AshWindowOpen, ProfWidget und Inventar/Handwerk-Zustand von ESRPG.
# Aufruf: Tools/run_check.sh Tools/probe_ring.py ASH-RING
import json
import unreal

TAG = "ASH-RING"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
st = {"t": 0.0, "step": 0}


def hud():
    w = unreal.EditorLevelLibrary.get_pie_worlds(False)[0]
    return unreal.GameplayStatics.get_player_controller(w, 0).get_hud().get_editor_property("HUD")


def state(label):
    def f():
        h = hud()
        out = {}
        for k in ("OpenWindow", "CraftView", "AshWindowOpen", "ProfWidget", "StationRing", "RingBack", "InventoryIsOpen", "CraftingIsOpen",
                  "ContainerIsOpen"):
            try:
                v = h.get_editor_property(k)
                out[k] = v.get_name() if hasattr(v, "get_name") else v
            except Exception as e:
                out[k] = "?"
        print(f"{TAG} {label}: {out}")
    return f


def call(fn, *args):
    def f():
        hud().call_method(fn, args)
        print(f"{TAG} -> {fn}{args}")
    return f


STEPS = [(5.0, call("AshOpenWindow", "Inventar")), (6.0, state("Inventar")), (6.5, call("OpenRing", 1)), (7.5, state("Herstellen")),
         (8.0, call("OpenRing", 2)), (9.0, state("nach Ring 2")), (10.0, state("1 s später")), (11.0, None)]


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


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
