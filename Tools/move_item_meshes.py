# Ordner pro Gegenstand (Entscheidung S7even 07.10., wie Items/Bedroll): Modelle/Materialien/Texturen eines Gegenstands
# liegen in Items/<Gegenstand>/, Blueprints bleiben in Items/, gemeinsame Materialien in Items/Shared/Materials.
# Verschiebt per Editor-Umbenennung (Verweise in Bautabelle und Testkarte werden angepasst und gespeichert, keine Umleitungen).
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/move_item_meshes.py [--dry]"
import sys
import unreal

TAG = "ASH-MOVEITEMS"
I = "/Game/Ash/Items/"
MOVES = {
    I + "Meshes/SM_AshBed_001": I + "Bed/SM_AshBed_001",
    I + "Meshes/SM_AshWindow_001": I + "Window/SM_AshWindow_001",
    I + "Meshes/SM_AshStandingTorch_001": I + "StandingTorch/SM_AshStandingTorch_001",
    I + "Materials/MI_Ash_Holz_Dunkel": I + "Shared/Materials/MI_Ash_Holz_Dunkel",
}
eal = unreal.EditorAssetLibrary
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
TESTMAP = "/Game/Ash/Dev/Maps/L_AshTests"
TOUCH = ["/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects", TESTMAP]   # Verweiser laut Asset-Registry
dirty_maps = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
dirty = dirty_maps + [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
print(f"{TAG} ungespeichert vorher: {dirty}")
if [p for p in dirty_maps if p != TESTMAP] or [p for p in dirty if (p.startswith("/Game/Ash/Items") and "/Bedroll/" not in p) or p == TOUCH[0]]:
    raise RuntimeError(f"{TAG}: ungespeicherte Änderungen an Karten/Gegenständen/Bautabelle – erst klären")
if TESTMAP in dirty_maps and "--dry" not in sys.argv:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(TESTMAP)   # S7even 07.10.: Prüf-Reste verwerfen ok
    print(f"{TAG} Testkarte frisch geladen")
for src, dst in MOVES.items():
    if not eal.does_asset_exist(src) or eal.does_asset_exist(dst):
        raise RuntimeError(f"{TAG}: {src} fehlt oder {dst} existiert schon")
if "--dry" in sys.argv:
    print(f"{TAG} --dry: {len(MOVES)} Verschiebungen möglich")
    raise SystemExit(0)
data = [unreal.AssetRenameData(unreal.load_asset(s), dst.rsplit("/", 1)[0], dst.rsplit("/", 1)[1]) for s, dst in MOVES.items()]
ok = unreal.AssetToolsHelpers.get_asset_tools().rename_assets(data)
print(f"{TAG} umbenannt: {ok}")
redirs = [p for d in ["Meshes", "Materials"] for p in eal.list_assets(I + d, True, True)]
print(f"{TAG} Reste in alten Ordnern: {redirs}")
if redirs:
    reds = [unreal.load_asset(p) for p in redirs]
    unreal.AssetToolsHelpers.get_asset_tools().fix_up_referencers(
        [r for r in reds if isinstance(r, unreal.ObjectRedirector)])
mine = TOUCH + list(MOVES.values())
dirty_now = [p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()] + \
            [p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
save = [p for p in dirty_now if p.get_name() in mine]
print(f"{TAG} speichere nur: {[p.get_name() for p in save]}; bleibt ungespeichert: {[p.get_name() for p in dirty_now if p not in save]}")
unreal.EditorLoadingAndSavingUtils.save_packages(save, True)
for d in ["Meshes", "Materials"]:
    if not eal.list_assets(I + d, True, True):
        eal.delete_directory(I + d)
for dst in MOVES.values():
    print(f"{TAG} da: {dst} {eal.does_asset_exist(dst)}")
print(f"{TAG} alte Ordner noch da: {eal.does_directory_exist(I + 'Meshes')}, {eal.does_directory_exist(I + 'Materials')}")
