import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Save/BFL_AshSicher")
_, n0 = bt_dsl.compile_errors(bp.get_name()); BT.compile_blueprint(bp); f, _ = bt_dsl.compile_errors(bp.get_name(), n0)
o = "FEHLER %s\n" % f
for n in ("SicherEinzel", "SicherBeiseite", "SicherLaden"):
    o += str(BT.read_graph_dsl(bt_dsl.graphs(bp)[n]))[:1500] + "\n"
open(OUT, "w", encoding="utf-8").write(o); print(o)
