"""Migriert die Liste aus lager_deps.py vom Lager nach Ash. Ash muss geschlossen sein.
Aufruf: ue_remote.py "lager_migrate.py <Pack> <Unterordner>" --project AshLager"""
import subprocess
import sys
import unreal

TAG = "ASH-LAGER"
TARGET = "G:/Game/Ash/Content"


def fail(msg):
    print(f"{TAG} FAILED {msg}")
    raise RuntimeError(msg)


if len(sys.argv) < 3:
    fail("Parameter <Pack> <Unterordner> fehlen")
if not unreal.Paths.get_project_file_path().endswith("AshLager.uproject"):
    fail("läuft nicht im Lager")
tasks = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Get-CimInstance Win32_Process -Filter \"Name='UnrealEditor.exe'\" | Select-Object -ExpandProperty CommandLine"],
                       capture_output=True, text=True).stdout
if "Ash.uproject" in tasks:
    fail("Ash läuft noch – erst schließen")
pack, sub = sys.argv[1], sys.argv[2]
liste = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + f"lager_{pack}_{sub.replace(chr(47), chr(95))}.txt"
with open(liste, encoding="utf-8") as f:
    pkgs = [line.strip() for line in f if line.strip()]
opts = unreal.MigrationOptions()
opts.set_editor_property("prompt", False)
unreal.AssetToolsHelpers.get_asset_tools().migrate_packages(pkgs, TARGET, opts)
print(f"{TAG} MIGRATED {len(pkgs)} Pakete aus {liste} nach {TARGET}")
