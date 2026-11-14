import unreal, os, json
pid = os.getpid()
o = {"pid": pid}
for w in unreal.ObjectIterator(unreal.World):
    if w.get_name() != "L_AshWorld":
        continue
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    hud = pc.call_method("BPI_GetMainUI")
    ps = hud.get_editor_property("W_PlayerStats")
    o["hud_ps"] = ps.get_name()
    o["alle_ps"] = [x.get_name() for x in unreal.ObjectIterator(unreal.UserWidget) if x.get_class().get_name() == "W_PlayerStats_C" and not x.get_name().startswith("Default")]
    o["alle_hud"] = [x.get_name() for x in unreal.ObjectIterator(unreal.UserWidget) if x.get_class().get_name() == "W_HUD_C" and not x.get_name().startswith("Default")]
    comp = [c for c in pc.get_components_by_class(unreal.ActorComponent) if "AshEinstellungen" in c.get_class().get_name()]
    o["komp"] = [c.get_name() for c in comp]
    for c in comp:
        o["akku"] = c.get_editor_property("Akku")
open("H:/ASH/Saved/qa/einstellungen/sa_state2_%d.json" % pid, "w").write(json.dumps(o, indent=1))
