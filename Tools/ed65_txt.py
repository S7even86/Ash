import unreal
def bpp(p): return f"{p}.{p.rsplit('/',1)[1]}"
o=""
for a in ARGS:
    p,n = a.split("::")
    w = unreal.find_object(None, f"{bpp(p)}:WidgetTree.{n}")
    try:
        t = w.get_editor_property("text")
        o += "%s: %r | %s\n" % (n, str(t), [x for x in dir(t) if not x.startswith("_")][:0])
        o += "   export: %s\n" % w.get_editor_property("text").__repr__()
    except Exception as e: o += "%s ERR %s\n" % (n, e)
open(OUT,"w",encoding="utf-8").write(o)
