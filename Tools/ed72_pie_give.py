import unreal
w = unreal.EditorLevelLibrary.get_pie_worlds(False)[-1]
pc = unreal.GameplayStatics.get_player_controller(w, 0); pawn = pc.get_controlled_pawn()
o = ""
done = False
for holder in (pc, pawn):
    for c in holder.get_components_by_class(unreal.ActorComponent):
        if hasattr(c, "call_method") and not done:
            try:
                c.call_method("DebugGiveItem", ("Ash_Cloth_Wool_Body", 1)); o += "DebugGiveItem via %s:%s\n" % (holder.get_name(), c.get_name()); done = True
            except Exception as e:
                pass
if not done:
    INVC = unreal.load_class(None, "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent.BPC_PlayerInventoryComponent_C")
    inv = pc.get_component_by_class(INVC) or pawn.get_component_by_class(INVC)
    inv.call_method("Add Item or Drop", ("Ash_Cloth_Wool_Body", 1, unreal.Vector(0, 0, 0))); o += "Add Item or Drop (Ersatz fuer DebugGiveItem)\n"
open(OUT, "w").write(o)
