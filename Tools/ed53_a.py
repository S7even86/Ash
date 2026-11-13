# ED53 Punkt 1: HmGrenze nicht mehr am EventTick, sondern am Ende von HmFuellen (Liste gefuellt). Play darf nicht laufen.
import sys
import unreal
sys.argv = [sys.argv[0], "-"]
exec(open("G:/Game/Tools/hm_menue.py", encoding="utf-8").read())
exec(open("G:/Game/Tools/ed52_lib.py", encoding="utf-8").read())
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
TAG = "ED53-A"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
print(TAG, "ungespeichert vorher:", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
for bpp in (P_WORLDS, P_CH):
    bp = unreal.load_asset(bpp)
    nm = bpp.rsplit("/", 1)[1]
    # 1) aus dem Tick nehmen
    eg = BT.get_graph(bp, "EventGraph")
    hs = [x for x in e52_knoten(eg, "|HmGrenze") if "AddEvent" not in str(x[1].type_id)]
    for n, i in hs:
        ein = next(p for p in i.input_pins if str(p.name) in ("execute", "exec"))
        aus = next(p for p in i.output_pins if str(p.name) == "then")
        quellen = list(ein.connected_pins); ziele = list(aus.connected_pins)
        for q in quellen:
            BT.break_pins(ein.pin_id, q)
        for z in ziele:
            BT.break_pins(aus.pin_id, z)
        for q in quellen:
            for z in ziele:
                BT.connect_pins(q, z)
        BT.delete_node(n)
    print(TAG, nm, "Tick-Aufrufe entfernt", len(hs))
    # 2) ans Ende von HmFuellen
    g = BT.get_graph(bp, "HmFuellen")
    if [x for x in e52_knoten(g, "|HmGrenze")]:
        print(TAG, nm, "Fuellen schon"); 
    else:
        fl = [x for x in e52_knoten(g, "") if "ForLoop" in str(x[1].type_id) or "ForEach" in str(x[1].type_id)]
        print(TAG, nm, "Schleife", [(str(i.type_id), [str(p.name) for p in i.output_pins]) for n, i in fl])
        n, i = fl[0]
        comp = next(p for p in i.output_pins if str(p.name).lower() in ("completed", "complete"))
        nk = BT.get_node_infos([BT.create_node(g, "CallFunction|HmGrenze", unreal.IntPoint(1400, 0))])[0]
        BT.connect_pins(comp.pin_id, next(p for p in nk.input_pins if str(p.name) in ("execute", "exec")).pin_id)
        print(TAG, nm, "Fuellen eingehaengt")
    BT.compile_blueprint(bp, True)
    meine.append(bpp)
    print(TAG, nm, kompilieren(bpp))
speichern()
print(TAG, "ungespeichert nachher:", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
