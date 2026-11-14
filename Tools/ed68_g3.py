import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
bp=unreal.load_asset(ARGS[0]); print(list(bt_dsl.graphs(bp).keys()))
