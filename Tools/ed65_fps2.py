import unreal
o = ""
for t in unreal.ObjectIterator(unreal.TextBlock):
    try:
        s = str(t.get_editor_property("text"))
    except Exception: continue
    if "FPS" in s.upper() or "MS" in s.upper() and len(s) < 14:
        o += "%s | %s | vis=%s\n" % (t.get_path_name()[:200], s, t.get_editor_property("visibility"))
if hasattr(unreal, "ToolsetRegistry"): o = "(Editor)\n"
open("H:/ASH/Saved/qa/ui65/fps2_%s.txt" % ("editor" if hasattr(unreal, "ToolsetRegistry") else "sa"), "w").write(o)
