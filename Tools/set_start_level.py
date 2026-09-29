# Neues Spiel (Hauptmenü, Einzel- und Mehrspieler) startet in L_AshValley statt in den ESRPG-Demokarten.
# ESRPG-Änderung (BP_GameInstance, Klassen-Standardwerte) → docs/esrpg-changes.md. Hauptmenü bleibt Demo_Menu (Paket 13: eigenes Menü).
import unreal

bp = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/GameInstance/BP_GameInstance")
cdo = unreal.get_default_object(bp.generated_class())
for prop in ["SingleplayerStartLevel", "MultiplayerStartLevel"]:
    old = cdo.get_editor_property(prop)
    cdo.set_editor_property(prop, unreal.Name("L_AshValley"))
    print("ASH-LVL", prop, old, "->", cdo.get_editor_property(prop))
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
