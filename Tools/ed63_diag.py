import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib as L
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp, g, by = L.load("/Game/Ash/Core/ThirdPersonCharacter", "EventGraph")
sub={n:v for n,v in by.items() if 21900<=v[1].position.x<=23500 and 4900<=v[1].position.y<=5500}
L.dump(sub, OUT)
