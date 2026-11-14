import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
o=""
for p in ["/Game/Ash/Characters","/Game/Ash/UI","/Game/Ash/Core"]:
    for a in ar.get_assets_by_path(p, recursive=True):
        n=str(a.asset_name).lower()
        if any(k in n for k in ["preview","vorschau","kleidung","underwear","bruche","figur","portrait"]) and not n.startswith(("t_","tex","sk_","skm","a_")):
            o += "%s %s\n" % (a.package_name, a.asset_class_path.asset_name)
open(OUT,"w",encoding="utf-8").write(o)
