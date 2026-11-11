"""GASP-Kopie (G:/UnrealProjects/GASP_Umzug): alle benötigten Wurzelordner in EINEM rename_assets-Aufruf nach /Game/Vendor/GASP/<Ordner>.
Ein einziger Aufruf, damit alle Querverweise in einem Durchgang umgeschrieben werden (04.10.: ordnerweise Moves
im Headless-Lauf zerbrachen Material-Verweise). Redirectors bleiben stehen; danach ResavePackages auf /Game/Vendor/GASP.
Aufruf headless: UnrealEditor-Cmd.exe <GASP.uproject> -run=pythonscript -script="gasp_move_vendor.py" -unattended -nullrhi"""
import unreal

TAG = "ASH-GASP"
# MetaHumans bleibt draußen: Ash hat eigene MetaHumans; die Posen-Assets dort brachen rename_assets ab (11.10.)
ROOTS = ["Audio", "Blueprints", "Characters", "Input", "Misc", "Widgets"]

if "GASP_Umzug" not in unreal.Paths.get_project_file_path():
    raise RuntimeError("nur in der Kopie G:/UnrealProjects/GASP_Umzug laufen lassen")
ar = unreal.AssetRegistryHelpers.get_asset_registry()
ar.search_all_assets(True)
eal = unreal.EditorAssetLibrary
data = []
for root in ROOTS:
    for p in sorted({x.split(".")[0] for x in eal.list_assets(f"/Game/{root}", recursive=True, include_folder=False)}):
        obj = eal.load_asset(p)
        if obj is None:
            unreal.log_warning(f"{TAG} nicht ladbar {p}")
            continue
        new = "/Game/Vendor/GASP/" + p[len("/Game/"):]
        data.append(unreal.AssetRenameData(obj, new.rsplit("/", 1)[0], new.rsplit("/", 1)[1]))
unreal.log_warning(f"{TAG} verschiebe {len(data)} Assets")
try:
    ok = unreal.AssetToolsHelpers.get_asset_tools().rename_assets(data)
except Exception as e:
    ok = False
    unreal.log_warning(f"{TAG} Fehler {e}")
unreal.log_warning(f"{TAG} rename_assets={ok}")
eal.save_directory("/Game/Vendor/GASP", only_if_is_dirty=False, recursive=True)
n = len(eal.list_assets("/Game/Vendor/GASP", recursive=True, include_folder=False))
unreal.log_warning(f"{TAG} {'MOVED' if ok else 'FAILED'} nachher={n}")
