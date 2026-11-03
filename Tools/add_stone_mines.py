"""Stein-Felsen zum Abbauen (04.10., S7even: "wie sieht das mit den Steinen und den anderen Ressourcen aus?"): Bisher gab es Stein
nur aus den 3 Erz-Felsen am Start. Neue Abbau-Objekte BP_AshMine_Stone_01/02 (Kinder von ESRPG BP_Mine_Iron wie BP_AshMine_Copper):
realistisches Felsmodell (MAE-Großfels, Brushify FantasyRock_02) statt des Low-Poly-ESRPG-Felsens als Hauptmodell, keine ESRPG-Schalenstücke, Beute
Ash_Mine_Stone_Stage (Stein 4–7, Feuerstein 40 % 1–2, Tools/ash_tables/ash_loot_slice.csv + apply_loot.py).
Mehrfach ausführbar. Aufruf: ue_remote.py "G:/Game/Tools/add_stone_mines.py" --project Ash   (kein Play)"""
import unreal

TAG = "ASH-STEIN"
RES = "/Game/Ash/Items/Resources"
eal = unreal.EditorAssetLibrary
MAE = "/Game/Vendor/MAEOakForest/Meshes/Environments/Rocks/"
LOOT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
exec(open("G:/Game/Tools/ash_tables/schaden_csv.py", encoding="utf-8").read())   # Kapitel 8: Zahlen aus ash_schaden.csv
VARIANTS = [("BP_AshMine_Stone_01", MAE + "SM_Large_Rock_a"),
            ("BP_AshMine_Stone_02", "/Game/Vendor/Brushify/Meshes/Ground/Fantasy/Rocks/FantasyRock_02/S_FantasyRock_02")]
for name, mesh_path in VARIANTS:
    path = f"{RES}/{name}"
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Mine/BP_Mine_Iron").generated_class())
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, RES, None, f)
    bp = unreal.load_asset(path)
    cdo = unreal.get_default_object(bp.generated_class())
    mesh = unreal.load_asset(mesh_path)
    for k, v in {"MainStaticMesh": mesh, "StaticMeshStage1": None, "StaticMeshStage2": None, "StaticMeshStage3": None,
                 "StaticMeshStage4": None, "DestructStageLootHandle": unreal.DataTableRowHandle(data_table=LOOT, row_name="Ash_Mine_Stone_Stage"),
                 "MaxDurability": schaden("BP_AshMine_Stone_*", "MaxDurability"), "Durability": schaden("BP_AshMine_Stone_*", "MaxDurability"), "CanRespawn": True, "RespawnTime": 900.0}.items():
        cdo.set_editor_property(k, v)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, False)
    cdo = unreal.get_default_object(bp.generated_class())
    b = mesh.get_bounds()
    print(f"{TAG} {name}: {cdo.get_editor_property('MainStaticMesh').get_name()} ({b.box_extent.x * 2 / 100:.1f} x "
          f"{b.box_extent.y * 2 / 100:.1f} x {b.box_extent.z * 2 / 100:.1f} m), Beute {cdo.get_editor_property('DestructStageLootHandle').row_name}")
