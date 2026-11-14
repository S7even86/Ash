import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
orig=open("H:/ASH/Saved/qa/ui71/ka_orig.txt",encoding="utf-8").read()
cur=str(BT.read_graph_dsl(bt_dsl.graphs(bp)["KleidungAnlegen"]))
o="orig_len=%d cur_len=%d\n"%(len(orig),len(cur))
if len(orig)>200 and len(cur)<100:
    d=bt_dsl.write_fn(bp,"KleidungAnlegen",[],orig,muss=["SetSkinnedAssetAndUpdate"])
    o+="same_as_orig=%s\n"%(d.strip()==orig.strip())
open(OUT,"w").write(o)
