# ed31: Widget-Baeume W_Inventory und WBP_AshLager lesen (nur lesen).
import unreal
P = ["/Game/Ash/UI/W_Inventory", "/Game/Ash/UI/Menus/WBP_AshMenuItem", "/Game/Ash/UI/Menus/WBP_AshMenuBand"]
for p in P: unreal.load_asset(p)
for w in unreal.ObjectIterator(unreal.Widget):
    pn = w.get_path_name()
    if ":WidgetTree" not in pn or "TRASH" in pn or "_C:" in pn.split("WidgetTree")[0] or not any(pn.startswith(k + ".") for k in P):
        continue
    ex = ""
    if isinstance(w, (unreal.TextBlock,)):
        f = w.get_editor_property("font")
        ex = " text=%r size=%s" % (str(w.get_editor_property("text"))[:40], f.size)
    try: ex += " vis=%s" % str(w.get_editor_property("visibility")).split(".")[-1]
    except Exception: pass
    print("ED31B", pn.split(".")[0].split("/")[-1], w.get_class().get_name(), w.get_name(), ex)
