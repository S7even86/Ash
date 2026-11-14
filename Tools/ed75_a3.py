import unreal
o=""
gc=unreal.load_object(None,"/Game/Ash/Core/ThirdPersonCharacter.ThirdPersonCharacter_C")
cdo=unreal.get_default_object(gc)
for k in ["player_view","PlayerView","Player View"]:
    try: o+="%s=%s\n"%(k,cdo.get_editor_property(k))
    except Exception as e: o+="%s err %s\n"%(k,str(e)[:80])
for k in dir(cdo):
    if "view" in k.lower() and not k.startswith("_") and "get_" not in k: o+="attr "+k+"\n"
open(OUT,"w",encoding="utf-8").write(o)
