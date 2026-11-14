import unreal
cdo = unreal.load_object(None, "/Game/Ash/UI/Menus/BFL_AshMenuDaten.Default__BFL_AshMenuDaten_C")
wc = unreal.find_object(None, "/Engine/Transient")
L = "1 Stone Pickaxe, 1 Stone Pickaxe, 1 Stone Hatchet, 3 Palm Leaf"
tests = [("NameE",("1 Stone Pickaxe",)),("NameE",("Cap",)),("ZahlE",("3 Palm Leaf",)),("ZahlE",("Cap",)),("PrefixE",("1 A",)),
 ("ErsterE",(L,0)),("ErsterE",(L,1)),("ErsterE",(L,2)),("SummeE",(L,"Stone Pickaxe",0)),("SummeE",(L,"Palm Leaf",3)),("ArtenE",(L,0)),("BauE",(L,0,0,4))]
o=""
for f,a in tests:
    try: o += "%s%r -> %r\n" % (f, a, cdo.call_method(f, args=(wc,)+a))
    except Exception as e: o += "ERR %s\n" % str(e)[:300]
open(OUT,"w",encoding="utf-8").write(o); print(o)
