# Verwirft ungespeicherte Änderungen an ESRPG-Assets, die nur durch Lesen (Blueprint-DSL) als "dirty" markiert wurden.
# Wirkung wie "Don't Save" beim Schließen, ohne Neustart. Nie nach echten ESRPG-Änderungen ausführen, die bleiben sollen.
# ACHTUNG (Absturz 29.09.): Nur ohne laufendes Spiel (PIE) und nicht für Klassen mit lebenden Instanzen im Editor
# (GameInstance, PlayerController, Charaktere, HUD-Widgets). Im Zweifel den Editor schließen und "Don't Save" wählen.
import unreal

ELS = unreal.EditorLoadingAndSavingUtils
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    raise RuntimeError("Ash: erst das Spiel (PIE) beenden")
UNSAFE = ("GameInstance", "PlayerController", "Character", "/HUD/", "UI_", "GameMode", "GameState")
d = [p for p in ELS.get_dirty_content_packages() if p.get_name().startswith("/Game/EasySurvivalRPG/")]
safe = [p for p in d if not any(u in p.get_name() for u in UNSAFE)]
skipped = [p.get_name() for p in d if p not in safe]
print("ASH-DISCARD reload:", [p.get_name() for p in safe], ELS.reload_packages(safe, unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE) if safe else "none")
print("ASH-DISCARD NICHT neu geladen (beim Schließen 'Don't Save' wählen):", skipped)
