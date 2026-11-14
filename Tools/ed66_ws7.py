exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSettings")
g = bt_dsl.graphs(bp)["EventGraph"]
d = BT.read_graph_dsl(g)
import re
o = ""
i = d.find("IsValidIndex")
while i>=0:
    o += d[max(0,i-300):i+500]+"\n-----\n"; i = d.find("IsValidIndex", i+500)
try: o += "\nERR " + str(bt_dsl.compile_errors("WBP_AshSettings"))
except Exception as e: o += "\nerr-fn "+str(e)
open(OUT,"w",encoding="utf-8").write(o)
