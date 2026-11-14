import unreal
o=""
for pc in unreal.ObjectIterator(unreal.PlayerController):
    n=pc.get_path_name()
    if "Default__" in n or "L_AshWorld" not in n: continue
    pawn=pc.get_controlled_pawn()
    for comp in pawn.get_components_by_class(unreal.ActorComponent):
        cn=comp.get_class().get_name()
        if cn=="BPC_PlayerComponent_C":
            o+="PlayerComponent first Person View=%s\n"%comp.get_editor_property("first Person View")
        if cn=="SpringArmComponent":
            o+="boom len=%s socket=%s\n"%(comp.get_editor_property("target_arm_length"),comp.get_editor_property("socket_offset"))
        if cn=="CameraComponent":
            o+="cam rel=%s fov=%s\n"%(comp.get_editor_property("relative_location"),comp.get_editor_property("field_of_view"))
    for comp in pc.get_components_by_class(unreal.ActorComponent):
        if comp.get_class().get_name()=="BPC_SharedActions_C":
            o+="SharedActions bIsFirstPerson=%s\n"%comp.get_editor_property("bIsFirstPerson")
    sk=pawn.get_components_by_class(unreal.SkeletalMeshComponent)[0]
    o+="body vis=%s ownerNoSee=%s hiddenInGame=%s\n"%(sk.is_visible(),sk.get_editor_property("owner_no_see"),sk.get_editor_property("hidden_in_game"))
open(OUT,"w",encoding="utf-8").write(o)
