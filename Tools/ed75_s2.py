import unreal
o=""
for p in unreal.ObjectIterator(unreal.Pawn):
    n=p.get_path_name()
    if "Default__" in n or "TRASH" in n or "L_AshWorld" not in n: continue
    try: ctl=p.get_controller()
    except Exception: ctl=None
    o+="PAWN %s ctl=%s loc=%s hidden=%s\n"%(n.split(":")[-1],ctl.get_name() if ctl else None,p.get_actor_location(),p.is_hidden_ed() if hasattr(p,"is_hidden_ed") else "?")
    try: o+="   owner=%s localctl=%s\n"%(p.get_owner().get_name() if p.get_owner() else None, p.is_locally_controlled())
    except Exception as e: o+="   err %s\n"%e
    for comp in p.get_components_by_class(unreal.SkeletalMeshComponent):
        sm=comp.get_editor_property("skeletal_mesh_asset")
        o+="   SKM %s mesh=%s vis=%s ownerNoSee=%s onlyOwnerSee=%s\n"%(comp.get_name(),sm.get_name() if sm else None,comp.is_visible(),comp.get_editor_property("owner_no_see"),comp.get_editor_property("only_owner_see"))
    for cn,pn in (("BPC_PlayerComponent","first Person View"),):
        for comp in p.get_components_by_class(unreal.ActorComponent):
            if comp.get_class().get_name()=="BPC_PlayerComponent_C":
                for k in ["first Person View","FirstPersonView","first_person_view"]:
                    try: o+="   FPV(%s)=%s\n"%(k,comp.get_editor_property(k)); break
                    except Exception: pass
open(OUT,"w",encoding="utf-8").write(o)
