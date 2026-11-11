import unreal, os
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
cid = cdo.call_method("CharakterNeu", ("Test",))
print("PROBE id", cid)
ch = unreal.GameplayStatics.load_game_from_slot("CHAR_" + str(cid), 0)
print("PROBE file", ch is not None, ch.get_class().get_name() if ch else None)
if ch:
    print("PROBE cid_ok", str(ch.get_editor_property("CharacterId")) == str(cid), "name", str(ch.get_editor_property("CharacterName")), "nr", ch.get_editor_property("SaveNr"), "version", ch.get_editor_property("Version"))
opt = unreal.GameplayStatics.load_game_from_slot("SAVE_LocalData", 0)
print("PROBE opt current ok", str(opt.get_editor_property("AshCurrentCharacter")) == str(cid), "map", [str(k) for k in opt.get_editor_property("AshCharacters").keys()])
res = cdo.call_method("CharakterLaden", ())
print("PROBE laden", res)
