# Koop über Steam (03.11., S7even): ESRPG-GameInstance erbt von AdvancedFriendsGameInstance (Plugin Advanced Sessions),
# damit „Einladung angenommen“ und „Spiel beitreten“ aus der Steam-Freundesliste als Ereignis OnSessionInviteAccepted ankommen.
# Aufruf: ue_remote.py "G:/Game/Tools/koop_einladung.py"   Prüfung: ue_remote.py "G:/Game/Tools/koop_einladung.py pruefen"
import sys
import unreal

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play läuft")

GI = "/Game/EasySurvivalRPG/Blueprints/Game/GameInstance/BP_GameInstance"
bp = unreal.load_asset(GI)
eltern = unreal.load_class(None, "/Script/AdvancedSessions.AdvancedFriendsGameInstance")
if "speichern" in sys.argv:   # nach koop_einladung.mjs
    for p in ("/Game/Ash/UI/Menus/WBP_AshMainMenu", "/Game/Ash/Core/BP_AshGameInstance"):
        print("ASH-KOOP gespeichert", p, unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False))
elif "pruefen" not in sys.argv:
    if not unreal.MathLibrary.class_is_child_of(bp.generated_class(), eltern):
        unreal.BlueprintEditorLibrary.reparent_blueprint(bp, eltern)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        print("ASH-KOOP gespeichert", unreal.EditorAssetLibrary.save_asset(GI, only_if_is_dirty=False))
ash = unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance").generated_class()
print("ASH-KOOP BP_GameInstance erbt von AdvancedFriendsGameInstance:", unreal.MathLibrary.class_is_child_of(bp.generated_class(), eltern),
      "| BP_AshGameInstance:", unreal.MathLibrary.class_is_child_of(ash, eltern))
