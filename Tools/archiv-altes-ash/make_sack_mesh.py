# Beutesack/Grab: verkleinerte Kopie des Jutesacks SM_BurlapBag_Dirty (Original 1,19 × 0,76 × 1,29 m) als /Game/Ash/Items/SM_AshLootSack.
# Eigenes Modell statt Bauteil-Skalierung: ESRPG erzeugt den Beutesack mit „Override Root Scale“ – das Modell ist die Wurzel, eine
# Skalierung in der Vorlage würde beim Erzeugen auf 1 gesetzt (Handtest S7even 10.10.: „Lootbags viel zu groß“).
# Aufruf: ue_remote.py "G:/Game/Tools/make_sack_mesh.py [--force]" --project Ash --timeout 120   (kein Play); --force berechnet neu
import sys
import unreal
TAG = "ASH-SACKMESH"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
SRC = "/Game/Vendor/Modular_MedievalTown_WI/Meshes/Props/SM_BurlapBag_Dirty"
DST = "/Game/Ash/Items/SM_AshLootSack"
SCALE = 0.35
AU, NA, MT = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_NewAssetUtils, unreal.GeometryScript_MeshTransforms
eal = unreal.EditorAssetLibrary
if eal.does_asset_exist(DST) and "--force" not in sys.argv:
    print(f"{TAG} vorhanden – übersprungen (--force rechnet neu)")
else:
    sm = unreal.load_asset(SRC)
    dm = unreal.DynamicMesh()
    AU.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    MT.scale_mesh(dm, unreal.Vector(SCALE, SCALE, SCALE), unreal.Vector(0, 0, 0), True)
    if eal.does_asset_exist(DST):    # an Ort und Stelle überschreiben (Verweise bleiben)
        new = unreal.load_asset(DST)
        _, outcome = AU.copy_mesh_to_static_mesh(dm, new, unreal.GeometryScriptCopyMeshToAssetOptions(), unreal.GeometryScriptMeshWriteLOD())
    else:
        new, outcome = NA.create_new_static_mesh_asset_from_mesh(dm, DST, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
    if not new or outcome != unreal.GeometryScriptOutcomePins.SUCCESS:
        raise RuntimeError(f"{TAG}: nicht geschrieben ({outcome})")
    new.set_editor_property("static_materials", sm.get_editor_property("static_materials"))
    sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    sme.remove_collisions(new)
    sme.add_simple_collisions(new, unreal.ScriptCollisionShapeType.BOX)
    eal.save_loaded_asset(new, only_if_is_dirty=False)
b = unreal.load_asset(DST).get_bounds()
print(f"{TAG} {DST.split('/')[-1]}: {b.box_extent.x * 2:.0f} × {b.box_extent.y * 2:.0f} × {b.box_extent.z * 2:.0f} cm")
