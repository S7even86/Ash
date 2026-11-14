import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
o=""
for p in ARGS:
    bp=unreal.load_asset(p); o+=p+": "+str(list(bt_dsl.graphs(bp).keys()))+"\n"
open(OUT,"w",encoding="utf-8").write(o)
