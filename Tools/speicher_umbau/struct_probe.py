import unreal
s = unreal.load_asset("/Game/Ash/Core/Structs/S_PlayerSave")
print("PROBE cls", s.get_class().get_name())
print("PROBE attrs", [a for a in dir(s) if not a.startswith('_')][:60])
