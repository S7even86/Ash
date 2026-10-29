# Prüfung Schlaf-Übergang (03.10.2026, Befund S7even: „Die Nacht vergeht“ steht auch beim Einloggen).
# Play mit 2 Fenstern auf L_AshTests_V2. Geprüft:
#   - In den ersten 8 s nach dem Start (Einloggen) ist die Abblende in keinem Fenster sichtbar (Deckkraft 0).
#   - Legen sich um 22 Uhr alle hin, wird das Bild in beiden Fenstern schwarz (Deckkraft > 0,9) und danach wieder klar.
# Aufruf: Tools/run_check.sh Tools/check_sleep_fade.py ASH-SLEEPFADECHECK   (Editor offen, kein Play). Speichert nichts.
import json
import unreal

TAG = "ASH-SLEEPFADECHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)
fade_cls = unreal.load_asset("/Game/Ash/UI/WBP_AshSleepFade").generated_class()
char_cls = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
fat_cls = unreal.load_asset("/Game/Ash/Systems/Survival/AC_AshFatigue").generated_class()
st = {"t": 0.0, "max_start": 0.0, "seen": 0, "dark": [], "after": [], "errs": [], "done": False}


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def opacities():
    out = []
    for w in worlds():
        ws = [x for x in unreal.ObjectIterator(fade_cls) if x.get_world() == w and not x.get_name().startswith("Default__")]
        out.append(max([x.get_render_opacity() for x in ws if x.is_in_viewport()] or [0.0]))
    return out


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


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
    t = st["t"]
    if st["done"]:
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    try:
        if not worlds():
            return
        if t < 8.0:
            o = opacities()
            st["seen"] += 1
            st["max_start"] = max([st["max_start"]] + o)
        elif "slept" not in st:
            print(f"{TAG} Start: höchste Deckkraft in den ersten 8 s {st['max_start']:.2f} ({st['seen']} Messungen)")
            if st["max_start"] > 0.01:
                err(f"Abblende beim Einloggen sichtbar (Deckkraft bis {st['max_start']:.2f}), erwartet 0")
            unreal.SystemLibrary.execute_console_command(worlds()[0], "ke * SetTimeOfDay 22")
            st["slept"] = t + 1.0
        elif "lay" not in st and t > st["slept"]:
            for c in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], char_cls):
                c.get_component_by_class(fat_cls).call_method("ToggleSleep", (None, 1.0))
            st["lay"] = t
        elif "lay" in st and t > st["lay"] + 2.0 and not st["dark"]:
            st["dark"] = opacities()
            print(f"{TAG} beim Schlafen: Deckkraft {[round(x, 2) for x in st['dark']]}")
            if min(st["dark"]) < 0.9:
                err(f"beim Schlafen nicht schwarz in allen Fenstern ({st['dark']})")
        elif st["dark"] and t > st["lay"] + 8.0:
            st["after"] = opacities()
            print(f"{TAG} danach: Deckkraft {[round(x, 2) for x in st['after']]}")
            if max(st["after"]) > 0.01:
                err(f"nach dem Übergang noch Abblende ({st['after']})")
            st["done"] = True
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["done"] = True
        les.editor_request_end_play()


# 2 verbundene Fenster nur für den Lauf (S7even stellt für Koop auf Standalone – dann sind die Fenster nicht verbunden; 10.10.)
CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
