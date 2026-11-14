import unreal, json
out=""
def bpp(p): return f"{p}.{p.rsplit('/',1)[1]}"
def nm(x): return x["refPath"].rsplit(".",1)[1] if isinstance(x, dict) else "-"
for p in ARGS:
    r = unreal.ToolsetRegistry.execute_tool("UMGToolSet.UMGToolSet", "GetWidgets", json.dumps(dict(widgetBlueprint={"refPath": bpp(p)})))
    v = json.loads(str(r.get_value_as_json_string()))
    v = json.loads(v) if isinstance(v, str) else v
    ws = v.get("widgets") or v.get("returnValue",{}).get("widgets") or []
    out += "## %s (%d)\n" % (p, len(ws))
    out += " | ".join("%s:%s<%s%s" % (nm(w["widget"]).replace("WidgetTree.",""), w["widgetClassPath"]["refPath"].rsplit(".",1)[1][:6], nm(w["parent"]).replace("WidgetTree.",""), "*" if w.get("bIsVariable") else "") for w in ws) + "\n"
open(OUT,"w",encoding="utf-8").write(out)
