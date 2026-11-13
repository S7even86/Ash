"""Im Lager-Editor (auch headless per -run=pythonscript): FBX/GLB/OBJ + Texturen importieren.

Quelle: je Unterordner von STAGING ein Ziel /Game/Einzelteile/<Unterordner>.
Aufruf: UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="<dieses Skript> <STAGING>"
"""
import os, sys
import unreal

STAGING = sys.argv[-1] if len(sys.argv) > 1 and os.path.isdir(sys.argv[-1]) else r"J:\Lager\_entpack_einzel"
MODELLE = (".fbx", ".glb", ".gltf", ".obj")
BILDER = (".png", ".jpg", ".jpeg", ".tga")

tasks = []
for name in sorted(os.listdir(STAGING)):
    d = os.path.join(STAGING, name)
    for f in sorted(os.listdir(d)):
        if f.lower().endswith(MODELLE + BILDER):
            t = unreal.AssetImportTask()
            t.filename = os.path.join(d, f)
            t.destination_path = f"/Game/Einzelteile/{name}"
            t.automated = True
            t.replace_existing = False
            t.save = True
            tasks.append(t)

unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
fehlt = [t.filename for t in tasks if not t.imported_object_paths]
unreal.log_warning(f"EINZELTEILE: {len(tasks) - len(fehlt)}/{len(tasks)} importiert")
for f in fehlt:
    unreal.log_warning(f"EINZELTEILE FEHLT: {f}")
