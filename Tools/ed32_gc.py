import unreal
print("ED32", [n for n in dir(unreal.GroomComponent) if not n.startswith("_") and any(k in n.lower() for k in ("lod","force","bias","desc"))])
print("ED32", [n for n in dir(unreal.HairGroupDesc) if not n.startswith("_")][:40])
