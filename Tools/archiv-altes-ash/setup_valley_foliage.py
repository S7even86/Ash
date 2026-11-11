# Tal-Foliage erntbar (03.10.2026 nachts, S7even: „das mit den Ressourcen“ = Ja zur Umstellung). Teil 1: Assets.
# Im Tal sind die großen Fichten (spruce_full_01–03, ca. 4 600) und die Bodenpflanze MattedPratia_00 (658, unser „Moos“) als
# MGE-Deko-Foliage gemalt. Damit sie erntbar werden, bekommen sie Foliage-Typen mit ESRPG-Bauteil (Tools/setup_foliage_resources.py):
#   Fichte je Modell eine Ernte-Fichte (ESRPG tauscht beim Axthieb die Instanz gegen TreeClass – mit deren Modell, nicht dem
#   der Instanz; ohne eigene Varianten sähe eine angeschlagene spruce_full_02/03 plötzlich wie 01 aus):
#     01: BP_AshTree_Spruce / BP_AshInstanced_Spruce (gibt es)
#     02/03: BP_AshTree_Spruce_02/_03 (Kind von BP_AshTree_Spruce, DefaultMesh) + BP_AshInstanced_Spruce_02/_03
#   Foliage-Typen FT_AshTree_SpruceValley_01–03 und FT_AshCollectable_MossValley = Kopien der MGE-Typen (Sichtweite,
#   Schatten, LOD wie bisher im Tal), nur Bauteil-Klasse und Kollision wie unsere Mal-Typen (Fichte BlockAll, Moos StaticFoliage).
# Teil 2 (Umstellen im Tal): Tools/convert_valley_foliage.py. Mehrfach ausführbar.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_valley_foliage.py --timeout 300   (Editor offen, kein Play)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-VFOL: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
RES = "/Game/Ash/Items/Resources"
IC_TREE = "/Game/EasySurvivalRPG/Blueprints/Components/InstancedComponents/BP_InstancedComponent_Tree_Base"
SPRUCE = "/Game/Vendor/MedievalGameEnvironment/ThirdParty/PN_interactiveSpruceForest/Meshes/full/"
# Variante, Quell-Foliage-Typ (MGE), Modell, Ernte-Blueprint, Tausch-Teil
TREES = [
    ("01", SPRUCE + "high/F_Spruce_Full_01", SPRUCE + "high/spruce_full_01", "BP_AshTree_Spruce", "BP_AshInstanced_Spruce"),
    ("02", SPRUCE + "high/F_Spruce_Full_02", SPRUCE + "high/spruce_full_02", "BP_AshTree_Spruce_02", "BP_AshInstanced_Spruce_02"),
    ("03", SPRUCE + "low/spruce_full_03_low_FoliageType", SPRUCE + "high/spruce_full_03", "BP_AshTree_Spruce_03", "BP_AshInstanced_Spruce_03"),
]
MOSS_SRC = "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Plants/MattedPratia/F_MattedPratia_00"


def child_bp(path, parent_path):
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset(parent_path).generated_class())
        folder, name = path.rsplit("/", 1)
        tools.create_asset(name, folder, None, f)
        print("ASH-VFOL angelegt", path)
    return unreal.load_asset(path)


def copy_ft(src, dst, component_class, collision_from):
    if not eal.does_asset_exist(dst):
        if not eal.duplicate_asset(src, dst):
            raise RuntimeError(f"ASH-VFOL: Kopie {src} -> {dst} fehlgeschlagen")
        print("ASH-VFOL angelegt", dst)
    ft = unreal.load_asset(dst)
    ft.set_editor_property("component_class", component_class)
    ft.set_editor_property("body_instance", unreal.load_asset(collision_from).get_editor_property("body_instance"))
    return ft


saved = []
for v, src_ft, mesh, harvest, ic in TREES:
    harvest_bp = child_bp(f"{RES}/{harvest}", f"{RES}/BP_AshTree_Spruce") if v != "01" else unreal.load_asset(f"{RES}/{harvest}")
    ic_bp = child_bp(f"{RES}/{ic}", IC_TREE) if v != "01" else unreal.load_asset(f"{RES}/{ic}")
    ic_cdo = unreal.get_default_object(ic_bp.generated_class())
    ic_cdo.set_editor_property("TreeClass", harvest_bp.generated_class())
    ic_cdo.set_editor_property("SpawnOnServerOnly", True)
    unreal.BlueprintEditorLibrary.compile_blueprint(ic_bp)
    harvest_cdo = unreal.get_default_object(harvest_bp.generated_class())   # erst nach dem Kompilieren holen (CDO-Lehre 02.10.)
    harvest_cdo.set_editor_property("DefaultMesh", unreal.load_asset(mesh))
    harvest_cdo.set_editor_property("InstancedComponentClass", ic_bp.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(harvest_bp)
    ft = copy_ft(src_ft, f"{RES}/FT_AshTree_SpruceValley_{v}", ic_bp.generated_class(), f"{RES}/FT_AshTree_Spruce")
    for a in (ic_bp, harvest_bp, ft):
        a.modify()
        saved.append((a.get_name(), eal.save_loaded_asset(a, only_if_is_dirty=False)))
    hc = unreal.get_default_object(harvest_bp.generated_class())
    print("ASH-VFOL Fichte", v, "Modell", hc.get_editor_property("DefaultMesh").get_name(), "Tausch-Teil",
          hc.get_editor_property("InstancedComponentClass").get_name(), "FT-Bauteil", ft.get_editor_property("component_class").get_name(),
          "Kollision", ft.get_editor_property("body_instance").get_editor_property("collision_profile_name"),
          "Sichtweite", ft.get_editor_property("cull_distance"))
moss_ic = unreal.load_asset(f"{RES}/BP_AshInstanced_Moss")
ft = copy_ft(MOSS_SRC, f"{RES}/FT_AshCollectable_MossValley", moss_ic.generated_class(), f"{RES}/FT_AshCollectable_Moss")
ft.modify()
saved.append((ft.get_name(), eal.save_loaded_asset(ft, only_if_is_dirty=False)))
print("ASH-VFOL Moos FT-Bauteil", ft.get_editor_property("component_class").get_name(), "Kollision",
      ft.get_editor_property("body_instance").get_editor_property("collision_profile_name"), "Sichtweite", ft.get_editor_property("cull_distance"))
print("ASH-VFOL gespeichert", saved)
