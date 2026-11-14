import unreal, os, json
pid = os.getpid()
o = {"pid": pid}
for w in unreal.ObjectIterator(unreal.World):
    if w.get_name() != "L_AshWorld":
        continue
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    hud = pc.call_method("BPI_GetMainUI")
    ps = hud.get_editor_property("W_PlayerStats")
    for n in ("AshLifeNum", "AshLife", "AshStam", "AshHotName"):
        try:
            x = ps.get_editor_property(n)
            o[n] = [str(x.get_editor_property("visibility")), x.get_editor_property("render_opacity")]
            try:
                o[n].append(str(x.get_editor_property("text")))
            except Exception:
                pass
        except Exception as e:
            o[n] = "ERR " + str(e)[:80]
    o["Kompass"] = str(hud.get_editor_property("CompassImage").get_editor_property("visibility"))
    # alle Textbloecke mit Text 100
    gef = []
    for t in unreal.ObjectIterator(unreal.TextBlock):
        try:
            if str(t.get_editor_property("text")) == "100":
                gef.append([t.get_name(), t.get_outer().get_name(), str(t.get_editor_property("visibility")), t.get_editor_property("render_opacity")])
        except Exception:
            pass
    o["text100"] = gef
open("H:/ASH/Saved/qa/einstellungen/sa_state_%d.json" % pid, "w").write(json.dumps(o, indent=1))
