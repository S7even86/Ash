import unreal
cdo = unreal.get_default_object(unreal.load_object(None, "/Game/Ash/UI/Menus/BFL_AshMenuDaten.BFL_AshMenuDaten_C"))
out = []
for k, a in (("hm.ch.level_played", ("1", "1 min")), ("hm.ch.last", ("Welt", "1 min"))):
    r = str(cdo.call_method("Fmt", (k, a[0], a[1], "", "", None)))
    out.append("%s %r %s" % (k, r, [hex(ord(c)) for c in r]))
open("H:/ASH/Saved/qa/ui74/_fmt_de.txt", "w", encoding="utf-8").write("\n".join(out))
