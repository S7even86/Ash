# Messsonde (nur lesen): zeichnet 12 s lang alle 0,1 s PressTime/LastUseTime des Wasser-Bauteils und Durst der eigenen Figur auf
# (für „E halten füllt nicht“). Aufruf: ue_remote.py G:/Game/Tools/probe_water_press.py --timeout 30
import unreal

TAG = "ASH-WPRESS"
WATER = unreal.load_asset("/Game/Ash/Systems/Water/AC_AshWater").generated_class()
w = unreal.EditorLevelLibrary.get_pie_worlds(False)[0]
ch = unreal.GameplayStatics.get_player_controller(w, 0).get_controlled_pawn()
wc = ch.get_component_by_class(WATER)
st = {"t": 0.0, "last": None, "n": 0}


def tick(dt):
    st["t"] += dt
    cur = (round(wc.get_editor_property("PressTime"), 2), round(wc.get_editor_property("LastUseTime"), 2),
           round(ch.get_editor_property("Thirst"), 1))
    if cur != st["last"]:
        print(f"{TAG} t={st['t']:.1f}s Spielzeit {unreal.GameplayStatics.get_time_seconds(w):.2f}: PressTime {cur[0]}, LastUse {cur[1]}, Durst {cur[2]}")
        st["last"] = cur
    if st["t"] > 60.0:
        unreal.unregister_slate_post_tick_callback(h)
        print(f"{TAG} Ende")


h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} läuft 60 s")
