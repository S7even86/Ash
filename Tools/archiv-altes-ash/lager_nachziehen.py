"""Nachziehen: alle echten Assets (keine Umleitungen), die nach einem abgebrochenen lager_sort_pack noch unter /Game/<Pack>
liegen, in EINEM rename_assets-Aufruf nach /Game/Vendor/<Pack> (Muster gasp_move_vendor.py: ein Durchgang, damit alle
Querverweise zusammen umgeschrieben werden). Umleitungen bleiben stehen; danach ResavePackages auf /Game/Vendor/<Pack>.
Aufruf headless (Lager zu): UnrealEditor-Cmd.exe AshLager.uproject -run=pythonscript -script="G:/Game/Tools/lager_nachziehen.py Pack1 Pack2" -unattended -nullrhi"""
import sys
import unreal

TAG = "ASH-NACHZIEHEN"
eal = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
ar.search_all_assets(True)


def ist_umleitung(pkg):
    ad = eal.find_asset_data(pkg)
    return ad is not None and str(ad.asset_class_path.asset_name) == "ObjectRedirector"


daten, packs = [], sys.argv[1:]
for pack in packs:
    alt = f"/Game/{pack}"
    for p in sorted({x.split(".")[0] for x in eal.list_assets(alt, recursive=True, include_folder=False)}):
        if ist_umleitung(p):
            continue
        obj = eal.load_asset(p)
        if obj is None:
            unreal.log_warning(f"{TAG} nicht ladbar {p}")
            continue
        neu = f"/Game/Vendor/{pack}" + p[len(alt):]
        daten.append(unreal.AssetRenameData(obj, neu.rsplit("/", 1)[0], neu.rsplit("/", 1)[1]))
unreal.log_warning(f"{TAG} verschiebe {len(daten)} Assets aus {packs}")
try:
    ok = unreal.AssetToolsHelpers.get_asset_tools().rename_assets(daten)
except Exception as e:
    ok = False
    unreal.log_warning(f"{TAG} Fehler {e}")
for pack in packs:
    eal.save_directory(f"/Game/Vendor/{pack}", only_if_is_dirty=False, recursive=True)
    n = len({x.split(".")[0] for x in eal.list_assets(f"/Game/Vendor/{pack}", recursive=True, include_folder=False)})
    rest = [p for p in {x.split(".")[0] for x in eal.list_assets(f"/Game/{pack}", recursive=True, include_folder=False)} if not ist_umleitung(p)]
    unreal.log_warning(f"{TAG} {pack}: Vendor={n} echte Reste alt={len(rest)} {rest[:3]}")
unreal.log_warning(f"{TAG} {'MOVED' if ok else 'FAILED'}")
