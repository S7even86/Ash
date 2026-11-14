# ed65 Befund 18 Rest: Weltname in der Detailansicht (WBP_AshWorlds.DName) kuerzt mit Ellipsis statt zu ueberlaufen.
import unreal
S = "/Game/Ash/UI/Menus/WBP_AshWorlds"
w = unreal.find_object(None, f"{S}.WBP_AshWorlds:WidgetTree.DName")
w.set_editor_property("auto_wrap_text", False)
w.set_editor_property("text_overflow_policy", unreal.TextOverflowPolicy.ELLIPSIS)
print("ok")
