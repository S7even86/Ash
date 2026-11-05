"""Test Kit: Kind BP_AshTestKit von BP_BigChest. Im Kind zeigt das Kisten-Bauteil auf DT_AshTestKit, Zähler = Zeilenzahl.
Grund: An einer gesetzten BP_BigChest geht „Random Loot Spawn Count“ beim Neuaufbau verloren (05.11., nur die Tabelle bleibt).
Ändert nur die Vorlage im Kind: bricht ab, wenn die Vorlage nicht im Kind liegt (sonst würde BP_BigChest geändert).
Liest nach dem Kompilieren keine Vorlage mehr (Absturz 05.11. 14:03). Danach u3_testkit.py setzt die Kiste.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_testkit_klasse.py" --timeout 120"""
import unreal
TAG = "ASH-TKKLASSE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
EAL = unreal.EditorAssetLibrary
P = "/Game/Ash/Dev/TestKit/BP_AshTestKit"
if EAL.does_asset_exist(P): bp = EAL.load_asset(P)
else:
    f = unreal.BlueprintFactory(); f.set_editor_property("parent_class", EAL.load_asset("/Game/Ash/Buildings/Blueprints/Final/BP_BigChest").generated_class())
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshTestKit", "/Game/Ash/Dev/TestKit", unreal.Blueprint, f)
dt = EAL.load_asset("/Game/Ash/Dev/TestKit/DT_AshTestKit")
zeilen = len(unreal.DataTableFunctionLibrary.get_data_table_row_names(dt))
KOMP = EAL.load_asset("/Game/Ash/Core/Components/BPC_ChestInventoryComponent").generated_class()
sds, SL = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem), unreal.SubobjectDataBlueprintFunctionLibrary
ziel = None
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    o = SL.get_object_for_blueprint(SL.get_data(h), bp)
    if o and o.get_class() == KOMP: ziel = o; break
assert ziel, "kein Kisten-Bauteil gefunden"
pfad = ziel.get_path_name()
print(TAG, "Vorlage", pfad)
if "BP_AshTestKit" not in pfad: raise SystemExit(f"{TAG}: Vorlage liegt nicht im Kind, nichts geändert")
ziel.modify()
ziel.set_editor_property("Random Loot Data Table", dt)
ziel.set_editor_property("Random Loot Spawn Count", zeilen)
print(TAG, "gesetzt", ziel.get_editor_property("Random Loot Data Table").get_name(), ziel.get_editor_property("Random Loot Spawn Count"),
      "Größe", ziel.get_editor_property("Inventory Size"))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
EAL.save_loaded_asset(bp, only_if_is_dirty=False)
print(TAG, "FERTIG gespeichert")
