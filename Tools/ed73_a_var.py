import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset("/Game/Ash/Core/Save/SAV_AshKopf")
o=""
for v in BT.list_variables(bp):
    o+=str(v)[:200]+"\n"
open(OUT,"w",encoding="utf-8").write(o)
