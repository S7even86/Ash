"""Zeigt die Minikarte im Brushify-Tal das Kartenbild? (05.10., vorher komplett weiß). Play, 10 s warten, dann die Pixel des
Karten-Renderziels RT_Map (ESRPG BP_MapRenderActor) lesen: erwartet farbige Landschaft (nicht weiß, nicht schwarz, nicht
einfarbig). Ergebnis im Editor-Log (ASH-MINIMAP ... PASSED/FAILED).
Aufruf: Tools/run_check.sh "Tools/check_valley_minimap.py" ASH-MINIMAP"""
import unreal

TAG = "ASH-MINIMAP"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
RT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/MapRenderSystem/RT_Map")
st = {"t": 0.0, "done": False}


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def tick(dt):
    # Fehler im Takt nie stehen lassen: ein hängender Callback beendet sonst jedes spätere Play (05.10.)
    try:
        _tick(dt)
    except Exception as e:
        unreal.unregister_slate_post_tick_callback(h)
        unreal.log_warning(f"{TAG} FAILED Fehler {e!r}")
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def _tick(dt):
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
    if not st["done"] and st["t"] > 10:
        w = world()
        px = [unreal.RenderingLibrary.read_render_target_raw_uv(w, RT, u / 6, v / 6) for u in range(1, 6) for v in range(1, 6)]
        lum = [(c.r + c.g + c.b) / 3 for c in px]
        white = sum(1 for c in px if min(c.r, c.g, c.b) > 0.92)
        black = sum(1 for l in lum if l < 0.02)
        spread = max(lum) - min(lum)
        greenish = sum(1 for c in px if c.g >= c.b)
        ok = white < 5 and black < 5 and spread > 0.05 and greenish > 10
        unreal.log_warning(f"{TAG} Rohwerte {[(round(c.r, 3), round(c.g, 3), round(c.b, 3)) for c in px[:6]]}, Format {RT.get_editor_property('render_target_format')}")
        unreal.log_warning(f"{TAG} 25 Pixel: weiß {white}, schwarz {black}, Helligkeit {min(lum):.2f}..{max(lum):.2f}, grünlich {greenish}")
        unreal.log_warning(f"{TAG} {'PASSED' if ok else 'FAILED'}")
        st["done"] = True
        les.editor_request_end_play()
    elif st["done"] and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
