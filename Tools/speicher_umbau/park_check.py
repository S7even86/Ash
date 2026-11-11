import unreal
for slot in ["SAVE_8B0AFC7047F3908033AD7DBB326874BB_PARK_ChA"]:
    ch = unreal.GameplayStatics.load_game_from_slot(slot, 0)
    if ch is None:
        print("PROBE park missing", slot); continue
    inv = ch.get_editor_property("PlayerData").get_editor_property("Inventory")
    print("PROBE park", slot, "class", ch.get_class().get_name(), "id", str(ch.get_editor_property("CharacterId")), "items", sum(1 for it in inv if str(it.get_editor_property("ID")) not in ("None","")))
