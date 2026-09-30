# Paket 5 Schritt 2: Ernte-Objekte als Kinder der ESRPG-Klassen unter /Game/Ash/Items/Resources.
# Wiederholbar: vorhandene Blueprints werden nur mit den Werten unten überschrieben.
# Beute-Listen stehen in Tools/ash_tables/ash_loot_slice.csv (DT_LootLists). Meshes aus MGE (Vendor) bzw. ESRPG.
import unreal

DEST = "/Game/Ash/Items/Resources"
IO = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/"
V = "/Game/Vendor/MedievalGameEnvironment/"
LOOT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary


def mesh(path):
    m = unreal.load_asset(path)
    if not m:
        raise RuntimeError(f"ASH Mesh fehlt: {path}")
    return m


def loot(row):
    return unreal.DataTableRowHandle(data_table=LOOT, row_name=row)


def tree(prefix, default_mesh, cut_mesh, durability):
    return {"DefaultMesh": mesh(default_mesh), "CuttedMesh": mesh(cut_mesh), "MaxDurability": durability,
            "Durability": durability, "CanRespawn": True, "RespawnTime": 900.0, "Experience": 5.0,
            "InstancedComponentClass": None,
            "HitLootHandle": loot(prefix + "_Hit"), "DestructLootHandle": loot(prefix + "_Destruct"),
            "DestructTopLootHandle": loot(prefix + "_DestructTop"), "FullDestructLootHandle": loot(prefix + "_FullDestruct")}


def herb(default_mesh, loot_row, collected=None, respawn=600.0):
    return {"DefaultMesh": mesh(default_mesh), "CollectedMesh": mesh(collected) if collected else None,
            "LootHandle": loot(loot_row), "CanRespawn": True, "RespawnTime": respawn, "Experience": 1.0,
            "ShouldReturnInstance": False, "InstancedComponentClass": None}


SPRUCE = V + "ThirdParty/PN_interactiveSpruceForest/Meshes/full/high/spruce_full_01"
STUMP = V + "Megascans/3D_Assets/BrokenTreeStump/SM_BrokenTreeStump"
PLANTS = V + "Megascans/3D_Plants/"
OAK = "/Game/Vendor/MAEOakForest/Meshes/Environments/"
SPECS = [
    ("BP_AshTree_Spruce", IO + "Trees/BP_Tree_Base", tree("Ash_Tree_Spruce", SPRUCE, STUMP, 100.0)),
    # Eiche: MAE Oak Forest (Fab), kleinste Variante (ca. 21 m); Stumpf = Wurzelstock aus demselben Paket
    ("BP_AshTree_Oak", IO + "Trees/BP_Tree_Base",
     tree("Ash_Tree_Oak", OAK + "Trees/SM_Oak_Tree_a", OAK + "Logs/SM_Oak_Log_b", 150.0)),
    ("BP_AshMine_Copper", IO + "Mine/BP_Mine_Iron",
     {"DestructStageLootHandle": loot("Ash_Mine_Copper_Stage"), "MaxDurability": 120.0, "Durability": 120.0, "RespawnTime": 900.0}),
    ("BP_AshCollectable_Herb_Yarrow", IO + "Collectable/BP_Collectable_Base",
     herb(PLANTS + "WhiteEverlasting/SM_WhiteEverlasting_00", "Ash_Herb_Yarrow")),
    ("BP_AshCollectable_Herb_Nettle", IO + "Collectable/BP_Collectable_Base",
     herb(PLANTS + "KidneyWeed/SM_KidneyWeed_V4", "Ash_Herb_Nettle")),
    ("BP_AshCollectable_Herb_Moss", IO + "Collectable/BP_Collectable_Base",
     herb(PLANTS + "MattedPratia/SM_MattedPratia_00", "Ash_Herb_Moss")),
    ("BP_AshCollectable_Berry", IO + "Collectable/BP_Collectable_Base",
     herb("/Game/EasySurvivalRPG/Meshes/Props/Farming/SM_Pepper_Stage_3", "Ash_Berries",
          collected="/Game/EasySurvivalRPG/Meshes/Props/Farming/SM_Pepper_Stage_3_Collected", respawn=900.0)),
]

for name, parent_path, props in SPECS:
    bp = unreal.load_asset(f"{DEST}/{name}")
    if not bp:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property("parent_class", unreal.load_asset(parent_path).generated_class())
        bp = at.create_asset(name, DEST, unreal.Blueprint, factory)
    cdo = unreal.get_default_object(bp.generated_class())
    for key, value in props.items():
        cdo.set_editor_property(key, value)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    cdo = unreal.get_default_object(bp.generated_class())
    check = {k: cdo.get_editor_property(k) for k in props}
    wrong = [k for k, v in props.items() if (v.get_path_name() if hasattr(v, "get_path_name") else
                                             v.export_text() if hasattr(v, "export_text") else v)
             != (check[k].get_path_name() if hasattr(check[k], "get_path_name") else
                 check[k].export_text() if hasattr(check[k], "export_text") else check[k])]
    print(f"ASH-RES {name}: {'ok' if not wrong else 'ABWEICHUNG ' + str(wrong)} (Eltern {parent_path.split('/')[-1]})")
