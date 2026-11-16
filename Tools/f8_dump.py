import unreal
def fmt(v):
    try:
        if isinstance(v, unreal.Margin): return "M(%g,%g,%g,%g)"%(v.left,v.top,v.right,v.bottom)
        if isinstance(v, unreal.SlateChildSize): return "S(%g,%s)"%(v.value,str(v.size_rule).split(".")[-1].split(":")[0])
        if isinstance(v, unreal.Vector2D): return "(%g,%g)"%(v.x,v.y)
    except Exception: pass
    return str(v).split(".")[-1].split(":")[0] if "<" in str(v) else str(v)
o=""
PW=["override_width","override_height","min_desired_width","min_desired_height","max_desired_width","max_desired_height","width_override","height_override"]
PS=["padding","size","horizontal_alignment","vertical_alignment","layout_data"]
import json
def bpp(p): return f"{p}.{p.rsplit('/',1)[1]}"
def nm(x): return x["refPath"].rsplit(".",1)[1].replace("WidgetTree.","") if isinstance(x, dict) else "-"
def dump1(w, name, par):
    global o
    o+="%s [%s] <- %s"%(name,w.get_class().get_name(),par)
    s=w.slot
    if s:
        for k in PS:
            try:
                v=s.get_editor_property(k)
                if k=="layout_data":
                    a=v.get_editor_property("anchors"); off=v.get_editor_property("offsets")
                    o+=" LD[a=(%g,%g,%g,%g) off=%s al=%s]"%(a.minimum.x,a.minimum.y,a.maximum.x,a.maximum.y,fmt(off),v.get_editor_property("alignment"))
                else: o+=" %s=%s"%(k,fmt(v))
            except Exception: pass
    for k in PW:
        try: o+=" %s=%s"%(k,w.get_editor_property(k))
        except Exception: pass
    for k in ["font","text"]:
        try:
            v=w.get_editor_property(k)
            if k=="font": o+=" fs=%s"%v.size
            else: o+=" T=%r"%str(v)[:30]
        except Exception: pass
    o+=chr(10)
for p in ARGS:
    r = unreal.ToolsetRegistry.execute_tool("UMGToolSet.UMGToolSet", "GetWidgets", json.dumps(dict(widgetBlueprint={"refPath": bpp(p)})))
    v = json.loads(str(r.get_value_as_json_string())); v = json.loads(v) if isinstance(v, str) else v
    ws = v.get("widgets") or v.get("returnValue",{}).get("widgets") or []
    o+="### "+p+chr(10)
    for x in ws:
        n=nm(x["widget"]); w=unreal.find_object(None, f"{bpp(p)}:WidgetTree.{n}")
        if w: dump1(w,n,nm(x["parent"]))
open(OUT,"w",encoding="utf-8").write(o)
