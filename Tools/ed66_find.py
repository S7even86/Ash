import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
ar = unreal.AssetRegistryHelpers.get_asset_registry()
o=""
for a in ar.get_assets_by_path("/Game/Ash/UI", recursive=True):
    n=str(a.asset_name)
    if n in ("W_Inventory","WBP_AshInventory") or "Inventory" in n and n.startswith(("W_","WBP_")): o += "%s\n" % a.package_name
open(OUT,"w",encoding="utf-8").write(o)
