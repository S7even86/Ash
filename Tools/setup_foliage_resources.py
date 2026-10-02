# Ressourcen als Foliage (02.10.2026, S7even: „wir brauchen die Ressourcen“ – einzeln als Blueprint, viele als Foliage).
# Je Ressource drei Teile unter /Game/Ash/Items/Resources:
#   BP_Ash<Art>_<Name>        Ernte-Blueprint (gibt es schon, Tools/create_resources.py)
#   BP_AshInstanced_<Name>    Tausch-Teil: ESRPG-Instanz-Bauteil (Baum: Kind von BP_InstancedComponent_Tree_Base mit TreeClass,
#                             Sammelobjekt: Kind von BP_InstancedComponent_Collectable mit CollectableActorClass)
#   FT_Ash<Art>_<Name>        Foliage-Typ zum Malen (Kopie des ESRPG-Palmen-/Blumen-Typs: dessen Kollision/Einstellungen,
#                             eigenes Modell, Bauteil-Klasse = Tausch-Teil)
# Der Ernte-Blueprint zeigt mit InstancedComponentClass zurück auf das Tausch-Teil (zum Entfernen/Zurücksetzen der Instanz).
# Erze (BP_AshMine_Copper) bleiben Einzel-Blueprints: ESRPG-Minen haben keinen Foliage-Weg.
# Mehrfach ausführbar. Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_foliage_resources.py --timeout 300 (Editor offen, kein Play)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-FOLRES: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
RES = "/Game/Ash/Items/Resources"
IC = "/Game/EasySurvivalRPG/Blueprints/Components/InstancedComponents"
FT = "/Game/EasySurvivalRPG/FoliageType"
# Name, Ernte-Blueprint, Art (tree/collect), ESRPG-Vorlage für den Foliage-Typ
PLAN = [
    ("Spruce", "BP_AshTree_Spruce", "tree", "FT_Palm_001"),
    ("Oak", "BP_AshTree_Oak", "tree", "FT_Palm_001"),
    ("Berry", "BP_AshCollectable_Berry", "collect", "FT_Flowers_001"),
    ("Moss", "BP_AshCollectable_Herb_Moss", "collect", "FT_Flowers_001"),
    ("Nettle", "BP_AshCollectable_Herb_Nettle", "collect", "FT_Flowers_001"),
    ("Yarrow", "BP_AshCollectable_Herb_Yarrow", "collect", "FT_Flowers_001"),
]


def cls(path):
    return unreal.load_asset(path).generated_class()


def child_bp(path, parent_path):
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", cls(parent_path))
        folder, name = path.rsplit("/", 1)
        tools.create_asset(name, folder, None, f)
        print("ASH-FOLRES angelegt", path)
    return unreal.load_asset(path)


saved = []
for name, harvest, kind, template in PLAN:
    harvest_bp = unreal.load_asset(f"{RES}/{harvest}")
    # Tausch-Teil
    parent = f"{IC}/BP_InstancedComponent_Tree_Base" if kind == "tree" else f"{IC}/BP_InstancedComponent_Collectable"
    ic_bp = child_bp(f"{RES}/BP_AshInstanced_{name}", parent)
    ic_cdo = unreal.get_default_object(ic_bp.generated_class())
    ic_cdo.set_editor_property("TreeClass" if kind == "tree" else "CollectableActorClass", harvest_bp.generated_class())
    ic_cdo.set_editor_property("SpawnOnServerOnly", True)
    unreal.BlueprintEditorLibrary.compile_blueprint(ic_bp)
    # Standardobjekt erst jetzt holen: das Kompilieren des Tausch-Teils (verweist auf den Ernte-Blueprint) erneuert es,
    # ein vorher geholtes Objekt ist danach veraltet und Änderungen daran gehen verloren (02.10. so passiert)
    harvest_cdo = unreal.get_default_object(harvest_bp.generated_class())
    # Foliage-Typ als Kopie der ESRPG-Vorlage
    ft_path = f"{RES}/FT_Ash{'Tree' if kind == 'tree' else 'Collectable'}_{name}"
    if not eal.does_asset_exist(ft_path):
        eal.duplicate_asset(f"{FT}/{template}", ft_path)
        print("ASH-FOLRES angelegt", ft_path)
    ft = unreal.load_asset(ft_path)
    ft.set_editor_property("mesh", harvest_cdo.get_editor_property("DefaultMesh"))
    ft.set_editor_property("component_class", ic_bp.generated_class())
    # Ernte-Blueprint zeigt zurück auf das Tausch-Teil
    harvest_cdo.set_editor_property("InstancedComponentClass", ic_bp.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(harvest_bp)
    for a in (ic_bp, ft, harvest_bp):
        a.modify()
        saved.append((a.get_name(), eal.save_loaded_asset(a, only_if_is_dirty=False)))
    print("ASH-FOLRES", name, "Modell", ft.get_editor_property("mesh").get_name(), "Bauteil", ft.get_editor_property("component_class").get_name(),
          "Baum-Klasse", ic_cdo.get_editor_property("TreeClass" if kind == "tree" else "CollectableActorClass").get_name())
    print("ASH-FOLRES", name, "Ernte-Blueprint -> Tausch-Teil", unreal.get_default_object(harvest_bp.generated_class()).get_editor_property("InstancedComponentClass"))
print("ASH-FOLRES gespeichert", saved)
