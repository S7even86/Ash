import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
for p in ["/Game/Ash/Characters/Player/ThirdPersonCharacter","/Game/ThirdPerson/Blueprints/ThirdPersonCharacter"]:
    pass
ar=unreal.AssetRegistryHelpers.get_asset_registry()
for n in ["ThirdPersonCharacter","BPC_SPFP_PlayerComponent","BPC_PlayerComponent","GM_Ash","BP_AshGameMode"]:
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine","Blueprint")):
        if str(a.asset_name)==n: o+="%s -> %s\n"%(n,a.package_name)
open(OUT,"w",encoding="utf-8").write(o)
