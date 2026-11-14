import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = bt_dsl.graphs(bp)["EventGraph"]
N={k.get_name():k for k in BT.find_nodes(g,"")}
i=BT.get_node_infos([N["K2Node_CallFunction_7"]])[0]
p=next(p for p in i.input_pins if str(p.name)=="Duration")
o="vorher %s\n"%BT.get_pin_value(p.pin_id)
BT.set_pin_value(p.pin_id, ARGS[0])
BT.compile_blueprint(bp)
o+="nachher %s\nsave %s"%(BT.get_pin_value(p.pin_id), unreal.EditorAssetLibrary.save_loaded_asset(bp,False))
open(OUT,"w").write(o)
