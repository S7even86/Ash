import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib as L
bp, g, by = L.load(ARGS[0], ARGS[1])
L.dump(by, OUT)
