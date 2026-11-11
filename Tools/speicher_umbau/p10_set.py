import unreal
liste = unreal.find_object(None, "/Game/Ash/UI/Menus/WBP_AshPauseMenu.WBP_AshPauseMenu:WidgetTree.Liste")
p10 = [k for k in liste.get_all_children() if k.get_name() == "P10"][0]
p10.set_editor_property("Label", unreal.Text("Create backup"))
sl = p10.slot
sl.set_padding(unreal.Margin(left=0, top=0, right=0, bottom=4))
sl.set_horizontal_alignment(unreal.HorizontalAlignment.H_ALIGN_LEFT)
print("PROBE p10", p10.get_editor_property("Label"), sl.get_editor_property("padding"), sl.get_editor_property("horizontal_alignment"))
