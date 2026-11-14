# Knoten- und Verbindungszahlen je Graph (vorher/nachher-Vergleich); ARGS = [Pfad,...], OUT = Datei
import unreal, json
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
erg = {}
for p in ARGS:
    bp = unreal.load_asset(p)
    d = {}
    for g in BT.list_graphs(bp):
        infos = BT.get_node_infos(BT.find_nodes(g, ""))
        verb = sum(len(list(pin.connected_pins)) for ni in infos for pin in list(ni.input_pins))
        d[g.get_name()] = [len(infos), verb]
    erg[p.rsplit("/", 1)[1]] = d
json.dump(erg, open(OUT, "w", encoding="utf-8"), indent=0, sort_keys=True)
print("ok", {k: len(v) for k, v in erg.items()})
