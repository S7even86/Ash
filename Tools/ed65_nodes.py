import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
p, gn, filt = ARGS[0], ARGS[1], ARGS[2] if len(ARGS) > 2 else ""
bp = unreal.load_asset(p)
g = bt_dsl.graphs(bp)[gn]
alle = BT.find_nodes(g, "")
infos = BT.get_node_infos(alle)
nm = {}
o = ""
def short(c):
    s = str(c)
    import re
    m = re.search(r'node: "([^"]*)"', s)
    return (m.group(1).rsplit(".",1)[-1] if m else s[:30]) + ":" + (re.search(r'pin_name: "?([^",}]*)', s).group(1) if re.search(r'pin_name: "?([^",}]*)', s) else "")
for k, i in zip(alle, infos):
    t = str(getattr(i, "type_id", ""))
    if filt and filt not in t and filt not in k.get_name(): continue
    o += "%s | %s\n" % (k.get_name(), t[:90])
    for p in i.input_pins:
        o += "    in  %s [%s] <- %s\n" % (p.name, getattr(p, "default_value", ""), [short(c) for c in p.connected_pins][:3])
    for p in i.output_pins:
        o += "    out %s -> %s\n" % (p.name, [short(c) for c in p.connected_pins][:3])
open(OUT, "w").write(o)
