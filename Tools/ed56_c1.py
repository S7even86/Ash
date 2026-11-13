# ED56 Schritt 4: WBP_AshWorlds (HmDaten, HmSortieren, HmLetzte) und WBP_AshSaveRow (StandLadenR): LoadGameFromSlot auf SAV_ServerData -> BFL_AshSicher.KopfStand
# (leichter SAV_ServerData aus dem Kopf). Play darf nicht laufen. Speichert NICHT. Aufruf: ed56_c1.py trocken|echt
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
exec(open("G:/Game/Tools/ed55_lib.py", encoding="utf-8").read())
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("ED56-C1: Play laeuft")
MODUS = (sys.argv[1:] or ["trocken"])[0]
ZIELE = {"/Game/Ash/UI/Menus/WBP_AshWorlds": ("HmDaten", "HmSortieren", "HmLetzte"), "/Game/Ash/UI/Menus/WBP_AshSaveRow": ("StandLadenR",)}


def verb(g):
    ns = BT.find_nodes(g, ""); inf = BT.get_node_infos(ns)
    return len(ns), sum(len(list(p.connected_pins)) for i in inf for p in i.output_pins)


for pfad, fns in ZIELE.items():
    b = unreal.load_asset(pfad); gs = bt_dsl.graphs(b)
    v0 = {f: verb(gs[f]) for f in gs}
    for f in fns:
        g = gs[f]; ks = [k for k in kandidaten(g) if k[2] == "LoadGameFromSlot"]
        print("ED56-C1", pfad.split("/")[-1], f, "Kandidaten", [(k[0].get_name(), k[3], k[5]) for k in ks])
        if MODUS != "echt":
            continue
        for n, i, art, erw, slot, ok in ks:
            ersetze(g, n, i, BFL + "KopfStand", {"execute": "execute", "SlotName": "Slot"}, {"then": "then", "ReturnValue": "Stand"})
    if MODUS == "echt":
        BT.compile_blueprint(b, True)
        v1 = {f: verb(bt_dsl.graphs(b)[f]) for f in bt_dsl.graphs(b)}
        print("ED56-C1 (Knoten, Verbindungen) vorher/nachher je Graph, nur Aenderungen:", {f: (v0[f], v1[f]) for f in v0 if v0[f] != v1[f]})
        for f in fns:
            d = str(BT.read_graph_dsl(bt_dsl.graphs(b)[f]))
            print("ED56-C1", f, "KopfStand:", d.count("KopfStand"), "LoadGameFromSlot:", d.count("LoadGameFromSlot"))
            open("H:/ASH/Saved/qa/hm/ed56_%s_neu.txt" % f, "w", encoding="utf-8").write(d)
print("ED56-C1 fertig", MODUS, "nicht gespeichert")
