import unreal, os
folder = r"H:\ASH\Saved\SaveGames"
for f in sorted(os.listdir(folder)):
    if not f.startswith(("DefaultServerSave","SAVE_")) or not f.endswith(".sav") or "Customization" in f or "LocalData" in f: continue
    slot = f[:-4]
    obj = unreal.GameplayStatics.load_game_from_slot(slot, 0)
    pl = obj.get_editor_property("Players Save")
    try:
        items = list(pl.items())
    except Exception as e:
        print("SCAN2", f, "maptype", type(pl), str(e)[:100]); continue
    for k, v in items:
        try:
            inv = v.get_editor_property("Inventory")
            occ = 0
            for it in inv:
                idv = str(it.get_editor_property("ID"))
                if idv not in ("None", "", "NAME_None"): occ += 1
            print("SCAN2", f, "key", k, "slots", len(inv), "belegt", occ)
        except Exception as e:
            print("SCAN2", f, "key", k, "ERR", str(e)[:160])
