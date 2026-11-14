import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); N={k.get_name():k for k in alle}
I=lambda n: BT.get_node_infos([N[n]])[0]
P=lambda i,names,out: next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) in names)
a=I("K2Node_AddDelegate_0"); d=I("K2Node_CallFunction_46"); l=I("K2Node_CallFunction_55"); v=I("K2Node_MacroInstance_0")
athen=P(a,("then",),True); dexe=P(d,("execute",),False)
assert [str(x) for x in athen.connected_pins]==[str(x) for x in dexe.connected_pins] or len(athen.connected_pins)==1
nach=list(P(l,("then",),True).connected_pins); vexe=P(v,("exec","execute"),False)
assert len(nach)==1 and nach[0].index_id==vexe.pin_id.index_id
BT.delete_node(N["K2Node_CallFunction_46"]); BT.delete_node(N["K2Node_CallFunction_55"])
BT.connect_pins(athen.pin_id, vexe.pin_id)
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f, _ = bt_dsl.compile_errors(bp.get_name(), n0)
t=str(BT.read_graph_dsl(g)); o="FEHLER %s\n%s"%(f,t[:900])
if not f: o+="\nsave %s"%unreal.EditorAssetLibrary.save_loaded_asset(bp,False)
open(OUT,"w",encoding="utf-8").write(o)
