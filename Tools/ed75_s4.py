import unreal
o=""
for pc in unreal.ObjectIterator(unreal.PlayerController):
    n=pc.get_path_name()
    if "Default__" in n or "L_AshWorld" not in n: continue
    pawn=pc.get_controlled_pawn()
    for k in ["IsProne","Is Knocked","bIsRolling","Movement Mode","bHoldingSprint","Health"]:
        try: o+="%s=%s\n"%(k,pawn.get_editor_property(k))
        except Exception as e: o+="%s err\n"%k
    for comp in pawn.get_components_by_class(unreal.ActorComponent):
        if comp.get_class().get_name()=="BPC_PlayerComponent_C":
            for k in ["is Dead","player Movement Mode","is Swimming","is In Water","is Camera Underwater","is Holding Crouch"]:
                try: o+="PC.%s=%s\n"%(k,comp.get_editor_property(k))
                except Exception as e: o+="%s err\n"%k
    cm=pawn.get_components_by_class(unreal.CharacterMovementComponent)[0]
    o+="movement mode %s\n"%cm.get_editor_property("movement_mode")
    o+="actor hidden %s\n"%pawn.is_hidden_ed() if hasattr(pawn,"is_hidden_ed") else ""
open(OUT,"w",encoding="utf-8").write(o)
