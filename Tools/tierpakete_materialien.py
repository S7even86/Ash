# AshLager: Fell-Varianten und Farbregler der Tier-Pakete (S7even 30.10.: Gegner sollen nicht gleich aussehen, Nutztiere männlich/weiblich/Kind).
# Listet Materialien mit Vektor-, Zahl- und Textur-Parametern, Modelle und Morph-Ziele. Schreibt Saved/tierpakete_materialien.json.
# Aufruf im offenen Lager: ue_remote.py "G:/Game/Tools/tierpakete_materialien.py" --project AshLager --timeout 30
import json
import unreal

ml = unreal.MaterialEditingLibrary
AR = unreal.AssetRegistryHelpers.get_asset_registry()
ORDNER = ["ForestAnimalsPack", "AnimalVarietyPack", "FarmAnimalsPack", "AnimX", "ROG_Creatures", "Animalia", "SmallAnimalBehaviorSet", "QuadrapedCreatures"]
aus = {}
for o in ORDNER:
    e = {"modelle": [], "materialien": []}
    for a in AR.get_assets_by_path("/Game/Vendor/" + o, recursive=True):
        k = str(a.asset_class_path.asset_name)
        n = str(a.asset_name)
        p = str(a.package_name) + "." + n
        if k == "SkeletalMesh":
            m = unreal.load_asset(p)
            e["modelle"].append({"name": n, "pfad": str(a.package_name), "morphs": len(m.get_all_morph_target_names()) if hasattr(m, "get_all_morph_target_names") else None})
        elif k in ("Material", "MaterialInstanceConstant"):
            m = unreal.load_asset(p)
            if not m:
                continue
            x = {"name": n, "pfad": str(a.package_name).replace("/Game/Vendor/" + o + "/", ""), "art": k}
            try:
                x["vektor"] = [str(v) for v in ml.get_vector_parameter_names(m)]
                x["zahl"] = [str(v) for v in ml.get_scalar_parameter_names(m)]
                x["textur"] = [str(v) for v in ml.get_texture_parameter_names(m)]
            except Exception as f:
                x["fehler"] = str(f)[:80]
            e["materialien"].append(x)
    aus[o] = e
    unreal.SystemLibrary.collect_garbage()
json.dump(aus, open("G:/AshLager/AshLager/Saved/tierpakete_materialien.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("FERTIG")
