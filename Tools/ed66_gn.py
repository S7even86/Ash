import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
bp = unreal.load_asset("/Game/Ash/UI/W_Inventory")
open(OUT,"w",encoding="utf-8").write("\n".join(sorted(bt_dsl.graphs(bp).keys())))
