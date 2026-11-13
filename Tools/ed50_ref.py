# ED50: Wer verweist auf WAV_Countdown_Stereo? Nur lesen.
import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for n in ["/Game/Ash/Shared/BaseAssets/Audio/Sounds/UI/WAV_Countdown_Stereo"]:
    for r in ar.get_referencers(n, unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True)):
        print("ED50 ref", n.rsplit("/",1)[1], "<-", r)
