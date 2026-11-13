# ED54 Punkt 3: Meldung bei falscher Spielversion im Play pruefen: das Engine-Ereignis NetworkError (OutdatedClient) wird am Spielinstanz-Objekt ausgeloest,
# danach laedt L_AshLobby neu (servertravel), W_LobbyMenu ruft HmVersionMeldung -> W_Notification. Zweiter Durchgang mit ConnectionLost: keine Meldung.
import json, sys
QA = "H:/ASH/Saved/qa/hm"
TYP = sys.argv[1] if len(sys.argv) > 1 else "OUTDATED_CLIENT"
AUSLOESEN = """gi = unreal.GameplayStatics.get_game_instance(w)
print('Klasse', gi.get_class().get_name(), 'Merker vorher', gi.get_editor_property('AshVersionFehler'))
ok = False
for name in ('HandleNetworkError', 'EventNetworkError', 'NetworkError'):
    try:
        gi.call_method(name, (unreal.NetworkFailure.%s, False)); ok = True; print('Ereignis ausgeloest ueber', name); break
    except Exception as e:
        print('Aufruf', name, 'FEHLER', str(e)[:120])
print('Merker nachher', gi.get_editor_property('AshVersionFehler'))
pc = unreal.GameplayStatics.get_player_controller(w, 0)
unreal.SystemLibrary.execute_console_command(w, 'servertravel L_AshLobby?listen', pc)
""" % TYP
ZAEHLE = """N = unreal.load_asset('/Game/Ash/UI/W_Notification').generated_class()
ns = unreal.WidgetLibrary.get_all_widgets_of_class(w, N, False)
gi = unreal.GameplayStatics.get_game_instance(w)
print('Meldungen', len(ns), [(n.get_editor_property('Notification').get_text() if hasattr(n.get_editor_property('Notification'), 'get_text') else str(n.get_editor_property('Notification'))) for n in ns], 'Merker', gi.get_editor_property('AshVersionFehler'))
"""
S = [{"op": "wait", "s": 3}, {"op": "size", "v": "1920x1080"}, {"op": "wait", "s": 2}, {"op": "py", "code": ZAEHLE},
     {"op": "py", "code": AUSLOESEN}, {"op": "wait", "s": 8}, {"op": "py", "code": ZAEHLE}, {"op": "shot", "name": "ed54_version_" + TYP.lower()}, {"op": "wait", "s": 2}, {"op": "py", "code": ZAEHLE}]
json.dump({"bps": [], "schritte": S}, open(QA + "/plan.json", "w", encoding="utf-8"), ensure_ascii=False)
print("Schritte", len(S))
