# Vergleich Glasflasche (02.11.): die acht Wikinger-Flaschen und ihre Farbtextur fensterlos aus dem Lager holen, für Tools/blender/render_flaschen.py.
# Ziel: Tools/blender/out/flaschen_viking/. Ändert nichts im Lager.
# Aufruf: UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript
#         -script="G:/Game/Tools/lager_flaschen_export.py" -unattended -nullrhi
import os

import unreal

TAG = "ASH-FLASCHE"
QUELLE = "/Game/Vendor/HouseForge_01/Viking_Village_Props/"
OUT = "G:/Game/Tools/blender/out/flaschen_viking"
os.makedirs(OUT, exist_ok=True)


def export(pfad, datei, opt=None):
    task = unreal.AssetExportTask()
    task.set_editor_property("object", unreal.load_asset(pfad))
    task.set_editor_property("filename", f"{OUT}/{datei}")
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_identical", True)
    task.set_editor_property("prompt", False)
    if opt:
        task.set_editor_property("options", opt)
    ok = unreal.Exporter.run_asset_export_task(task)
    unreal.log_warning(f"{TAG} {datei}: {'ok' if ok else 'FEHLER'}")


opt = unreal.FbxExportOption()
opt.set_editor_property("collision", False)
opt.set_editor_property("level_of_detail", False)
for n in ("01a", "01b", "02a", "02b", "03a", "03b", "04a", "04b"):
    export(f"{QUELLE}Meshes/Props/BottleKit/SM_Bottle_{n}", f"SM_Bottle_{n}.fbx", opt)
export(f"{QUELLE}Textures/TX_BottleKit_01a/T_BottleKit_01a_A", "T_BottleKit_01a_A.tga")
