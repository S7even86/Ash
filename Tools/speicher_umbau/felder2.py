import unreal, re
ds = unreal.GameplayStatics.load_game_from_slot("DefaultServerSave", 0)
e = [v for k, v in ds.get_editor_property("Players Save").items()][0]
t = e.export_text()
print("PROBE namen", sorted(set(re.findall(r"([A-Za-z]+)_\d+_[0-9A-F]{32}=", t)))[:60])
for n in ("RespawnPoint", "Respawn Building", "RespawnBuilding", "Position", "Location"):
    try: print("PROBE", n, e.get_editor_property(n))
    except Exception as ex: print("PROBE kein", n)
