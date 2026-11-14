import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = bt_dsl.graphs(bp)["Load Customization"]
vor = len(BT.find_nodes(g, ""))
_, n0 = bt_dsl.compile_errors(bp.get_name())
d = bt_dsl.hook_after(g, "GroomMaterialAusFigur", "CallFunction|KleidungVorschau", pos=(4200, 400))
BT.compile_blueprint(bp)
f, _ = bt_dsl.compile_errors(bp.get_name(), n0)
t = str(BT.read_graph_dsl(g)); i = t.find("KleidungVorschau")
o = "VOR %d NACH %d FEHLER %s\n%s" % (vor, len(BT.find_nodes(g, "")), f, t[max(0,i-200):i+200])
if not f and i >= 0:
    o += "\nsave %s" % unreal.EditorAssetLibrary.save_loaded_asset(bp, False)
print(o); open(OUT,"w",encoding="utf-8").write(o)
