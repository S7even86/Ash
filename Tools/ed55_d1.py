# ED55 Punkt 3: Quit / Hauptmenue-Rueckkehr / Reise (servertravel, OpenLevel) laufen ueber BFL_AshSicher.AshAktion (wartet auf den Speicher-Merker). Speichert NICHT.
import sys, re, unreal
sys.path.insert(0, "G:/Game/Tools")
exec(open("G:/Game/Tools/ed55_lib.py", encoding="utf-8").read())
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
TROCKEN = "trocken" in sys.argv
P = sys.argv[1]
b = unreal.load_asset(P); out = []

def hat_travel(byname, pin, tiefe=0):
    """Quelle des Command-Pins enthaelt (rekursiv) das Literal 'servertravel'."""
    if tiefe > 4: return False
    for c in list(pin.connected_pins):
        nm = (re.findall(r"K2Node_[A-Za-z]+_\d+", str(c)) or [""])[-1]
        if nm not in byname: continue
        for q in byname[nm][1].input_pins:
            if "servertravel" in str(getattr(q, "value", "")).lower(): return True
            if hat_travel(byname, q, tiefe + 1): return True
    return False

for gn, g in bt_dsl.graphs(b).items():
    ns = BT.find_nodes(g, ""); infs = BT.get_node_infos(ns); byname = {n.get_name(): (n, i) for n, i in zip(ns, infs)}
    for n, i in zip(ns, infs):
        t = str(i.type_id); ip = {str(p.name): p for p in i.input_pins}; op = {str(p.name): p for p in i.output_pins}
        if t == "Game|QuitGame":
            plan = ({"execute": "execute", "SpecificPlayer": "PC"}, {"then": "then"}, {"Art": "0"})
        elif t == "Game|OpenLevel(byName)" or t == "Game|OpenLevel":
            plan = ({"execute": "execute", "LevelName": "LevelName", "Options": "Optionen"}, {"then": "then"}, {"Art": "1"})
        elif t == "Development|ExecuteConsoleCommand" and hat_travel(byname, ip["Command"]):
            plan = ({"execute": "execute", "Command": "Befehl", "SpecificPlayer": "PC"}, {"then": "then"}, {"Art": "2"})
        else:
            continue
        out.append(f"{gn}: {t} {n.get_name()} pins={list(ip)} -> AshAktion Art {plan[2]['Art']}")
        if not TROCKEN:
            imap = {k: v for k, v in plan[0].items() if k in ip}
            omap = {k: v for k, v in plan[1].items() if k in op}
            ersetze(g, n, i, BFL + "AshAktion", imap, omap, plan[2])
if not TROCKEN:
    BT.compile_blueprint(b, True)
    print("ED55-D1 Fehler", bt_dsl.compile_errors(b.get_name())[0][-3:])
open("H:/ASH/Saved/qa/hm/ed55_d1_%s.txt" % b.get_name(), "w", encoding="utf-8").write("\n".join(out))
print("ED55-D1", b.get_name(), len(out), "Stellen", "(trocken)" if TROCKEN else "")
