import unreal, os, json
o = {}
for x in unreal.ObjectIterator(unreal.UserWidget):
    c = x.get_class().get_name()
    if c in ("W_HUD_C", "W_PlayerStats_C") and not x.get_name().startswith("Default"):
        d = [x.get_name(), x.get_outer().get_name()]
        if c == "W_PlayerStats_C":
            n = x.get_editor_property("AshLifeNum")
            d.append(n.get_editor_property("render_opacity") if n else None)
        else:
            p = x.get_editor_property("W_PlayerStats"); d.append(p.get_name() if p else None)
            ci = x.get_editor_property("CompassImage"); d.append(str(ci.get_editor_property("visibility")) if ci else None)
        o.setdefault(c, []).append(d)
open("H:/ASH/Saved/qa/einstellungen/sa_state3_%d.json" % os.getpid(), "w").write(json.dumps(o, indent=1))
