"""Stehende Test-Banditen (ohne KI, z. B. Kampf_Bandit_A auf L_AshTests) setzen Wurzelbewegung um (S7even 15.10.).

Ohne Steuerung rechnet die Figur-Bewegung sonst nicht -> Treffer-Stolpern (Gegner_Treffer_F/B/L/R, Ganzkörper mit Wurzelweg)
blieb am Platz, alle Richtungen sahen gleich aus. Schalter: CharacterMovement „Run Physics with No Controller“ an
BP_AshEnemy_Bandit_Base und den Kindern. KI-Banditen ändert das nicht (sie haben eine Steuerung).
"""
import unreal

PART_TAG = "ASH-OHNEKI"
EN = "/Game/Ash/Characters/Enemies"
for n in ("BP_AshEnemy_Bandit_Base", "BP_AshEnemy_Bandit_Melee", "BP_AshEnemy_Bandit_Archer", "BP_AshEnemy_Bandit_Leader",
          "BP_AshEnemy_Bandit_Training"):
    bp = unreal.load_asset(f"{EN}/{n}")
    if not bp:
        print(PART_TAG, n, "fehlt")
        continue
    cmc = unreal.get_default_object(bp.generated_class()).get_editor_property("character_movement")
    cmc.set_editor_property("run_physics_with_no_controller", True)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cmc = unreal.get_default_object(bp.generated_class()).get_editor_property("character_movement")
    print(PART_TAG, n, cmc.get_editor_property("run_physics_with_no_controller"),
          unreal.EditorAssetLibrary.save_loaded_asset(bp, False))
