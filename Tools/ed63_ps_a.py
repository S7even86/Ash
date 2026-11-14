import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib as L
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp, g, by = L.load("/Game/Ash/UI/W_PlayerStats", "AshVitalsCore")
br = L.neu(g, "Utilities|FlowControl|Branch", 33900, 300)
iv = L.neu(g, "Utilities|Array|IsValidIndex", 33500, 500)
o=""
for k in (br,iv):
    i=BT.get_node_infos([k])[0]; o+="%s %s: %s\n"%(k.get_name(),i.type_id,[(str(p.name),str(p.type_id)) for p in list(i.input_pins)+list(i.output_pins)])
open(OUT,"w").write(o); print(o)
