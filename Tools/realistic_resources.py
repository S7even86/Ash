"""Keine Low-Poly-Ressourcen mehr (04.10., S7even: "Ich will keine low poly Modelle mehr!"). Ersetzt ESRPG-Modelle durch realistische:
  Kupfer  BP_AshMine_Copper  -> SM_AshRock_Copper (MAE-Großfels, Erz-Ton grün-türkis, MI_Ash_Fels_Kupfer)
  Eisen   BP_AshMine_Iron    -> neu, Kind von ESRPG BP_Mine_Iron (ESRPG-Beute), SM_AshRock_Iron (Brushify-Fels, rostbraun, MI_Ash_Fels_Eisen)
  Stein   BP_AshMine_Stone_* -> Modelle bleiben (add_stone_mines.py)
  Lehm    BP_AshCollectable_Clay -> neu, Kind von ESRPG BP_Collectable_Clay, SM_AshClay (MAE-Stein, lehmfarben, MI_Ash_Lehm)
  Beeren  BP_AshCollectable_Berry + FT_AshCollectable_Berry -> Brombeerstrauch (PN Wild Berries) statt ESRPG-Paprika
Bei allen Minen: keine ESRPG-Schalenstücke und keine Low-Poly-Splitter beim Abbau (DestructibleMeshStage1-4 leer).
Ersetzt in L_AshValley platzierte ESRPG-Eisenfelsen und -Lehmstellen durch die neuen Blueprints (gleiche Lage, Ordner, Namen).
Mehrfach ausführbar. Aufruf: ue_remote.py "G:/Game/Tools/realistic_resources.py" --project Ash --timeout 600   (kein Play)"""
import unreal

TAG = "ASH-REAL"
RES = "/Game/Ash/Items/Resources"
MATS = RES + "/Materials"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
ESRPG = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/"
MAE = "/Game/Vendor/MAEOakForest/Meshes/Environments/Rocks/"
BRUSH = "/Game/Vendor/Brushify/Meshes/Ground/Fantasy/Rocks/FantasyRock_02/S_FantasyRock_02"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")


def mi_child(name, parent, vec):
    path = f"{MATS}/{name}"
    if not eal.does_asset_exist(path):
        tools.create_asset(name, MATS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi = unreal.load_asset(path)
    mel.set_material_instance_parent(mi, parent)
    for k, c in vec.items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*c))
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi, False)
    return mi


def mesh_copy(name, src, mi):
    path = f"{RES}/{name}"
    if not eal.does_asset_exist(path):
        eal.duplicate_asset(src, path)
    m = unreal.load_asset(path)
    m.modify()
    m.set_material(0, mi)
    eal.save_loaded_asset(m, False)
    return m


def child_bp(name, parent_path):
    path = f"{RES}/{name}"
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset(parent_path).generated_class())
        tools.create_asset(name, RES, None, f)
    return unreal.load_asset(path)


def set_cdo(bp, props):
    cdo = unreal.get_default_object(bp.generated_class())
    for k, v in props.items():
        cdo.set_editor_property(k, v)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, False)


large = unreal.load_asset(MAE + "SM_Large_Rock_a")
small = unreal.load_asset(MAE + "SM_Small_Rock_c")
brush = unreal.load_asset(BRUSH)
mi_cu = mi_child("MI_Ash_Fels_Kupfer", large.get_material(0), {"Tint": (0.42, 0.66, 0.58, 1)})
mi_fe = mi_child("MI_Ash_Fels_Eisen", brush.get_material(0), {"AlbedoTint": (0.78, 0.44, 0.30, 1)})
mi_cl = mi_child("MI_Ash_Lehm", small.get_material(0), {"Tint": (0.72, 0.48, 0.30, 1)})
rock_cu = mesh_copy("SM_AshRock_Copper", MAE + "SM_Large_Rock_a", mi_cu)
rock_fe = mesh_copy("SM_AshRock_Iron", BRUSH, mi_fe)
clay = mesh_copy("SM_AshClay", MAE + "SM_Small_Rock_c", mi_cl)
NO_STAGES = {"StaticMeshStage1": None, "StaticMeshStage2": None, "StaticMeshStage3": None, "StaticMeshStage4": None,
             "DestructibleMeshStage1": None, "DestructibleMeshStage2": None, "DestructibleMeshStage3": None, "DestructibleMeshStage4": None}
set_cdo(unreal.load_asset(f"{RES}/BP_AshMine_Copper"), {"MainStaticMesh": rock_cu, **NO_STAGES})
iron = child_bp("BP_AshMine_Iron", ESRPG + "Mine/BP_Mine_Iron")
set_cdo(iron, {"MainStaticMesh": rock_fe, **NO_STAGES})
for n in ("BP_AshMine_Stone_01", "BP_AshMine_Stone_02"):
    set_cdo(unreal.load_asset(f"{RES}/{n}"), NO_STAGES)
clay_bp = child_bp("BP_AshCollectable_Clay", ESRPG + "Collectable/BP_Collectable_Clay")
set_cdo(clay_bp, {"DefaultMesh": clay})
berry = unreal.load_asset("/Game/Vendor/PN_WildBerries/Meshes/Blackberry/Blackberry_08")   # voller Busch (04 war ein 1-m-Trieb)
set_cdo(unreal.load_asset(f"{RES}/BP_AshCollectable_Berry"), {"DefaultMesh": berry, "CollectedMesh": None})
ft = unreal.load_asset(f"{RES}/FT_AshCollectable_Berry")
ft.modify()
ft.set_editor_property("mesh", berry)
eal.save_loaded_asset(ft, False)

# platzierte ESRPG-Eisenfelsen und -Lehmstellen im Tal ersetzen
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
replaced = 0
if world.get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshValley_Alt."):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    swap = {"BP_Mine_Iron_C": iron.generated_class(), "BP_Collectable_Clay_C": clay_bp.generated_class()}
    for a in list(eas.get_all_level_actors()):
        new_cls = swap.get(a.get_class().get_name())
        if not new_cls:
            continue
        loc, rot, sc, label, folder = a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d(), a.get_actor_label(), a.get_folder_path()
        eas.destroy_actor(a)
        n = eas.spawn_actor_from_class(new_cls, loc, rot)
        n.set_actor_scale3d(sc if new_cls != clay_bp.generated_class() else unreal.Vector(sc.x * 1.2, sc.y * 1.2, sc.z * 0.6))
        n.set_actor_label(label)
        n.set_folder_path(folder)
        replaced += 1
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
print(f"{TAG} Kupfer/Eisen/Lehm/Beeren realistisch; Minen ohne Schalenstücke und Splitter; im Tal ersetzt: {replaced}")
