import unreal
o=[n for n in dir(unreal.Text) if not n.startswith("_")]
o2=[n for n in dir(unreal.TextLibrary) if "table" in n.lower()]
open(OUT,"w").write(str(o)+"\n"+str(o2)+"\n"+str([n for n in dir(unreal.StringTableLibrary) if not n.startswith("_")]))
