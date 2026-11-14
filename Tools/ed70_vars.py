import unreal
o=""
for p in ARGS:
    bp=unreal.load_asset(p); c=unreal.get_default_object(bp.generated_class())
    o+="## "+p+"\n"
    for n in ["KleidZeilen","KleidPfade","Zeilen","Masken","Modelle","Pfade","Weiss","BrucheMaske","Bottom","Torso","Feet","LCharacter","Body","Mesh","BodyMesh"]:
        try:
            v=c.get_editor_property(n)
            if isinstance(v,(list,unreal.Array)): o+="%s len=%d first=%s\n"%(n,len(v),[str(x) for x in list(v)[:3]])
            else: o+="%s=%s\n"%(n,v)
        except Exception as e: o+="%s -\n"%n
open(OUT,"w",encoding="utf-8").write(o)
