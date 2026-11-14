import unreal
o = ""
for c in ("t.MaxFPS", "r.VSync", "t.OverrideFPS", "r.DisplayFPS", "sg.ViewDistanceQuality"):
    try: o += "%s=%s\n" % (c, unreal.SystemLibrary.get_console_variable_float_value(c))
    except Exception as e: o += "%s ERR %s\n" % (c, e)
w = [x for x in unreal.ObjectIterator(unreal.World)][:6]
o += str([(x.get_name()) for x in w]) + "\n"
open("H:/ASH/Saved/qa/ui65/fps_%s.txt" % ("editor" if hasattr(unreal, "ToolsetRegistry") else "sa"), "w").write(o)
