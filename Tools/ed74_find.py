exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
import json
ARG = ARGS
bp = unreal.load_asset(ARG[0])
o = ""
for n, g in bt_dsl.graphs(bp).items():
    d = str(BT.read_graph_dsl(g))
    for l in d.split("\n"):
        if any(s in l for s in ARG[1:]): o += "%s: %s\n" % (n, l[:1500])
print(o)
