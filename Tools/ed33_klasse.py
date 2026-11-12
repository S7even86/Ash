# ed33 Teil 1: Kleidungskiste fuer L_AshTests (Muster ash_tables/u3_testkit.py + u3_testkit_klasse.py): DT_AshTestKleidung + Kind BP_AshTestKleidung von BP_BigChest.
# Nur Gegenstaende, die sinn_pruefung.py mit "ok" bewertet (12.11.: Leinenhemd/-hose, Seilschuhe/-handschuhe/-hose, Holzhut).
import csv, io, unreal
TAG = "ASH-ED33-KLASSE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play laeuft")
EAL, LIB = unreal.EditorAssetLibrary, unreal.DataTableFunctionLibrary
INHALT = ["Ash_Cloth_Linen_Body", "Ash_Cloth_Linen_Legs", "Ash_Cloth_Rope_Feet", "Ash_Cloth_Rope_Hands", "Ash_Cloth_Rope_Legs", "Ash_Cloth_Wood_Head"]
out = io.StringIO(); w = csv.writer(out, lineterminator="\n"); w.writerow(["---", "ID", "Minimum Spawn Amount", "Maximum Spawn Amount", "Chance"])
for i, n in enumerate(INHALT): w.writerow([f"{n}_{i + 1}", n, 1, 1, "1.000000"])
P = "/Game/Ash/Dev/TestKit/DT_AshTestKleidung"
if EAL.does_asset_exist(P): dt = EAL.load_asset(P)
else:
    f = unreal.DataTableFactory(); f.struct = EAL.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemSpawner_Common").get_editor_property("row_struct")
    dt = unreal.AssetToolsHelpers.get_asset_tools().create_asset("DT_AshTestKleidung", "/Game/Ash/Dev/TestKit", unreal.DataTable, f)
assert LIB.fill_data_table_from_csv_string(dt, out.getvalue())
assert len(LIB.get_data_table_row_names(dt)) == len(INHALT)
EAL.save_loaded_asset(dt, only_if_is_dirty=False)
PB = "/Game/Ash/Dev/TestKit/BP_AshTestKleidung"
if EAL.does_asset_exist(PB): bp = EAL.load_asset(PB)
else:
    f = unreal.BlueprintFactory(); f.set_editor_property("parent_class", EAL.load_asset("/Game/Ash/Buildings/Blueprints/Final/BP_BigChest").generated_class())
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshTestKleidung", "/Game/Ash/Dev/TestKit", unreal.Blueprint, f)
KOMP = EAL.load_asset("/Game/Ash/Core/Components/BPC_ChestInventoryComponent").generated_class()
sds, SL = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem), unreal.SubobjectDataBlueprintFunctionLibrary
ziel = None
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    o = SL.get_object_for_blueprint(SL.get_data(h), bp)
    if o and o.get_class() == KOMP: ziel = o; break
assert ziel, "kein Kisten-Bauteil"
if "BP_AshTestKleidung" not in ziel.get_path_name(): raise SystemExit(f"{TAG}: Vorlage liegt nicht im Kind, nichts geaendert")
ziel.modify()
ziel.set_editor_property("Random Loot Data Table", dt)
ziel.set_editor_property("Random Loot Spawn Count", len(INHALT))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
EAL.save_loaded_asset(bp, only_if_is_dirty=False)
print(TAG, "FERTIG", len(INHALT), "Zeilen")
