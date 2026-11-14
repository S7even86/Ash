import unreal
o=""
for p in ARGS:
    bp=unreal.load_asset(p)
    wt=bp.get_editor_property("widget_tree") if hasattr(bp,"get_editor_property") else None
    def walk(w,d):
        global o
        o+="  "*d+"%s [%s]"%(w.get_name(),w.get_class().get_name())
        try:
            s=w.slot
            if s: o+=" slot=%s"%s.get_class().get_name()
        except Exception: pass
        o+="\n"
        try:
            for i in range(w.get_children_count()):
                walk(w.get_child_at(i),d+1)
        except Exception: pass
    o+="### "+p+"\n"
    walk(wt.root_widget,0)
open(OUT,"w",encoding="utf-8").write(o)
