"""Vergleichsseite UMPS gegen Ash: UMPS-Symbole (ItemIcons) als PNG nach H:/ASH/Saved/u3/umps_icons exportieren. Nur lesen, nichts speichern.
Dazu (Schalter --neu-speichern) Lagerfeuer und Ofen einmal neu speichern, ohne Bauteil-Vorlagen zu lesen (alte Namen aus der Namensliste).
Danach ohne Editor: python Tools/ash_tables/vergleich_umps_ash.py
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_symbole_export.py [--neu-speichern]" --timeout 300"""
import os, sys, unreal
TAG = "ASH-U3SYM"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject")
if "--neu-speichern" in sys.argv:
    for p in ["/Game/Ash/Buildings/Blueprints/Final/BP_Campfire", "/Game/Ash/Buildings/Blueprints/Final/BP_Furnace"]:
        print(TAG, "gespeichert", p.split("/")[-1], unreal.EditorAssetLibrary.save_loaded_asset(unreal.load_asset(p), only_if_is_dirty=False))
ZIEL = "H:/ASH/Saved/u3/umps_icons"; os.makedirs(ZIEL, exist_ok=True)
# nur die Symbole, die die Vergleichsseite zeigt (Liste schreibt vergleich_umps_ash.py nach umps_icons_liste.txt)
namen = [z.strip() for z in open("H:/ASH/Saved/u3/umps_icons_liste.txt", encoding="utf-8") if z.strip()]
n, aus = 0, []
for name in namen:
    t = unreal.load_asset(f"/Game/Ash/Shared/BaseAssets/Assets/Art/ItemIcons/{name}")
    if not isinstance(t, unreal.Texture2D): aus.append(name); continue
    task = unreal.AssetExportTask()
    task.object, task.filename, task.automated, task.prompt, task.replace_identical = t, f"{ZIEL}/{name}.png", True, False, True
    # Absturz 05.11. 14:11: TextureExporterPNG fest vorgegeben -> Assertion SupportsTexture. Ohne Vorgabe sucht Unreal einen
    # Exporter, der die Textur unterstützt, oder gibt False zurück.
    if unreal.Exporter.run_asset_export_task(task): n += 1
    else: aus.append(name)
print(TAG, "FERTIG", n, "von", len(namen), "Symbolen nach", ZIEL, "| nicht exportiert:", aus)
