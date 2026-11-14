import unreal
def bpp(p): return f"{p}.{p.rsplit('/', 1)[1]}"
S = "/Game/Ash/UI/Menus/WBP_AshSaveWindow"
o = ""
for n in ("FrageJa", "FrageNein", "KnopfLaden", "KnopfLoeschen", "KnopfZurueck"):
    w = unreal.find_object(None, f"{bpp(S)}:WidgetTree.{n}")
    if not w: o += n + " fehlt\n"; continue
    st = w.get_editor_property("widget_style")
    nb = st.get_editor_property("normal")
    o += "%s normal tint=%s draw=%s\n" % (n, nb.get_editor_property("tint_color"), nb.get_editor_property("draw_as"))
    try:
        o += "   bg=%s style_class=%s\n" % (w.get_editor_property("background_color"), "")
    except Exception as e: pass
for n in ("FrageJaText", "FrageNeinText", "LadenText", "KnopfLadenText"):
    w = unreal.find_object(None, f"{bpp(S)}:WidgetTree.{n}")
    if w: o += "%s color=%s text=%s\n" % (n, w.get_editor_property("color_and_opacity"), w.get_editor_property("text"))
open(OUT, "w", encoding="utf-8").write(o); print(o)
