import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
ar = unreal.AssetRegistryHelpers.get_asset_registry()
o=""
for a in ar.get_assets_by_path("/Game/Ash", recursive=True):
    n=str(a.asset_name)
    if str(a.asset_class_path.asset_name)=="WidgetBlueprint" and any(k in n.lower() for k in ["equip","slot","inventory","armor","ausrust","paper"]): o+="%s\n"%a.package_name
open(OUT,"w",encoding="utf-8").write(o)
