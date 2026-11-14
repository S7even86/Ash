import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
for n in ["/Game/Ash/Core/Components/BPC_SPFP_PlayerComponent.BPC_SPFP_PlayerComponent","/Game/Ash/Core/ThirdPersonCharacter.ThirdPersonCharacter"]:
    bp=unreal.load_object(None,n)
    o+="== %s\n"%n
    try:
        for v in BT.list_variables(bp): o+=" V %s\n"%str(v)[:150]
    except Exception as e: o+=" err %s\n"%e
    try:
        for g in BT.list_graphs(bp): o+=" G %s\n"%str(g)[-80:]
    except Exception as e: o+=" err %s\n"%e
open(OUT,"w",encoding="utf-8").write(o)
