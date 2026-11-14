import unreal
cdo = unreal.get_default_object(unreal.load_object(None, "/Game/Ash/UI/Menus/BFL_AshMenuDaten.BFL_AshMenuDaten_C"))
w = unreal.GameplayStatics.get_game_instance(unreal.EditorLevelLibrary.get_game_world()) if False else None
r = str(cdo.call_method("Fmt", ("hm.ch.level_played", "1", "1 min", "", "", None)))
open("H:/ASH/Saved/qa/ui74/_fmt_sa.txt", "w", encoding="utf-8").write("%r %s" % (r, [hex(ord(c)) for c in r]))
