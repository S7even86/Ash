import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
d = str(BT.get_graph_dsl_docs())
import re
i = d.find("IsValid"); print(len(d)); print(d[:200])
for m in re.finditer("Valid", d): print("...", d[max(0,m.start()-300):m.start()+400].replace("\n","|")); break
