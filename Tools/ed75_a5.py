import unreal
o=""
gc=unreal.load_object(None,"/Game/Ash/Core/Components/BPC_PlayerComponent.BPC_PlayerComponent_C")
cdo=unreal.get_default_object(gc)
for k in ["bFirstPersonView","bFirstPerson","FirstPerson","first_person","b_first_person_view","FirstPersonView_0"]:
    try: o+="CDO %s=%s\n"%(k,cdo.get_editor_property(k))
    except Exception as e: o+="err %s\n"%k
try:
    t=cdo.export_text()
    o+=t[:3000]
except Exception as e: o+="noexport %s"%e
open(OUT,"w",encoding="utf-8").write(o)
