import sys
sys.path.insert(0, "G:/Game/Tools")
from ed28_lib import *
b, g, by = load("FigurAugenBegrenzen")
for q in ("GetFaceComponent", "GetObjectName", "NotEqualExactly", "ANDBoolean", "NOTBoolean", "GetFace", "IsLocallyControlled", "FigurLaden"):
    r = BT.find_node_types(g, q)
    print("ED28 TYP", q, [str(getattr(x, "type_id", x)) for x in r][:10])
