# ed29 (12.11.): Hilfen fuer die Lager-Fixes A1-A15 (Pin-Chirurgie wie ed28_lib, aber fuer beliebige Blueprints/Graphen).
import sys, re, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
LC = "/Game/Ash/Core/Components/BPC_LobbyComponent"
POD = "/Game/Ash/Core/BP_LobbyPod"
WIN = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"
QA = "H:/ASH/Saved/qa/hm"


def nm(pid):
    return re.search(r"(K2Node_\w+)", str(pid.node).rsplit(".", 1)[-1]).group(1)


def load(path, fn):
    b = unreal.load_asset(path)
    g = bt_dsl.graphs(b)[fn]
    alle = BT.find_nodes(g, "")
    by = {k.get_name(): (k, i) for k, i in zip(alle, BT.get_node_infos(alle))}
    return b, g, by


def refresh(g):
    alle = BT.find_nodes(g, "")
    return {k.get_name(): (k, i) for k, i in zip(alle, BT.get_node_infos(alle))}


def conn(p):
    return [(nm(c), c.index_id, "out" if "Output" in str(c.direction) else "in") for c in p.connected_pins]


def dump(by, out):
    with open(out, "w", encoding="utf-8") as f:
        for n, (k, i) in by.items():
            f.write(f"== {n} {i.type_id} @({i.position.x},{i.position.y})\n")
            for p in i.input_pins:
                f.write(f"   in {p.pin_id.index_id} {p.name} <- {conn(p)} val={p.value!r:.60}\n")
            for p in i.output_pins:
                f.write(f"   out {p.pin_id.index_id} {p.name} -> {conn(p)}\n")


def pin(k, name, out=False, idx=None):
    i = BT.get_node_infos([k])[0]
    for p in (i.output_pins if out else i.input_pins):
        if str(p.name) == name and (idx is None or p.pin_id.index_id == idx):
            return p.pin_id
    raise RuntimeError(f"Pin {name} fehlt an {k.get_name()}")


def pins_of(k, name, out=False):
    i = BT.get_node_infos([k])[0]
    return [p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name]


def neu(g, typ, x, y):
    k = BT.create_node(g, typ, unreal.IntPoint(x, y))
    if k is None:
        raise RuntimeError(f"Knoten {typ} nicht angelegt")
    return k


def trenne_alle(k, name, out=False):
    for p in pins_of(k, name, out):
        for c in list(p.connected_pins):
            BT.break_pins(p.pin_id, c)


def ereignis(by, name):
    t = [n for n, (k, i) in by.items() if str(i.type_id) == f"AddEvent|Custom|{name}"]
    if len(t) != 1:
        raise RuntimeError(f"Ereignis {name}: {t}")
    return by[t[0]][0]


def ziel(k, name="then"):
    """Knotenname, an dem der Ausgang `name` von k haengt (genau einer)"""
    c = [x for p in pins_of(k, name, True) for x in p.connected_pins]
    return [nm(x) for x in c]


def fehler_zaehler(b):
    return bt_dsl.compile_errors(b.get_name())[1]
