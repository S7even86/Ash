import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
o=""
for d in ARGS:
    for a in unreal.EditorAssetLibrary.list_assets(d, recursive=True, include_folder=False):
        n=a.split(".")[0]
        ad=unreal.EditorAssetLibrary.find_asset_data(n)
        if str(ad.asset_class_path.asset_name) not in ("Blueprint","WidgetBlueprint"): continue
        try:
            bp=unreal.load_asset(n)
            for gn,g in bt_dsl.graphs(bp).items():
                ks=BT.find_nodes(g,"")
                if len(ks)>1200: o+="uebersprungen %s %s\n"%(n,gn); continue
                for k,i in zip(ks,BT.get_node_infos(ks)):
                    if any(w in str(i.type_id) for w in ("LoadGameFromSlot","SicherLaden","DoesSaveGameExist")): o+="%s | %s | %s\n"%(n,gn,k.get_name())
        except Exception as e: o+="ERR %s %s\n"%(n,e)
open(OUT,"w").write(o); print(o)
