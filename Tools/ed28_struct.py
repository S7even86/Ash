import sys
sys.path.insert(0, "G:/Game/Tools")
from ed28_lib import *
b, g, by = load("FigurSpeichern")
r = BT.get_node_type_pins(g, "Utilities|Struct|BreakSPlayerCustomization")
print("ED28 pins", [(str(p.name), str(getattr(p, 'type_id', ''))) for p in list(r.output_pins)])
