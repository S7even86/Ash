# ED50 Punkt 1+2: Lager-Zaehler gross, danach direkt Ladebild. Koop-Sitzung wie im Lauf ed49_4, Zaehler 3 s per Start Host Countdown, Bilder ed50_c01..bNN alle 0.45 s.
import json, os
QA = "H:/ASH/Saved/qa/hm"
N = int(__import__("sys").argv[1]) if len(__import__("sys").argv) > 1 else 34
START = ("d=unreal.get_default_object(unreal.ULSLoadingScreenSettings)\nprint('HOLD',d.get_editor_property('post_load_hold_time'),d.get_editor_property('minimum_display_time'),d.get_editor_property('fade_out_duration'))\n"
         "unreal.SystemLibrary.execute_console_command(w,'net.AllowPIESeamlessTravel 1')\npc=unreal.GameplayStatics.get_player_controller(w,0)\n"
         "lc=pc.get_component_by_class(unreal.load_class(None,'/Game/Ash/Core/Components/BPC_LobbyComponent.BPC_LobbyComponent_C'))\n"
         "try:\n    lc.call_method('Start Host Countdown',('L_AshWorld',3)); print('COUNTDOWN gestartet')\nexcept Exception as e:\n    print('COUNTDOWN FEHLER',str(e)[:200])")
S = [{"op": "wait", "s": 3}, {"op": "size", "v": "1920x1080"}, {"op": "wait", "s": 2}, {"op": "main", "fn": "KoopAuf"}, {"op": "wait", "s": 3},
     {"op": "seite", "cls": "/Game/Ash/UI/Menus/WBP_AshCoop", "fn": "HmSitzungStart", "args": ["Test World", 4, 1]}, {"op": "wait", "s": 6},
     {"op": "shot", "name": "ed50_c00_lager"}, {"op": "wait", "s": 1.5}, {"op": "py", "code": START}]
for k in range(1, N + 1):
    S += [{"op": "wait", "s": 0.45}, {"op": "shot", "name": "ed50_c%02d" % k}]
S += [{"op": "py", "code": "unreal.SystemLibrary.execute_console_command(w,'net.AllowPIESeamlessTravel 0')"}, {"op": "ende"}]
fs = [f for f in os.listdir(QA + "/ed49_daten") if f.endswith(".sav")]
json.dump({"bps": [], "schritte": S, "reise": True, "vorher": [{"art": "kopie", "von": QA + "/ed49_daten", "dateien": fs}]}, open(QA + "/plan.json", "w", encoding="utf-8"), ensure_ascii=False)
print("Schritte", len(S))
