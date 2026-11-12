import unreal
pk = "/Game/Ash/UI/W_Notification"
unreal.load_asset(pk)
for n in ("Border_0", "Image_153", "NotificationName", "Notification", "CanvasPanel_0"):
    o = unreal.find_object(None, "%s.W_Notification:WidgetTree.%s" % (pk, n))
    print("ED31C", n, o.get_class().get_name())
    for pr in ("brush", "brush_color", "content_color_and_opacity", "font", "color_and_opacity", "shadow_offset", "shadow_color_and_opacity", "padding", "visibility", "text"):
        try: print("ED31C  ", n, pr, str(o.get_editor_property(pr))[:260].replace(chr(10), " "))
        except Exception: pass
    sl = getattr(o, "slot", None)
    try: print("ED31C  slot", n, o.get_editor_property("slot").export_text()[:200])
    except Exception: pass
