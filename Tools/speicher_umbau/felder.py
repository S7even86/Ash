import unreal
s = unreal.GameplayStatics.load_game_from_slot("DefaultServerSave", 0)
v = list(s.get_editor_property("Players Save").values())[0]
print("PROBE felder", [p for p in dir(v) if not p.startswith("_")][:60])
