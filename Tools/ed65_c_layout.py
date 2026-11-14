# ed65 Befund 6/18: Zeile "Links/Traegt": Beschriftung fest, Wert fuellt Rest, rechtsbuendig, Ellipsis statt Ueberlauf.
import unreal
def bpp(p): return f"{p}.{p.rsplit('/',1)[1]}"
o = ""
for a in ARGS:
    p, lab, val = a.split("::")
    wl = unreal.find_object(None, f"{bpp(p)}:WidgetTree.{lab}")
    wv = unreal.find_object(None, f"{bpp(p)}:WidgetTree.{val}")
    if not wl or not wv:
        o += "FEHLT %s\n" % a; continue
    wl.slot.set_editor_property("size", unreal.SlateChildSize(value=1.0, size_rule=unreal.SlateSizeRule.AUTOMATIC))
    wv.slot.set_editor_property("size", unreal.SlateChildSize(value=1.0, size_rule=unreal.SlateSizeRule.FILL))
    wv.set_editor_property("justification", unreal.TextJustify.RIGHT)
    wv.set_editor_property("auto_wrap_text", False)
    wv.set_editor_property("text_overflow_policy", unreal.TextOverflowPolicy.ELLIPSIS)
    # Abstand zwischen Beschriftung und Wert
    m = wl.slot.get_editor_property("padding"); m.right = max(m.right, 12.0); wl.slot.set_editor_property("padding", m)
    o += "ok %s\n" % a
open(OUT, "w").write(o); print(o)
