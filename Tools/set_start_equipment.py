# Setzt die Startausrüstung aller wählbaren ESRPG-Spielfiguren auf DT_StartingEquipment-Zeile Ash_Start (nur Fackel).
# ESRPG-Änderung, eingetragen in docs/esrpg-changes.md. Ab Paket 3 bekommt die eigene Ash-Figur denselben Wert.
import unreal

ROW = "Ash_Start"
table = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_StartingEquipment")
base = "/Game/EasySurvivalRPG/Blueprints/Characters/Players/"
for name in ["BP_Character_Player_Survivor", "BP_Character_Player_Corsair", "BP_Character_Player_Captain",
             "BP_Character_Player_Archer", "BP_Character_Player_Guard"]:
    bp = unreal.load_asset(base + name)
    cdo = unreal.get_default_object(bp.generated_class())
    old = cdo.get_editor_property("StartingEquipmentHandle").get_editor_property("row_name")
    cdo.set_editor_property("StartingEquipmentHandle", unreal.DataTableRowHandle(data_table=table, row_name=ROW))
    unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
    new = unreal.get_default_object(bp.generated_class()).get_editor_property("StartingEquipmentHandle").get_editor_property("row_name")
    print(f"ASH-START {name}: {old} -> {new}")
