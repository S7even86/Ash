import unreal, os, hashlib
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
opt = unreal.GameplayStatics.load_game_from_slot("SAVE_LocalData", 0)
cid = str(opt.get_editor_property("AshCurrentCharacter"))
path = r"H:\ASH\Saved\SaveGames\CHAR_" + cid + ".sav"
try:
    cdo.call_method("CharakterSchreiben", (None, 5))
    print("PROBE schreiben5 ok")
except Exception as e:
    print("PROBE schreiben err", str(e)[:160])
ch = unreal.GameplayStatics.load_game_from_slot("CHAR_" + cid, 0)
print("PROBE nr after 5", ch.get_editor_property("SaveNr") if ch else None)
try:
    cdo.call_method("CharakterSchreiben", (None, 3))
except Exception as e:
    print("PROBE schreiben3 err", str(e)[:160])
ch = unreal.GameplayStatics.load_game_from_slot("CHAR_" + cid, 0)
print("PROBE nr after 3", ch.get_editor_property("SaveNr") if ch else None)
open(path, "wb").write(b"0123456789")
before = hashlib.md5(open(path, "rb").read()).hexdigest()
print("PROBE laden corrupt", cdo.call_method("CharakterLaden", ()))
after = hashlib.md5(open(path, "rb").read()).hexdigest()
print("PROBE corrupt unchanged", before == after)
