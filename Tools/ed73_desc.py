import unreal, json
out=""
def bpp(p): return f"{p}.{p.rsplit('/',1)[1]}"
for p,start,d in ARGS:
    r = unreal.ToolsetRegistry.execute_tool("UMGToolSet.UMGToolSet", "GetWidgetDescription", json.dumps(dict(widgetBlueprint={"refPath": bpp(p)}, startWidget={"refPath": f"{bpp(p)}:WidgetTree.{start}"}, maxDepth=d)))
    out += "## %s %s\n%s\n" % (p,start,str(r.get_value_as_json_string())[:60000] if not str(r.error) else str(r.error))
open(OUT,"w",encoding="utf-8").write(out)
