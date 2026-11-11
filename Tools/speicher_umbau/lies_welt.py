import unreal
for slot in ("SAVE_8B0AFC7047F3908033AD7DBB326874BB",):
    sv = unreal.GameplayStatics.load_game_from_slot(slot, 0)
    ps = sv.get_editor_property("Players Save")
    print("PROBE Schluessel", [str(k) for k in ps.keys()])
    for k, v in ps.items():
        print("PROBE", str(k), v.get_editor_property("Respawn Point"))
    print("PROBE UidZuChar", dict(sv.get_editor_property("AshUidZuChar")), "SaveNr", dict(sv.get_editor_property("AshCharSaveNr")))
print("PROBE done")
