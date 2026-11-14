import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in ar.get_assets_by_path("/Game/Ash", recursive=True):
    if str(a.asset_name) in ("BP_CharacterView","BP_LobbyPod"): o+="%s\n"%a.package_name
for p in ["/Game/Ash/Core/BP_LobbyPod"]:
    bp=unreal.load_asset(p)
    gs=bt_dsl.graphs(bp)
    o+="## %s: %s\n"%(p, {k:len(str(BT.read_graph_dsl(v))) for k,v in gs.items()})
    d=str(BT.read_graph_dsl(gs["Apply Armor"])); o+=d[:9000]
open(OUT,"w",encoding="utf-8").write(o)
