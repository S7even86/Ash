import unreal, os
opt = unreal.GameplayStatics.load_game_from_slot("SAVE_LocalData", 0)
print("PROBE cur", str(opt.get_editor_property("AshCurrentCharacter")))
print("PROBE map", [str(k) for k in opt.get_editor_property("AshCharacters").keys()])
for f in os.listdir(r"H:\ASH\Saved\SaveGames"):
    if f.startswith("CHAR_"):
        ch = unreal.GameplayStatics.load_game_from_slot(f[:-4], 0)
        print("PROBE file", f, "id", str(ch.get_editor_property("CharacterId")), "name", str(ch.get_editor_property("CharacterName")), "nr", ch.get_editor_property("SaveNr"))
