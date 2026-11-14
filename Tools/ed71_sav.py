import unreal
o=""
for s in ARGS:
    g=unreal.GameplayStatics.load_game_from_slot(s,0)
    o+="== %s %s\n"%(s, g.get_class().get_name() if g else None)
    if g:
        for p in dir(g):
            if p.startswith("_") or callable(getattr(g,p,None)): continue
            try:
                v=g.get_editor_property(p); o+="  %s = %s\n"%(p,str(v)[:500])
            except Exception: pass
open(OUT,"w",encoding="utf-8").write(o)
