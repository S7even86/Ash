# Frisch kompilieren und neue Fehler zaehlen: argv = Pakete
import sys, unreal, glob as _g, os as _o
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
for p in sys.argv[1:]:
    b = unreal.load_asset(p); _, n0 = bt_dsl.compile_errors(b.get_name()); BT.compile_blueprint(b, True); f, _ = bt_dsl.compile_errors(b.get_name(), n0)
    print("ED55-CHK", b.get_name(), "neue Fehler:", len(f), [x[-160:] for x in f[:2]])
