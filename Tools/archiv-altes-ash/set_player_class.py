# Paket 2 Schritt 6: ESRPG spawnt und listet nur noch die Ash-Spielfigur (MetaHuman).
# ESRPG-Änderung (BP_GameInstance, Klassen-Standardwerte PlayerCharacterClass/PlayerCharacterClasses) → docs/esrpg-changes.md.
import unreal

if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    raise RuntimeError("ASH-CLASS: Spiel (PIE) läuft – erst beenden")
gi = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/GameInstance/BP_GameInstance")
cdo = unreal.get_default_object(gi.generated_class())
ash = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
old = (cdo.get_editor_property("PlayerCharacterClass").get_name(), [c.get_name() for c in cdo.get_editor_property("PlayerCharacterClasses")])
cdo.set_editor_property("PlayerCharacterClass", ash)
cdo.set_editor_property("PlayerCharacterClasses", [ash])
unreal.EditorAssetLibrary.save_loaded_asset(gi, only_if_is_dirty=False)
print("ASH-CLASS vorher:", old, "| jetzt:", cdo.get_editor_property("PlayerCharacterClass").get_name(),
      [c.get_name() for c in cdo.get_editor_property("PlayerCharacterClasses")])
