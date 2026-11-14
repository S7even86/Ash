# Sucht Text in der DSL aller Blueprints unter den Ordnern ARGS[0] (Liste), Muster ARGS[1] (Liste), schreibt Treffer (Asset, Graph, Zeile).
import sys, unreal, re
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
ar = unreal.AssetRegistryHelpers.get_asset_registry()
ordner, muster = ARGS
o = ""
n = 0
for d in ordner:
    for a in ar.get_assets_by_path(d, recursive=True):
        if str(a.asset_class_path.asset_name) not in ("Blueprint", "WidgetBlueprint"): continue
        try:
            bp = unreal.load_asset(str(a.package_name))
            gs = bt_dsl.graphs(bp)
        except Exception as e:
            continue
        n += 1
        for gn, g in gs.items():
            try: dsl = str(BT.read_graph_dsl(g))
            except Exception: continue
            for z in dsl.split("\n"):
                for m in muster:
                    if m in z:
                        o += "%s :: %s :: %s\n" % (str(a.asset_name), gn, z.strip()[:260]); break
open(OUT, "w", encoding="utf-8").write("gescannt %d\n" % n + o)
