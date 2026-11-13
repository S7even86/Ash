# Variantenprobe: argv: Paket, Funktion, Datei mit Varianten (getrennt durch Zeile =====). Schreibt jede, liest zurueck.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset(sys.argv[1]); g = bt_dsl.graphs(b)[sys.argv[2]]
for k, v in enumerate(open(sys.argv[3], encoding="utf-8").read().split("\n=====\n")):
    BT.write_graph_dsl(g, v); d = str(BT.read_graph_dsl(g)); print("ED55-DSL", k, "OK" if len(d) > len(v) * 0.5 else "LEER", d.replace(chr(10), " ")[:260])
