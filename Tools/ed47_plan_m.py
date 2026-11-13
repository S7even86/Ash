import json,sys
steps=[{"op":"wait","s":1.5},{"op":"size","v":"1280x720"},{"op":"wait","s":4},{"op":"yaw","v":0}]
for pv in (0,-45,-89):
    steps+=[{"op":"pitch","v":pv},{"op":"wait","s":1.5},{"op":"kette"}]
steps+=[{"op":"ende"}]
json.dump({"schritte":steps},open("H:/ASH/Saved/qa/hm/ed47_plan.json","w"))
