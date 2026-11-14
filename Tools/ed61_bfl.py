import unreal
bp=unreal.load_asset("/Game/Ash/Core/Libraries/BFL_Ash")
cdo=unreal.get_default_object(bp.generated_class())
out=[]
for n in ["DefaultTorso","DefaultBottom","DefaultBoots"]:
    try: out.append(n+" = "+str(cdo.get_editor_property(n)))
    except Exception as e: out.append(n+" ERR "+str(e))
open(OUT,"w").write("\n".join(out)); print("ok")
