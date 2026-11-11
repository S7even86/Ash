# Prüfung Server-Befehl (Paket 7a Task 1, Plan docs/superpowers/plans/2026-10-04-paket7a-bewegung.md): Ein vom Mitspieler
# ARCHIV (10.10.): die Probe-Funktion AshRpcProbe war nur für den Spike und wurde danach wie geplant entfernt – die Prüfung läuft
# nicht mehr in Tools/pruefrunde.sh. Server-Befehle prüfen heute die Paket-Prüfungen selbst (z. B. check_windows, check_crafting).
# (Client) aufgerufenes Ereignis „Run on Server“ kommt beim Server an. Probe-Teile am Spieler: Funktion AshRpcProbe ruft das
# Server-Ereignis AshServerRpcProbe, das den Zähler AshRpcCount erhöht (nur für den Spike, danach wieder entfernt).
# Aufruf: Tools/run_check.sh Tools/check_server_rpc.py ASH-RPCCHECK   (Editor offen, kein Play)
import unreal

TAG = "ASH-RPCCHECK"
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
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
st = {"t": 0.0, "i": 0, "errs": []}


def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def pawns(w, local):
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(w, PC) if p.is_locally_controlled() == local]


def call_on_client():
    ws = worlds()
    if len(ws) < 2:
        st["errs"].append("nur ein Fenster – Play mit 2 Spielern (Listen Server) nötig")
        return
    pawns(ws[1], True)[0].call_method("AshRpcProbe")
    print(f"{TAG} Client hat AshRpcProbe aufgerufen")


def check():
    if st["errs"]:
        return
    for wi, w in enumerate(worlds()):
        for p in unreal.GameplayStatics.get_all_actors_of_class(w, PC):
            print(f"{TAG} Welt {wi} Figur lokal={p.is_locally_controlled()} Zähler={p.get_editor_property('AshRpcCount')} Rolle={p.get_editor_property('role')}")
    n = pawns(worlds()[0], False)[0].get_editor_property("AshRpcCount")
    print(f"{TAG} Server-Zähler der Mitspieler-Figur nach Client-Aufruf: {n}")
    if n != 1:
        st["errs"].append(f"Server-Zähler {n}, erwartet 1")


STEPS = [(10.0, call_on_client), (11.5, check), (12.0, None)]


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
            for e in st["errs"]:
                print(f"{TAG} FEHLER {e}")
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        st["errs"].append(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
