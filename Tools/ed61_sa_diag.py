import unreal
out=[]
a = unreal.find_object(None, "/Game/Ash/World/Maps/L_AshLobby.L_AshLobby:PersistentLevel.BP_LobbyPod2_1")
def b():
    for c in a.get_components_by_class(unreal.SkinnedMeshComponent):
        if c.get_name()=="Bottom":
            m=c.get_editor_property("skinned_asset"); return m.get_path_name() if m else None
out.append("vor "+str(b()))
try: a.call_method("UnterhoseSichern", ()); out.append("call ok")
except Exception as e: out.append("call ERR "+str(e)[:200])
out.append("nach "+str(b()))
open("H:/ASH/Saved/qa/ui61/sa_diag.txt","w").write("\n".join(out)); print("ok")
