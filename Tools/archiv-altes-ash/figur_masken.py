# Charakter-Erstellung Teil 2 (Plan Aufgabe 2): Masken-Bilder für die Ash-Schicht des Hautmaterials.
# Teile (Argument):
#   export  – Epics Hilfsbilder (Gesichtsregionen, Rauschen, Sommersprossen) als PNG nach Ash/Saved/AshFigurMasken/epic/ (zum Ansehen und Rechnen)
#   import  – alle PNG aus Ash/Saved/AshFigurMasken/bauen/ als Masken-Texturen (TC_Masks, kein sRGB) nach /Game/Ash/Characters/Player/Figur/Masken
# Die Masken selbst rechnet Tools/figur_masken_bauen.py (PIL, ohne Editor) aus den exportierten Bildern.
# Aufruf: ue_remote.py "G:/Game/Tools/figur_masken.py export"   (Editor offen, kein Play)
import os
import sys

import unreal

TAG = "ASH-MASKEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
TEIL = sys.argv[1] if len(sys.argv) > 1 else "export"
SAVED = "G:/Game/Ash/Saved/AshFigurMasken"
ZIEL = "/Game/Ash/Characters/Player/Figur/Masken"
EPIC = {
    **{f"region_{k}": f"/MetaHumanCharacter/Lookdev_UHM/Skin/Textures/Skin_Regions/T_region_face_{k}" for k in "ABCDEFGH"},
    "noises": "/MetaHumanCharacter/Lookdev_UHM/Skin/Textures/Skin_Regions/T_region_noises",
    "freckles_1": "/MetaHumanCharacter/Lookdev_UHM/Skin/Textures/T_Freckles_001",
    "freckles_3": "/MetaHumanCharacter/Lookdev_UHM/Skin/Textures/T_Freckles_003",
    "region_body_A": "/MetaHumanCharacter/Lookdev_UHM/Skin/Textures/Skin_Regions/T_region_body_A",
    "region_body_B": "/MetaHumanCharacter/Lookdev_UHM/Skin/Textures/Skin_Regions/T_region_body_B",
}

if TEIL == "export":
    os.makedirs(f"{SAVED}/epic", exist_ok=True)
    for name, pfad in EPIC.items():
        tex = unreal.load_asset(pfad)
        if tex is None:
            print(TAG, "fehlt", pfad); continue
        task = unreal.AssetExportTask()
        task.set_editor_property("object", tex)
        task.set_editor_property("filename", f"{SAVED}/epic/{name}.png")
        task.set_editor_property("exporter", unreal.TextureExporterPNG())
        task.set_editor_property("automated", True)
        task.set_editor_property("replace_identical", True)
        task.set_editor_property("prompt", False)
        ok = unreal.Exporter.run_asset_export_task(task)
        print(TAG, "export", name, ok, tex.get_editor_property("compression_settings"), "sRGB", tex.get_editor_property("srgb"))
    print(TAG, "export fertig")
elif TEIL == "import":
    quelle = f"{SAVED}/bauen"
    dateien = sorted(f for f in os.listdir(quelle) if f.lower().endswith(".png") and f.startswith("T_Ash"))
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    tasks = []
    for f in dateien:
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", f"{quelle}/{f}")
        t.set_editor_property("destination_path", ZIEL)
        t.set_editor_property("destination_name", os.path.splitext(f)[0])
        t.set_editor_property("replace_existing", True)
        t.set_editor_property("automated", True)
        t.set_editor_property("save", False)
        tasks.append(t)
    tools.import_asset_tasks(tasks)
    for f in dateien:
        p = f"{ZIEL}/{os.path.splitext(f)[0]}"
        tex = unreal.load_asset(p)
        if tex is None:
            print(TAG, "import fehlgeschlagen", f); continue
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        print(TAG, "import", p, eal.save_loaded_asset(tex, only_if_is_dirty=False))
    print(TAG, "import fertig", len(dateien))
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {TEIL}")
