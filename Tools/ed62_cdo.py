import unreal, json
b=unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSettings")
c=unreal.get_default_object(b.generated_class())
d={n:[str(x) if n not in("DTab","DStd") else int(x) for x in c.get_editor_property(n)] for n in ("DTab","DKey","DLabel","DWerte","DStd","DText","ReiterNamen")}
json.dump(d,open(OUT,"w",encoding="utf-8"),ensure_ascii=False,indent=0)
