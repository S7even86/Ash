import unreal
ST_ID = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"
liste = unreal.find_object(None, "/Game/Ash/UI/Menus/WBP_AshPauseMenu.WBP_AshPauseMenu:WidgetTree.Liste")
p10 = [k for k in liste.get_all_children() if k.get_name() == "P10"][0]
p10.set_editor_property("Label", unreal.TextLibrary.text_from_string_table(ST_ID, "pause.backup"))
print("PROBE label", p10.get_editor_property("Label"))
