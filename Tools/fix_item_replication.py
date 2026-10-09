# Einmal-Änderung 09.10. (Abnahme cf6): ESRPG BP_Item repliziert seine Bewegung (Klassen-Standard ReplicateMovement = an).
# Herausgefallene Gegenstände fallen sonst auf jedem Rechner mit eigener Physik und liegen bei den Spielern an verschiedenen Stellen.
# Sicherung: Ash/Saved/VendorBackup/2026-10-09-item/BP_Item.uasset; Eintrag docs/esrpg-changes.md; Prüfung Tools/check_item_sync.py.
# Aufruf: ue_remote.py G:/Game/Tools/fix_item_replication.py --timeout 60   (Editor offen, kein Play)
import unreal

TAG = "ASH-ITEMFIX"
bp = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item")
cdo = unreal.get_default_object(bp.generated_class())
cdo.modify()
cdo.set_editor_property("replicate_movement", True)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
cdo = unreal.get_default_object(bp.generated_class())
print(f"{TAG} ReplicateMovement = {cdo.get_editor_property('replicate_movement')}, gespeichert {unreal.EditorAssetLibrary.save_loaded_asset(bp, False)}")
