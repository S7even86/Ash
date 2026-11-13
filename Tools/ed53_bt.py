import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
out=[n for n in dir(BT) if ("var" in n.lower() or "flag" in n.lower() or "prop" in n.lower()) and not n.startswith("_")]
for n in list(out):
    if "variable" in n.lower(): out.append(n+" :: "+str(getattr(BT,n,BT).__doc__)[:400].replace("\n"," "))
open("H:/ASH/Saved/qa/hm/ed53_bt.txt","w",encoding="utf-8").write("\n".join(out)); print("ED53-BT")
