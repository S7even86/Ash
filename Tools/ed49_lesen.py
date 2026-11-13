# ED49: Blueprint-Graphen lesen (nur lesen). Plan: H:/ASH/Saved/qa/hm/ed49_lesen.json = [{"bp": pfad, "teil": ["name",...] oder []}]  -> ed49_lesen_<bpname>.txt
import json
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ED49: Play laeuft")
for e in json.load(open("H:/ASH/Saved/qa/hm/ed49_lesen.json", encoding="utf-8")):
    bp = unreal.load_asset(e["bp"])
    out = []
    for g in BT.list_graphs(bp):
        n = str(g)
        if e.get("teil") and not any(t in n for t in e["teil"]):
            out.append(";;;; GRAPH(uebersprungen) " + n)
            continue
        out.append(";;;; GRAPH " + n)
        try:
            out.append(str(BT.read_graph_dsl(g)))
        except Exception as ex:
            out.append("EXC " + str(ex)[:200])
    open("H:/ASH/Saved/qa/hm/ed49_lesen_%s.txt" % e["bp"].rsplit("/", 1)[1], "w", encoding="utf-8").write("\n".join(out))
    print("ED49 ok", e["bp"], len(out))
