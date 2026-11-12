import sys, re, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
def nm(pid):
    return re.search(r"(K2Node_\w+)", str(pid.node).rsplit(".", 1)[-1]).group(1)
def load(fn):
    b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
    g = bt_dsl.graphs(b)[fn]
    alle = BT.find_nodes(g, "")
    infos = BT.get_node_infos(alle)
    by = {k.get_name(): (k, i) for k, i in zip(alle, infos)}
    return b, g, by
def conn(p):
    return [(nm(c), c.index_id, "out" if "Output" in str(c.direction) else "in") for c in p.connected_pins]
def show(by, name):
    k, i = by[name]
    print("ED28 ==", name, str(i.type_id))
    for p in i.input_pins:
        print("ED28   in", p.pin_id.index_id, str(p.name), conn(p), repr(p.value)[:60])
    for p in i.output_pins:
        print("ED28   out", p.pin_id.index_id, str(p.name), conn(p))

def dump(by, out, exec_only=False):
    f = open(out, "w", encoding="utf-8")
    for n, (k, i) in by.items():
        f.write(f"== {n} {i.type_id}\n")
        for p in i.input_pins:
            f.write(f"   in {p.pin_id.index_id} {p.name} <- {conn(p)} val={p.value!r:.50}\n")
        for p in i.output_pins:
            f.write(f"   out {p.pin_id.index_id} {p.name} -> {conn(p)}\n")
    f.close()


def pin(k, name, out=False, idx=None):
    i = BT.get_node_infos([k])[0]
    for p in (i.output_pins if out else i.input_pins):
        if str(p.name) == name and (idx is None or p.pin_id.index_id == idx):
            return p.pin_id
    raise RuntimeError(f"Pin {name} fehlt an {k.get_name()}")


def neu(g, typ, x, y):
    return BT.create_node(g, typ, unreal.IntPoint(x, y))


def trenne_alle(k, name, out=False):
    i = BT.get_node_infos([k])[0]
    for p in (i.output_pins if out else i.input_pins):
        if str(p.name) == name:
            for c in list(p.connected_pins):
                BT.break_pins(p.pin_id, c)
