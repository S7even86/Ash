import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib as L
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
bp, g, by = L.load(ARGS[0], ARGS[1])
start = ARGS[2]; tiefe = ARGS[3]
seen = {start}; front=[start]
for _ in range(tiefe):
    nxt=[]
    for n in front:
        k,i = by[n]
        for p in list(i.input_pins)+list(i.output_pins):
            for c in L.conn(p):
                if c[0] not in seen and c[0] in by: seen.add(c[0]); nxt.append(c[0])
    front=nxt
sub={n:by[n] for n in seen}
L.dump(sub, OUT); print("ok",len(sub))
