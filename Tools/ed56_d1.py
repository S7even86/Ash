# ED56 Schritt 5: WBP_AshWorlds - "Links" (zurueckgelassene Dinge, braucht den vollen Welt-Stand) nicht mehr je Eintrag in HmDaten, sondern nur fuer die gewaehlte Welt:
# neue Funktion HmLinksNachladen (schreibt Feld 7 des gewaehlten Satzes), in HmZeigen vor dem Aufruf von HmDetail. Play darf nicht laufen. Speichert NICHT.
import re, sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("ED56-D1: Play laeuft")
P = "/Game/Ash/UI/Menus/WBP_AshWorlds"
b = unreal.load_asset(P)
BFLM = "Class|BFLAshMenuDaten|"
NODE = re.compile(r"K2Node_[A-Za-z]+_\d+")


def verb(g):
    ns = BT.find_nodes(g, ""); inf = BT.get_node_infos(ns)
    return len(ns), sum(len(list(p.connected_pins)) for i in inf for p in i.output_pins)


vorher = {k: verb(g) for k, g in bt_dsl.graphs(b).items()}
print("ED56-D1 vorher", vorher)


def F(i):
    return f'(Utilities|Array|Get(acopy) f {i})'


NACH = f"""(fn HmLinksNachladen ()
  ; Feld 7 (zurueckgelassene Dinge) des gewaehlten Satzes aus dem vollen Welt-Stand holen (nur fuer die gewaehlte Welt, nicht je Listeneintrag)
  (bind n (Utilities|Array|Length (Variables|Default|GetRecs)))
  (if (> n 0)
    (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
    (bind f (Utilities|String|ParseIntoArray rec ";" false))
    (bind lk ({BFLM}Links :Key {F(0)} :Stufe (Utilities|String|StringToInteger {F(6)})))
    (Utilities|Array|SetArrayElem (Variables|Default|GetRecs) (Variables|Default|GetAuswahl) (Utilities|String|Append {F(0)} (Utilities|String|Append ";" (Utilities|String|Append {F(1)} (Utilities|String|Append ";" (Utilities|String|Append {F(2)} (Utilities|String|Append ";" (Utilities|String|Append {F(3)} (Utilities|String|Append ";" (Utilities|String|Append {F(4)} (Utilities|String|Append ";" (Utilities|String|Append {F(5)} (Utilities|String|Append ";" (Utilities|String|Append {F(6)} (Utilities|String|Append ";" (Utilities|String|Append lk (Utilities|String|Append ";" (Utilities|String|Append {F(8)} (Utilities|String|Append ";" {F(9)})))))))))))))))))) false)))"""
bt_dsl.ensure_fn(b, "HmLinksNachladen", [])
BT.compile_blueprint(b, True)
print(bt_dsl.write_fn(b, "HmLinksNachladen", [], NACH, muss=("Links", "SetArrayElem", "StringToInteger"))[:160])

gs = bt_dsl.graphs(b)
# 1) HmDaten: Links-Aufruf heraus, Feld 7 bleibt leer
g = gs["HmDaten"]
ns = BT.find_nodes(g, ""); inf = BT.get_node_infos(ns); by = {n.get_name(): (n, i) for n, i in zip(ns, inf)}
L = [(n, i) for n, i in zip(ns, inf) if str(i.type_id).endswith("|Links")]
assert len(L) == 1, f"Links-Knoten in HmDaten: {len(L)}"
ln, li = L[0]
ip = {str(p.name): p for p in li.input_pins}; op = {str(p.name): p for p in li.output_pins}
verbr = list(op["Liste"].connected_pins)
assert len(verbr) == 1, f"Links-Rueckgabe hat {len(verbr)} Verbraucher"
vor = list(ip["execute"].connected_pins); nach = list(op["then"].connected_pins)
assert len(vor) == 1 and len(nach) == 1, (len(vor), len(nach))
BT.break_pins(op["Liste"].pin_id, verbr[0]); BT.set_pin_value(verbr[0], "")
BT.break_pins(vor[0], ip["execute"].pin_id); BT.break_pins(op["then"].pin_id, nach[0]); BT.connect_pins(vor[0], nach[0])
BT.delete_node(ln)
print("ED56-D1 Links aus HmDaten entfernt")
# 2) HmZeigen: HmLinksNachladen vor HmDetail
g = gs["HmZeigen"]
ns = BT.find_nodes(g, ""); inf = BT.get_node_infos(ns)
H = [(n, i) for n, i in zip(ns, inf) if str(i.type_id) == "CallFunction|HmDetail" or str(i.type_id).endswith("|HmDetail")]
assert len(H) == 1, f"HmDetail-Aufrufe in HmZeigen: {len(H)}"
hn, hi = H[0]
hexe = next(p for p in hi.input_pins if str(p.name) == "execute")
quellen = list(hexe.connected_pins); assert len(quellen) >= 1
neu = BT.get_node_infos([BT.create_node(g, "CallFunction|HmLinksNachladen", unreal.IntPoint(int(getattr(hi, "position").x) - 300, int(getattr(hi, "position").y)))])[0] if hasattr(hi, "position") else BT.get_node_infos([BT.create_node(g, "CallFunction|HmLinksNachladen", unreal.IntPoint(0, 0))])[0]
nin = {str(p.name): p for p in neu.input_pins}; nout = {str(p.name): p for p in neu.output_pins}
for q in quellen:
    BT.break_pins(q, hexe.pin_id); BT.connect_pins(q, nin["execute"].pin_id)
BT.connect_pins(nout["then"].pin_id, hexe.pin_id)
print("ED56-D1 HmLinksNachladen vor HmDetail gehaengt")
BT.compile_blueprint(b, True)
nachher = {k: verb(g_) for k, g_ in bt_dsl.graphs(b).items()}
print("ED56-D1 nachher (Knoten, Verbindungen), nur Aenderungen:", {k: (vorher.get(k), v) for k, v in nachher.items() if vorher.get(k) != v})
open("H:/ASH/Saved/qa/hm/ed56_worlds_d1.txt", "w", encoding="utf-8").write("\n".join("#### %s\n%s" % (k, BT.read_graph_dsl(bt_dsl.graphs(b)[k])) for k in ("HmDaten", "HmZeigen", "HmLinksNachladen")))
print("ED56-D1 fertig, nicht gespeichert")
