import unreal
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
cid = str(cdo.call_method("CharakterNeu", ("Pruefung",)))
opt = unreal.GameplayStatics.load_game_from_slot("SAVE_LocalData", 0)
ch = unreal.GameplayStatics.load_game_from_slot("CHAR_" + cid, 0)
print("PROBE ret", cid)
print("PROBE file", ch is not None and str(ch.get_editor_property("CharacterId")) == cid, "name", ch and str(ch.get_editor_property("CharacterName")), "nr", ch and ch.get_editor_property("SaveNr"))
print("PROBE opt", str(opt.get_editor_property("AshCurrentCharacter")) == cid, [str(k) for k in opt.get_editor_property("AshCharacters").keys()])
print("PROBE laden", cdo.call_method("CharakterLaden", ()))
