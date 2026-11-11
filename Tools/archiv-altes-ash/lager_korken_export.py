# Glasflasche (02.11.): Korken der Piratenflasche und seine Farbtextur fensterlos aus dem Lager holen, für Tools/blender/render_flaschen_symbole.py.
# Ziel: Tools/blender/out/flaschen_kandidaten/. Ändert nichts im Lager.
# Aufruf: UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript
#         -script="G:/Game/Tools/lager_korken_export.py" -unattended -nullrhi
import unreal

OUT = "G:/Game/Tools/blender/out/flaschen_kandidaten"
QUELLE = "/Game/Vendor/Ship/Pirate/"
opt = unreal.FbxExportOption()
opt.set_editor_property("collision", False)
opt.set_editor_property("level_of_detail", False)
for pfad, datei, o in ((QUELLE + "Meshes/SM_Pirate_Cork_00", "korken.fbx", opt),
                       (QUELLE + "Textures/Pirate_Cork_00/T_Pirate_Cork_00_BC", "T_Pirate_Cork_00_BC.tga", None)):
    task = unreal.AssetExportTask()
    task.set_editor_property("object", unreal.load_asset(pfad))
    task.set_editor_property("filename", f"{OUT}/{datei}")
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_identical", True)
    task.set_editor_property("prompt", False)
    if o:
        task.set_editor_property("options", o)
    unreal.log_warning(f"ASH-FLASCHE {datei}: {'ok' if unreal.Exporter.run_asset_export_task(task) else 'FEHLER'}")
