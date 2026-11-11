"""Animations-Quellen zählen (11.10., Animations-Kapitel): je Ordner unter /Game (bzw. /Game/Vendor/<Pack>) Anzahl
AnimSequence/AnimMontage/BlendSpace und Skelette, dazu alle Animationsnamen. Läuft headless in Lager oder Ash:
UnrealEditor-Cmd <uproject> -run=pythonscript -script="G:/Game/Tools/lager_anim_sources.py" -unattended -nullrhi
Schreibt <Projekt>/Saved/anim_sources.json"""
import collections
import json
import unreal

ar = unreal.AssetRegistryHelpers.get_asset_registry()
ar.search_all_assets(True)
CLS = ["AnimSequence", "AnimMontage", "BlendSpace", "BlendSpace1D", "AimOffsetBlendSpace"]
packs = collections.defaultdict(lambda: {"count": collections.Counter(), "skel": collections.Counter(), "names": []})
for cls in CLS:
    for ad in ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", cls), True):
        path = str(ad.package_name)
        if not path.startswith("/Game/"):
            continue
        parts = path.split("/")
        key = "/".join(parts[:4]) if parts[2] == "Vendor" else "/".join(parts[:3])
        pk = packs[key]
        pk["count"][cls] += 1
        tag = ad.get_tag_value("Skeleton") or ""
        pk["skel"][tag.split(".")[-1].strip("'\"")] += 1
        if cls == "AnimSequence":
            pk["names"].append("/".join(parts[len(key.split("/")):]))
out = {k: {"count": dict(v["count"]), "skel": dict(v["skel"]), "names": sorted(v["names"])} for k, v in packs.items()}
json.dump(out, open(unreal.Paths.project_saved_dir() + "anim_sources.json", "w", encoding="utf-8"), ensure_ascii=False)
unreal.log_warning(f"ASH-ANIMSRC {len(out)} Ordner mit Animationen")
