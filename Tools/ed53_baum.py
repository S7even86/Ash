import unreal
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshMainMenu")
out=[]
wt = bp.get_editor_property("widget_tree") if hasattr(bp,"get_editor_property") else None
for w in unreal.WidgetLibrary.get_all_widgets_of_class if False else []: pass
def walk(w, d=0):
    s = "  "*d + w.get_name()+" "+w.get_class().get_name()
    if isinstance(w, unreal.Image):
        b = w.get_editor_property("brush")
        s += " IMG="+str(b.get_editor_property("resource_object"))
    out.append(s)
    if isinstance(w, unreal.PanelWidget):
        for c in w.get_all_children(): walk(c, d+1)
try:
    root = wt.get_editor_property("root_widget"); walk(root)
except Exception as e:
    out.append("ERR "+str(e))
open("H:/ASH/Saved/qa/hm/ed53_baum.txt","w",encoding="utf-8").write("\n".join(out)); print("ED53-BAUM", len(out))
