import glob, os, sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED49-FIX3B"
bt_dsl.LOG = max(glob.glob("H:/ASH/Saved/Logs/Ash*.log"), key=os.path.getmtime)
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
print(TAG, "Kompilierfehler", fehler, "Status", bp.get_editor_property("status"))
print(TAG, str(BT.read_graph_dsl(bt_dsl.graphs(bp)["MenueZeigen"]))[:700])
if not fehler and "ERROR" not in str(bp.get_editor_property("status")).upper():
    print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
