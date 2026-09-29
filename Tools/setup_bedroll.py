# Paket 5 Schritt 5: /Game/Ash/Items/BP_AshBedroll (Kind von BP_Building_Bed).
# BedQuality 0.3 (ESRPG-Bett gilt als 1.0) → Schlaf in Paket 6. TryInteract_BPI ist leer überschrieben: kein Besitz
# → nie Wiedereinstiegspunkt (ESRPG SpawnPlayerCharacter_Server nimmt nur BPI_RespawnPoint-Actors mit Besitz).
# Bau-/Aufnehmen-Daten: DT_BuildingObjects-Zeile Ash_Bedroll (Tools/ash_tables/ash_building_slice.csv).
import unreal

bp = unreal.load_asset("/Game/Ash/Items/BP_AshBedroll")
cdo = unreal.get_default_object(bp.generated_class())
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    raise RuntimeError("ASH-BED: Spiel (PIE) läuft – erst beenden")
cdo.set_editor_property("BedQuality", 0.3)
cdo.set_editor_property("PlacedOnLandscape", True)  # ESRPG-Bett nur auf Fundament; Schlafrolle auch im Gelände (wie Lagerfeuer)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
cdo = unreal.get_default_object(bp.generated_class())
print("ASH-BED BedQuality", cdo.get_editor_property("BedQuality"), "PlacedOnLandscape", cdo.get_editor_property("PlacedOnLandscape"), "PlacedOnFloor", cdo.get_editor_property("PlacedOnFloor"))
