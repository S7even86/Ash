import unreal
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
ss = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
o=""
for d in ss.k2_gather_subobject_data_for_blueprint(bp):
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(ss.k2_find_subobject_data_from_handle(d))
    if obj.get_name().startswith("Bottom_GEN_VARIABLE"):
        obj.modify()
        lc=unreal.LightingChannels(); lc.set_editor_property("channel0",False); lc.set_editor_property("channel1",True); lc.set_editor_property("channel2",False)
        obj.set_editor_property("lighting_channels", lc)
        o+="gesetzt %s -> %s\n"%(obj.get_name(), obj.get_editor_property("lighting_channels"))
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
BT.compile_blueprint(bp)
o+="save %s\n"%unreal.EditorAssetLibrary.save_loaded_asset(bp,False)
open(OUT,"w").write(o)
