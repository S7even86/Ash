# ED50 Punkt 2: W_LobbyMenu.OnHosted ohne Abblenden zu Schwarz und ohne Siegel-Akteure (das Ladebild des Plugins soll direkt folgen). Behalten: ToggleBlendHUD(false).
# Speichert NUR W_LobbyMenu. Kein Play.
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED50-B"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ED50: Play laeuft")
P = "/Game/Ash/UI/Lobby/W_LobbyMenu"
bp = unreal.load_asset(P)
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); inf = BT.get_node_infos(alle)
by = {k.get_name(): (k, i) for k, i in zip(alle, inf)}
ev = next(v for n, v in by.items() if "AddEvent|Custom|OnHosted" in str(v[1].type_id))
# Teilgraph ab OnHosted einsammeln
idx = {}
for n, (k, i) in by.items():
    for p in list(i.input_pins) + list(i.output_pins):
        idx[p.pin_id.export_text()] = n
names, todo = set(), [ev[0].get_name()]
while todo:
    n = todo.pop()
    if n in names:
        continue
    names.add(n)
    for p in by[n][1].output_pins:
        for c in p.connected_pins:
            t = idx.get(c.export_text())
            if t and t != n:
                todo.append(t)
fade = next(n for n in names if "FadeScreenToBlack" in str(by[n][1].type_id))
tog = next(n for n in names if str(by[n][1].type_id).endswith("|ToggleBlendHUD"))
print(TAG, "Teilgraph", sorted(names), "fade", fade, "tog", tog)
ev_then = next(p for p in ev[1].output_pins if str(p.name) == "then")
fade_in = next(p for p in by[fade][1].input_pins if str(p.name) in ("execute", "exec"))
fade_then = next(p for p in by[fade][1].output_pins if str(p.name) == "then")
tog_in = next(p for p in by[tog][1].input_pins if str(p.name) in ("execute", "exec"))
BT.break_pins(ev_then.pin_id, fade_in.pin_id)
BT.break_pins(fade_then.pin_id, tog_in.pin_id)
BT.connect_pins(ev_then.pin_id, tog_in.pin_id)
rest = names - {ev[0].get_name(), tog}
for n in rest:
    BT.delete_node(by[n][0])
print(TAG, "geloescht", sorted(rest))
BT.compile_blueprint(bp)
print(TAG, "Status", str(bp.get_editor_property("status")))
d = str(BT.read_graph_dsl(bt_dsl.graphs(bp)["EventGraph"]))
i0 = d.find("Custom|OnHosted")
print(TAG, "DSL", d[i0:i0 + 300].replace("\n", " | "))
fehler, _ = bt_dsl.compile_errors("W_LobbyMenu", 0)
print(TAG, "Kompilierfehler", fehler[-3:])
if "ERROR" in str(bp.get_editor_property("status")).upper():
    raise RuntimeError("ED50-B: kompiliert nicht, NICHT speichern")
print(TAG, "gespeichert" if unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False) else "NICHT gespeichert")
