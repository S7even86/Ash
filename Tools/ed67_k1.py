import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Characters/Player/Kleidung/AC_AshKleidung")
gs = bt_dsl.graphs(bp)
o = "GRAPHS " + ", ".join(gs.keys()) + "\n"
for k in gs:
    d = str(BT.read_graph_dsl(gs[k]))
    o += "\n=== %s (%d)\n%s\n" % (k, len(d), d[:3500])
open(OUT,"w",encoding="utf-8").write(o)
