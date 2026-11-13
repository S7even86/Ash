# ED51 Auftrag 2: Charaktername statt Steam-Name im Chat und in den Untertiteln (Platzhalter [Playername]).
# Knotenchirurgie wie hm_anschluss.py as_name_pc: BFL_AshMenuDaten.AnzeigeName(Standard = bisheriger Name, Controller).
#  - W_Subtitle: GetPlayerName -> AnzeigeName -> ToText
#  - Chat: BPC_ChatSystem_GameStateComponent ist fremd ungespeichert und bleibt unberuehrt; stattdessen ruft BPC_ChatSystem_PlayerControllerComponent.RequestSendMessage
#    statt ReceiveSendRequestfromPlayer (holt den Namen dort per GetPlayerName) die dortige SendMessage(Sender, Message) mit dem Namen aus AnzeigeName auf (gleiche Multicast-Weiterleitung).
# Aufruf: ed51_c.py [speichern]   (Play darf nicht laufen)
import sys
import unreal
sys.argv_ed = list(sys.argv[1:])
sys.argv = [sys.argv[0], "-"]
exec(open("G:/Game/Tools/hm_menue.py", encoding="utf-8").read())
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
TAG = "ED51-C"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
dirty = [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
P_SUB, P_CPC = "/Game/Ash/UI/Dialogue/W_Subtitle", "/Game/Ash/Core/Components/BPC_ChatSystem_PlayerControllerComponent"
ASUB = [t for t in ("AnzeigeName",)]


def pin(i, nm, ausg):
    return next(p for p in (i.output_pins if ausg else i.input_pins) if str(p.name).strip() == nm)


def knoten(g):
    alle = BT.find_nodes(g, "")
    return alle, BT.get_node_infos(alle)


def an_id(g):
    return [t for t in typen(g, "AnzeigeName") if "AshMenuDaten" in t and "Figur" not in t][0]


def exec_einhaengen(g, vor_name, vor_pin):
    """AnzeigeName ist ein Knoten mit Ausfuehrungs-Pins (BFL-Funktion mit Casts): ohne Verdrahtung liefe er nie. Zwischen Quelle vor_pin und dessen Ziel einhaengen."""
    alle, infos = knoten(g)
    an_i = [i for i in infos if "AnzeigeName" in str(i.type_id)][0]
    if list(pin(an_i, "execute", False).connected_pins):
        print(TAG, "Ausfuehrung schon verdrahtet")
        return
    by = {k.get_name(): i for k, i in zip(alle, infos)}
    q = pin(by[vor_name], vor_pin, True)
    ziel = list(q.connected_pins)[0]
    BT.break_pins(q.pin_id, ziel)
    BT.connect_pins(q.pin_id, pin(an_i, "execute", False).pin_id)
    BT.connect_pins(pin(an_i, "then", True).pin_id, ziel)


# ---- 1) Untertitel ----
b = unreal.load_asset(P_SUB)
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([b])
g = bt_dsl.graphs(b)["EventGraph"]
alle, infos = knoten(g)
if any("AnzeigeName" in str(i.type_id) for i in infos):
    print(TAG, "Untertitel schon umgebaut")
else:
    by = {k.get_name(): i for k, i in zip(alle, infos)}
    n13 = by["K2Node_CallFunction_13"]
    assert "GetPlayerName" in str(n13.type_id)
    ctrl_in, name_out = pin(n13, "Controller", False), pin(n13, "Name", True)
    quelle = list(ctrl_in.connected_pins)[0]
    ziele = list(name_out.connected_pins)
    assert len(ziele) == 1, ziele
    neu = BT.get_node_infos([BT.create_node(g, an_id(g), unreal.IntPoint(1400, 900))])[0]
    BT.break_pins(name_out.pin_id, ziele[0])
    BT.connect_pins(quelle, pin(neu, "Controller", False).pin_id)
    BT.connect_pins(name_out.pin_id, pin(neu, "Standard", False).pin_id)
    BT.connect_pins(pin(neu, "Name", True).pin_id, ziele[0])
exec_einhaengen(g, "K2Node_Event_1", "then")
_, n0 = bt_dsl.compile_errors("W_Subtitle")
print(TAG, "Untertitel Status", kompilieren(P_SUB), "Fehler", bt_dsl.compile_errors("W_Subtitle", n0)[0])
print(TAG, [z.strip()[:260] for z in str(BT.read_graph_dsl(g)).splitlines() if "AnzeigeName" in z])
meine.append(P_SUB)

# ---- 2) Chat ----
b = unreal.load_asset(P_CPC)
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([b])
g = bt_dsl.graphs(b)["EventGraph"]
alle, infos = knoten(g)
if any("AnzeigeName" in str(i.type_id) for i in infos):
    print(TAG, "Chat schon umgebaut")
else:
    by = {k.get_name(): (k, i) for k, i in zip(alle, infos)}
    k8, n8 = by["K2Node_CallFunction_8"]
    assert "ReceiveSendRequestfromPlayer" in str(n8.type_id)
    print(TAG, "Pins alt", [(str(p.name), len(list(p.connected_pins))) for p in list(n8.input_pins) + list(n8.output_pins)])
    ex_in = pin(n8, "execute", False)
    von_exec = list(ex_in.connected_pins)[0]
    self_q = list(pin(n8, "self", False).connected_pins)[0]
    ctrl_q = list(pin(n8, "Sender Player Controller", False).connected_pins)[0]
    msg_q = list(pin(n8, "Message", False).connected_pins)[0]
    sm = BT.get_node_infos([BT.create_node(g, "Class|BPCChatSystemGameStateComponent|SendMessage", unreal.IntPoint(1500, 100))])[0]
    gp = BT.get_node_infos([BT.create_node(g, "Class|BFLOnlineSystem|GetPlayerName", unreal.IntPoint(1100, 300))])[0]
    an = BT.get_node_infos([BT.create_node(g, an_id(g), unreal.IntPoint(1300, 300))])[0]
    print(TAG, "Pins SendMessage", [str(p.name) for p in list(sm.input_pins) + list(sm.output_pins)])
    print(TAG, "Pins GetPlayerName", [str(p.name) for p in list(gp.input_pins) + list(gp.output_pins)])
    print(TAG, "Pins AnzeigeName", [str(p.name) for p in list(an.input_pins) + list(an.output_pins)])
    BT.connect_pins(ctrl_q, pin(gp, "Controller", False).pin_id)
    BT.connect_pins(pin(gp, "Name", True).pin_id, pin(an, "Standard", False).pin_id)
    BT.connect_pins(ctrl_q, pin(an, "Controller", False).pin_id)
    BT.connect_pins(von_exec, pin(sm, "execute", False).pin_id)
    BT.connect_pins(self_q, pin(sm, "self", False).pin_id)
    BT.connect_pins(pin(an, "Name", True).pin_id, pin(sm, "Sender", False).pin_id)
    BT.connect_pins(msg_q, pin(sm, "Message", False).pin_id)
    BT.delete_node(k8)
exec_einhaengen(g, "K2Node_DynamicCast_0", "then")
_, n0 = bt_dsl.compile_errors("BPC_ChatSystem_PlayerControllerComponent")
print(TAG, "Chat Status", kompilieren(P_CPC), "Fehler", bt_dsl.compile_errors("BPC_ChatSystem_PlayerControllerComponent", n0)[0])
print(TAG, str(BT.read_graph_dsl(g)))
meine.append(P_CPC)
if "speichern" in sys.argv_ed:
    for p in (P_SUB, P_CPC):
        print(TAG, "gespeichert" if eal.save_asset(p, only_if_is_dirty=False) else "NICHT gespeichert", p)
