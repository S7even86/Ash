"""U3a Aufgabe a5: je Ash-Station eine Klasse (Kind von BP_Workbench) mit ihrer Rezept-Tabelle DT_Crafting_<Station>.
Ordner /Game/Ash/Buildings/CraftingStations/<Station>/ (Ordner-Regel S7even). Modell vorerst das der UMPS-Werkbank (eigenes Modell in U3b).
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_stationen.py" --timeout 120"""
import unreal
TAG = "ASH-U3ST"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject")
STATIONEN = ["AlchemyTable", "Anvil", "BeeSkep", "CharcoalKiln", "CookingPot", "Furnace", "MasonBench", "Mortar", "PressBarrel",
             "TailorBench", "TanningRack", "WaterStorage", "Well"]
ELTERN = "/Game/Ash/Buildings/Blueprints/Final/BP_Workbench"
for st in STATIONEN:
    ordner, name = f"/Game/Ash/Buildings/CraftingStations/{st}", f"BP_AshStation_{st}"
    pfad = f"{ordner}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(pfad):
        bp = unreal.load_asset(pfad)
    else:
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset(ELTERN).generated_class())
        bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ordner, None, f)
    t = unreal.load_asset(f"/Game/Ash/Core/Data/Inventory/DT_Crafting_{st}")
    assert t, st
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("Crafting Data Table", t)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
    nach = unreal.get_default_object(bp.generated_class()).get_editor_property("Crafting Data Table")
    assert nach and nach.get_name() == t.get_name(), st
    print(TAG, name, "->", t.get_name(), len(unreal.DataTableFunctionLibrary.get_data_table_row_names(t)), "Rezepte")
print(TAG, "FERTIG", len(STATIONEN))
