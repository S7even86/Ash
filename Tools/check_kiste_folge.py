# Prüfung „Kiste nach anderen Fenstern“ (10.10., Beobachtung S7even: Test-Kiste zeigte einmal nur das rohe ESRPG-Inventar ohne
# Kistenfach, kurz nach der Werkbank; nicht nachgestellt). Play (Testkarte, 1 Spieler): jeweils erst ein anderes Fenster öffnen und
# schließen (Werkbank, Lagerfeuer, Herstellen von Hand, Werkbank → Ring Berufe), dann eine Test-Kiste über den echten Weg (TryInteract)
# öffnen. Erwartet jedes Mal: Fenster „Beute“, Kistenfach (LootContainerWidget) sichtbar und im Bild, eigenes Inventar sichtbar.
# Aufruf: Tools/run_check.sh Tools/check_kiste_folge.py ASH-KISTEFOLGE   (Editor offen, kein Play, Karte L_AshTests_V2)
import json
import unreal

TAG = "ASH-KISTEFOLGE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
CRAFT_CLS = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_CraftingComponent").generated_class()
CC_CLS = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent").generated_class()
PROF_CLS = unreal.load_asset("/Game/Ash/Systems/Crafting/AC_AshProfessions").generated_class()
BFL_UI = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BFL_AshUI").generated_class())
BEUTE = 8
errs, st = [], {"t": 0.0, "i": 0}


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


def w():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def pc():
    return unreal.GameplayStatics.get_player_controller(w(), 0)


def hud():
    return pc().get_hud().get_editor_property("HUD")


def vis(x):
    return str(x.get_visibility()).split(".")[-1].split(":")[0].replace(">", "")


def actor(word, need_craft):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w(), unreal.Actor):
        n = a.get_class().get_name() if word != "Crate" else a.get_name()
        if word in n and a.get_components_by_class(CC_CLS) and (not need_craft or a.get_component_by_class(CRAFT_CLS)):
            return a
    return None


def interact(a):
    pc().get_controlled_pawn().get_component_by_class(PROF_CLS).call_method("DebugQueueOpenBench", (a,))


def open_station(word):
    def f():
        a = actor(word, True)
        if a is None:
            err(f"keine Station {word}"); return
        interact(a)
        print(f"{TAG} {word} geöffnet")
    return f


def hand():
    hud().call_method("AshOpenWindow", ("Inventar",))
    hud().call_method("WindowAction", ("Craft",))
    print(f"{TAG} Herstellen von Hand geöffnet")


def ring_berufe():
    hud().call_method("OpenRing", (2,))
    print(f"{TAG} Ring → Berufe")


def close():
    hud().call_method("AshOpenWindow", ("Zu",))


def open_chest():
    a = actor("Crate", False)
    if a is None:
        err("keine Test-Kiste (BP_Container_Crate*) auf der Karte"); return
    st["chest"] = a.get_name()
    interact(a)


def check(label):
    def f():
        h = hud()
        open_ = h.get_editor_property("OpenWindow")
        open_ = open_.value if hasattr(open_, "value") else int(open_)
        loot = h.get_editor_property("LootContainerWidget")
        info = {"open": open_, "Kiste": st.get("chest")}
        ok = open_ == BEUTE
        if loot is None:
            info["Kistenfach"] = None
            ok = False
        else:
            par = loot.get_parent()
            # Größe über BFL_AshUI.ScreenRect (FGeometry ist aus Python nicht lesbar, Muster check_hud.py)
            try:
                _pos, size = BFL_UI.call_method("ScreenRect", (w(), loot))
            except Exception:
                _pos, size = BFL_UI.call_method("ScreenRect", (loot, w()))
            info.update({"Kistenfach": loot.get_class().get_name(), "sichtbar": vis(loot), "Eltern": par.get_name() if par else None,
                         "Größe": (round(size.x), round(size.y))})
            # hängt das Fach noch im Stationskasten (unsichtbar) oder ohne Eltern, ist es nicht zu sehen
            chain, p = [], par
            while p is not None:
                chain.append((p.get_name(), vis(p)))
                p = p.get_parent()
            hidden = [n for n, v in chain if v in ("COLLAPSED", "HIDDEN")]
            info["verdeckt durch"] = hidden
            ok = ok and vis(loot) not in ("COLLAPSED", "HIDDEN") and par is not None and not hidden and size.x > 10
        print(f"{TAG} {label}: {info}")
        if not ok:
            err(f"{label}: Kistenfach nicht zu sehen {info}")
        close()
    return f


SEQ = [("Werkbank", [open_station("Workbench")]), ("Lagerfeuer", [open_station("Campfire")]), ("Herstellen von Hand", [hand]),
       ("Werkbank → Ring Berufe", [open_station("Workbench"), ring_berufe]), ("Kiste direkt zweimal", [])]
STEPS, t = [], 4.0
for name, pre in SEQ:
    for fn in pre:
        STEPS.append((t, fn)); t += 1.5
    if pre:
        STEPS.append((t, close)); t += 1.0
    STEPS.append((t, open_chest)); t += 1.5
    STEPS.append((t, check(f"nach {name}"))); t += 1.0
STEPS.append((t, None))


def tick(dt_):
    st["t"] += dt_
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(hh)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
        return
    tt, fn = STEPS[st["i"]]
    if st["t"] < tt:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
hh = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
