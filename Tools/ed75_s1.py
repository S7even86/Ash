import unreal
o=""
w=None
for pc in unreal.ObjectIterator(unreal.PlayerController):
    try:
        ww=pc.get_world()
    except Exception as e:
        continue
    if ww is None: continue
    n=pc.get_path_name()
    if "Default__" in n or "TRASH" in n: continue
    o+="PC %s world=%s\n"%(n,ww.get_name())
    w=ww
    pawn=pc.get_controlled_pawn()
    o+="  pawn %s\n"%(pawn.get_path_name() if pawn else None)
    if pawn:
        o+="  pawnloc %s\n"%pawn.get_actor_location()
        for comp in pawn.get_components_by_class(unreal.ActorComponent):
            cn=comp.get_class().get_name()
            if any(s in cn for s in ["BPC_","AC_","Camera","SpringArm"]):
                o+="  COMP %s %s\n"%(comp.get_name(),cn)
    cm=pc.player_camera_manager
    if cm:
        o+="  cam loc %s rot %s fov %s vt=%s\n"%(cm.get_camera_location(),cm.get_camera_rotation(),cm.get_fov_angle(),"")
    for comp in pc.get_components_by_class(unreal.ActorComponent):
        o+="  PCCOMP %s %s\n"%(comp.get_name(),comp.get_class().get_name())
open(OUT,"w",encoding="utf-8").write(o)
