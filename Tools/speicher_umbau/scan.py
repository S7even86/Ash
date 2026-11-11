import unreal, os
folder = r"H:\ASH\Saved\SaveGames"
for f in sorted(os.listdir(folder)):
    if not f.endswith(".sav"): continue
    slot = f[:-4]
    try:
        obj = unreal.GameplayStatics.load_game_from_slot(slot, 0)
        if obj is None:
            print("SCAN", f, "None"); continue
        cname = obj.get_class().get_name()
        pl = obj.get_editor_property("Players Save") if cname.startswith("SAV_ServerData") else None
        n = len(pl) if pl is not None else -1
        print("SCAN", f, cname, "entries", n)
    except Exception as e:
        print("SCAN", f, "ERR", str(e)[:120])
