import sys
sys.path.insert(0, "G:/Game/Tools")
from ed28_lib import *
b, g, by = load("FigurAnwenden")
for n in ("K2Node_IfThenElse_8","K2Node_CallFunction_50","K2Node_CallFunction_52"):
    show(by, n)
