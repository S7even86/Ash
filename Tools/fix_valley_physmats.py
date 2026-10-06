"""Schritt- und Treffergeräusche im Brushify-Tal (06.10., S7even: "oke alles"; Befund check_valley_esrpg_setup.py C).
ESRPG wählt Schritt-/Treffer-/Fallgeräusche nach dem Oberflächentyp des Physik-Materials unter der Figur (Grass, Sand, Rock, Wood,
Flesh, Water). Die Landschafts-Ebenen des Tals (Brushify-LayerInfos) hatten keins -> überall "Default".
Setzt an den LayerInfos, die die Landschaft von L_AshValley wirklich benutzt (aus den Gewichtungs-Zuordnungen der Landschafts-
Komponenten), ESRPGs vorhandene Physik-Materialien (keine neuen Assets):
  Grass, GrassDry, Forest, ForestDry -> PM_Grass;  Desert, Mud, Puddles, Snow -> PM_Sand (kein Schnee-/Matsch-Typ in ESRPG)
  Standard-Material jedes Landschafts-Teils (ungemalte, automatisch gefärbte Flächen) -> PM_Grass
Die Landschaft baut ihre Kollision danach neu (PostEditChange der LayerInfo). Speichert die geänderten LayerInfos und nur die
Karten-Pakete, die dieser Lauf schmutzig gemacht hat. Vendor-Änderung -> docs/reference/vendor-migrationen.md.
Aufruf: ue_remote.py "G:/Game/Tools/fix_valley_physmats.py" --project Ash   (L_AshValley offen, kein Play;
danach check_valley_esrpg_setup.py und check_valley_surfaces.py im Testspiel)"""
import unreal

TAG = "ASH-PHYSMAT"
MAP = "/Game/Ash/World/Maps/L_AshValley"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
world = ues.get_editor_world()
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")
PM = "/Game/EasySurvivalRPG/Blueprints/PhysicalMaterials/"
MAPPING = {"Grass": "PM_Grass", "GrassDry": "PM_Grass", "Forest": "PM_Grass", "ForestDry": "PM_Grass",
           "Desert": "PM_Sand", "Mud": "PM_Sand", "Puddles": "PM_Sand", "Snow": "PM_Sand"}
ELS = unreal.EditorLoadingAndSavingUtils
before = set(p.get_name() for p in ELS.get_dirty_map_packages())
wpl = unreal.WorldPartitionBlueprintLibrary
wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs() if "Landscape" in str(d.get_editor_property("native_class"))])
infos = {}
# Welche LayerInfos benutzt die Landschaft? Abhängigkeiten der Landschafts-Pakete in der Asset-Registry (die Komponenten geben
# ihre Gewichtungs-Zuordnung in Python nicht heraus)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
opts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True)
for p in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.LandscapeProxy):
    for dep in ar.get_dependencies(p.get_package().get_name(), opts) or []:
        a = unreal.load_asset(str(dep))
        if isinstance(a, unreal.LandscapeLayerInfoObject):
            infos[a.get_path_name()] = a
print(f"{TAG} benutzte Ebenen: {sorted((str(li.get_editor_property('layer_name')), li.get_path_name().split('/')[-1]) for li in infos.values())}")
changed, missing = [], []
for li in infos.values():
    name = str(li.get_editor_property("layer_name"))
    want = MAPPING.get(name)
    if want is None:
        missing.append(name)
        continue
    pm = unreal.load_asset(PM + want)
    if pm is None:
        raise RuntimeError(f"{TAG}: fehlt {PM + want}")
    if li.get_editor_property("phys_material") != pm:
        li.modify()
        li.set_editor_property("phys_material", pm)
        changed.append(f"{name}->{want}")
        unreal.EditorAssetLibrary.save_loaded_asset(li, False)
# Brushify färbt den Großteil automatisch (Hang/Höhe) ohne gemalte Ebene -> dort gilt das Standard-Material des Landschafts-
# Teils (06.10.: 97 von 123 Stichproben "Default", nur gemalte Stellen hatten eine Oberfläche) -> Gras als Standard
grass = unreal.load_asset(PM + "PM_Grass")
for p in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.LandscapeProxy):
    if p.get_editor_property("default_phys_material") != grass:
        p.modify()
        p.set_editor_property("default_phys_material", grass)
        changed.append(f"{p.get_actor_label()} Standard->PM_Grass")
mine = [p for p in ELS.get_dirty_map_packages() if p.get_name() not in before]
saved = ELS.save_packages(mine, True) if mine else True
print(f"{TAG} geändert {changed}, ohne Zuordnung {missing}; Karten-Pakete gespeichert {saved}: {len(mine)}, offen gelassen {len(before)}")
