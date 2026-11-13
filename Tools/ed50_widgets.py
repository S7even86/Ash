# ED50: Widgetbaum von WBP_AshLager lesen (nur lesen).
import unreal
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
wt = bp.get_editor_property("widget_tree")
def walk(w, d=0):
    try:
        extra = ""
        for p in ("slot",):
            s = w.get_editor_property(p)
            extra = s.export_text()[:260] if s else ""
    except Exception as e:
        extra = ""
    print("ED50", "  "*d, w.get_name(), w.get_class().get_name(), extra)
    if isinstance(w, unreal.PanelWidget):
        for c in w.get_all_children():
            walk(c, d+1)
walk(wt.get_editor_property("root_widget"))
for n in ("WeltTitel", "Countdown"):
    w = wt.find_widget(n)
    if w:
        print("ED50", n, w.export_text()[:1500] if hasattr(w,"export_text") else w)
