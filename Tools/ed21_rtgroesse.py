# ed21 (12.11.): BP_CharacterView - Render-Target (RT_CharacterView liegt in .gitignore-Ordner) beim Aufbau auf 1024x2048 stellen.
# Neue Funktion RtGroesse, in LoadCustomization hinter GroomMaterialAusFigur. Aufruf: hm_ue.sh "G:/Game/Tools/ed21_rtgroesse.py [speichern]"
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ED21: Play laeuft")
P = "/Game/Ash/Core/Others/BP_CharacterView"
bp = unreal.load_asset(P)
if len(sys.argv) > 1 and sys.argv[1] == "speichern":
    print("ED21 gespeichert", unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False)); raise SystemExit
code = "(fn RtGroesse ()\n  (Rendering|ResizeRenderTarget2D (Class|SceneCaptureComponent2D|GetTextureTarget (Variables|Default|GetSceneCaptureComponent2D)) 1024 2048))"
print("ED21", bt_dsl.write_fn(bp, "RtGroesse", (), code, muss=("ResizeRenderTarget2D", "GetTextureTarget")))
g = BT.get_graph(bp, "Load Customization")
if "RtGroesse" not in str(BT.read_graph_dsl(g)):
    alle = BT.find_nodes(g, "")
    kn = [k for k, i in zip(alle, BT.get_node_infos(alle)) if "GroomMaterialAusFigur" in str(getattr(i, "type_id", ""))]
    assert len(kn) == 1, len(kn)
    then = next(p for p in BT.get_node_infos(kn)[0].output_pins if str(p.name) == "then")
    assert len(list(then.connected_pins)) == 0
    neu = BT.get_node_infos([BT.create_node(g, "CallFunction|RtGroesse", unreal.IntPoint(4400, 600))])[0]
    BT.connect_pins(then.pin_id, next(p for p in neu.input_pins if str(p.name) in ("execute", "exec")).pin_id)
BT.compile_blueprint(bp)
print("ED21 eingehaengt", "RtGroesse" in str(BT.read_graph_dsl(g)), bt_dsl.compile_errors("BP_CharacterView")[0][-3:])
