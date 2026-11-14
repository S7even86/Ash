# ed65 Befund 20: Reiter mit Fenstermodus/Aufloesung/VSync heisst EN "Display" (nicht "HUD").
import unreal
S = "/Game/Ash/UI/Menus/WBP_AshSettings"
w = unreal.find_object(None, f"{S}.WBP_AshSettings:WidgetTree.Reiter1Text")
w.set_editor_property("text", unreal.TextLibrary.text_from_string_table("/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI", "set.tab_display"))
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
BT.compile_blueprint(unreal.load_asset(S))
print(str(w.get_editor_property("text")))
