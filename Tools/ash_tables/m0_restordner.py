"""M0 Testkarten-Aufgabe t2: Was Ash-Karten und -Einstellungen aus /Game/Dreamrise_UMSE brauchen, nach Ash-Ordner verschieben
(Landschafts-Ebenen, Grasarten, VT-Maske, Schriften, Dialog Dave samt Basis). Im Editor H:/ASH, kein Play. Danach Verweisende speichern.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/m0_restordner.py [--probe]" --timeout 600"""
import sys, unreal
TAG = "ASH-M0REST"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject")
EAL, Q = unreal.EditorAssetLibrary, "/Game/Dreamrise_UMSE/"
ZIEL = {"Levels/GrassType/": "/Game/Ash/World/Landscape/GrassType/", "Levels/ShaderAssets/": "/Game/Ash/World/Landscape/LayerInfo/",
        "Levels/VirtualTexture/": "/Game/Ash/World/Landscape/", "Fonts/": "/Game/Ash/UI/Fonts/"}
# Dialoge bleiben: das Plugin UMSEDialogueEditor nennt den Pfad von BPO_DialogueBase fest im C++ (Settings.cpp:8).
# Vorher in DefaultEngine.ini SubtitleFontName auf /Game/Ash/UI/Fonts umstellen, sonst fragt der Editor nach und bricht ab.
daten = []
for a in EAL.list_assets(Q, recursive=True):
    pfad = a.split(".")[0]; rel = pfad[len(Q):]
    for q, z in ZIEL.items():
        if rel.startswith(q):
            name = rel.split("/")[-1]
            if "--ohne-eightgon" in sys.argv and name.startswith("Eightgon-"): continue  # erst nach Neustart mit neuer Config
            if EAL.does_asset_exist(z + name): print(TAG, "Ziel belegt", z + name); continue
            daten.append(unreal.AssetRenameData(EAL.load_asset(pfad), z.rstrip("/"), name)); print(TAG, pfad, "->", z + name)
print(TAG, len(daten), "zu verschieben")
if "--probe" not in sys.argv and daten:
    ok = unreal.AssetToolsHelpers.get_asset_tools().rename_assets(daten)
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()] + [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    print(TAG, "rename ok", ok, "| ungespeichert:", dirty)
