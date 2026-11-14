exec(open("G:/Game/Tools/ed73_a_echt.py", encoding="utf-8").read().split("import sys\nmode")[0])
import re
c = code("HmEchtNeu")
c = re.sub(r"\(\|BPI_GameInstance_(\w+)", lambda m: "(Class|BPIGameInstance|BPIGameInstance" + m.group(1) + "(Message)", c)
g = bt_dsl.graphs(bp).get("HmEchtNeu")
o=""
# schrittweise: Zeilen kuerzen
lines = c.split("\n")
def versuch(txt):
    for k in BT.find_nodes(g, ""):
        if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name(): BT.delete_node(k)
    BT.write_graph_dsl(g, txt)
    return len(BT.find_nodes(g, ""))
# Kopf bis Ende der for-Schleife-Anfang
for n in range(9, len(lines)+1):
    txt = "\n".join(lines[:n]) + ")"*0
    # Klammern ausgleichen
    d = txt.count("(") - txt.count(")")
    try:
        o += "%d Zeilen -> Knoten %s\n" % (n, versuch(txt + ")"*d))
    except Exception as e:
        o += "%d EXC %s\n" % (n, str(e)[:200])
open(OUT,"w",encoding="utf-8").write(o)
