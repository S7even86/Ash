import unreal, sys
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
for p in ["/Game/Ash/Characters/Player/Figur/BP_AshEditorFigur","/Game/Ash/Core/BP_LobbyPod"]:
    bp=unreal.load_asset(p)
    print("ED42",p[-16:],sorted(bt_dsl.graphs(bp)))
    sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); lib=unreal.SubobjectDataBlueprintFunctionLibrary
    print("ED42 komp",[ (lib.get_object(lib.get_data(h)).get_name()) for h in sds.k2_gather_subobject_data_for_blueprint(bp) if lib.get_object(lib.get_data(h))])
