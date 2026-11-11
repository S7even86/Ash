"""Zählt Material-Instanzen mit leeren Textur-Parametern (Zeichen der kaputten Migration 04.10.: Wert None) in Packs.
Aufruf (ohne Editor-Fenster): UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="G:/Game/Tools/scan_broken_mis.py Pack1 Pack2 ..."
Ausgabe als Warnung (im Kommandozeilen-Log sichtbar): ASH-MISCAN <Pack>: <kaputt>/<gesamt> ..."""
import sys
import unreal

ar = unreal.AssetRegistryHelpers.get_asset_registry()
for pack in sys.argv[1:]:
    root = f"/Game/Vendor/{pack}"
    ar.scan_paths_synchronous([root], True)
    mis = [a for a in ar.get_assets_by_path(root, recursive=True) if str(a.asset_class_path.asset_name) == "MaterialInstanceConstant"]
    broken = []
    for a in mis:
        mi = unreal.load_asset(str(a.package_name))
        if mi and any(t.parameter_value is None for t in mi.texture_parameter_values):
            broken.append(str(a.asset_name))
    unreal.log_warning(f"ASH-MISCAN {pack}: {len(broken)}/{len(mis)} mit leerem Textur-Parameter {broken[:8]}")
