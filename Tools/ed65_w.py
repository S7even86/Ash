import unreal
def bpp(p): return f"{p}.{p.rsplit('/',1)[1]}"
o=""
for a in ARGS:
    p,n = a.split("::")
    w = unreal.find_object(None, f"{bpp(p)}:WidgetTree.{n}")
    o += "## %s %s %s\n" % (p.rsplit('/',1)[1], n, w)
    if not w: continue
    for pr in ("overflow_policy","auto_wrap_text","justification","wrap_text_at","visibility"):
        try: o += "%s=%s\n" % (pr, w.get_editor_property(pr))
        except Exception as e: o += pr+" ERR\n"
    s = w.slot
    o += "slot %s\n" % s
    try: o += "size=%s halign=%s valign=%s pad=%s\n" % (s.get_editor_property("size"), s.get_editor_property("horizontal_alignment"), s.get_editor_property("vertical_alignment"), s.get_editor_property("padding"))
    except Exception as e: o += "slot ERR %s\n" % e
open(OUT,"w",encoding="utf-8").write(o)
