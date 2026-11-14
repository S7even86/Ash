import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
out=""
for p in ARGS:
    bp = unreal.load_asset(p); out += "## %s %s\n" % (p, list(bt_dsl.graphs(bp).keys()))
open(OUT,"w",encoding="utf-8").write(out)
