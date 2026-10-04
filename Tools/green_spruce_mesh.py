"""Grüne Fichte auch nach dem Axthieb (04.10.): ESRPG tauscht die gemalte Fichte beim Treffer gegen BP_AshTree_Spruce mit
dessen DefaultMesh – ein Override am Foliage-Typ wirkt dort nicht. Daher eigenes Modell SM_AshTree_Spruce_Gruen (Kopie von
spruce_full_01, Blatt-Platz = MI_Ash_Fichte_Blatt aus Tools/green_spruce.py) für Foliage-Typ und Ernte-Blueprint; Override am
Foliage-Typ wieder leer. Lädt vorher alle Gelände-/Foliage-Teile (Foliage-Typ-Änderung aktualisiert alle Instanzen).
Aufruf: ue_remote.py "G:/Game/Tools/green_spruce_mesh.py" --project Ash   (L_AshValley offen, kein Play)"""
import unreal

TAG = "ASH-FICHTE"
eal = unreal.EditorAssetLibrary
SRC = "/Game/Vendor/MedievalGameEnvironment/ThirdParty/PN_interactiveSpruceForest/Meshes/full/high/spruce_full_01"
DST = "/Game/Ash/Items/Resources/SM_AshTree_Spruce_Gruen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
wpl = unreal.WorldPartitionBlueprintLibrary
wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()
                 if any(k in str(d.get_editor_property("native_class")) for k in ("Landscape", "InstancedFoliageActor"))])
if not eal.does_asset_exist(DST):
    eal.duplicate_asset(SRC, DST)
mesh = unreal.load_asset(DST)
mi = unreal.load_asset("/Game/Ash/World/Regions/Valley/MI_Ash_Fichte_Blatt")
mesh.modify()
mesh.set_material(1, mi)
eal.save_loaded_asset(mesh, False)
ft = unreal.load_asset("/Game/Ash/Items/Resources/FT_AshTree_Spruce")
ft.modify()
ft.set_editor_property("mesh", mesh)
ft.set_editor_property("override_materials", [])
eal.save_loaded_asset(ft, False)
bp = unreal.load_asset("/Game/Ash/Items/Resources/BP_AshTree_Spruce")
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("DefaultMesh", mesh)
eal.save_loaded_asset(bp, False)
print(f"{TAG} Modell {mesh.get_name()} Platz 1 = {mesh.get_material(1).get_name()}; FT + BP_AshTree_Spruce umgestellt; "
      f"Karte gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
