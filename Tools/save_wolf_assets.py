# Paket 7d: kompiliert und speichert die Wolf-Blueprints nach Tools/add_wolf.mjs (das Skript kompiliert nur). Kein Play.
# Aufruf: ue_remote.py "G:/Game/Tools/save_wolf_assets.py" --project Ash --timeout 120
import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-WOLFSAVE: Play läuft")
for p in ("/Game/Ash/Systems/Combat/AC_AshWolf", "/Game/Ash/Characters/Enemies/ABP_AshWolf", "/Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf",
          "/Game/Ash/Dev/BP_AshDebugSpawner", "/Game/Ash/Systems/Combat/BP_AshWolfDen"):
    bp = unreal.load_asset(p)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print("ASH-WOLFSAVE", p.split("/")[-1], unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
