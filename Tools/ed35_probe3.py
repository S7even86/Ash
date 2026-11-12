import unreal
print("ED35-P3", [m for m in dir(unreal.GroomComponent) if not m.startswith("_") and any(s in m.lower() for s in ("resource","valid","init","render","visible","lod","bind","group","strand","hair","get_"))][:80])
