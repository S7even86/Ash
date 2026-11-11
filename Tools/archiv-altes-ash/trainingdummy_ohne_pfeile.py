# Zielattrappe (S7even 29.10.: „standardmäßig hat das Puppenmesh schon Pfeile stecken, diese müssen entfernt werden, dass es sauber ist“).
# Kopie der Strohpuppe SM_BC_Training_Dummy (Vendor/YI_BanditCamp, bleibt unverändert) nach /Game/Ash/Items/TrainingDummy/SM_AshTrainingDummy_001,
# ohne die drei steckenden Pfeile: im Seil-Material (Material 0) die Teile vor dem Oberkörper (Bauteil beginnt bei y > 5 cm), das sind
# je Pfeil ein Schaft (38 Dreiecke) und vier Federn – 15 Teile. Gemessen 29.10.: Oberkörper y −16 … 14, Pfeile y 6 … 43.
# Wiederholbar (überschreibt die Kopie). Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/trainingdummy_ohne_pfeile.py"
import unreal
TAG = "ASH-PUPPENMODELL"
QUELLE = "/Game/Vendor/YI_BanditCamp/Meshes/Training_Dummy/SM_BC_Training_Dummy"
ZIEL = "/Game/Ash/Items/TrainingDummy/SM_AshTrainingDummy_001"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
GS = unreal
if not eal.does_asset_exist(ZIEL):
    eal.duplicate_asset(QUELLE, ZIEL)
ziel = unreal.load_asset(ZIEL)

dm = unreal.DynamicMesh()
dm, _ = GS.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(unreal.load_asset(QUELLE), dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
vorher = GS.GeometryScript_MeshQueries.get_num_triangle_i_ds(dm)
pool = unreal.DynamicMeshPool()
_, teile_mat, ids = GS.GeometryScript_MeshDecomposition.split_mesh_by_material_i_ds(dm, mesh_pool=pool)
seil = teile_mat[list(ids).index(0)]
_, teile = GS.GeometryScript_MeshDecomposition.split_mesh_by_components(seil, mesh_pool=pool)
bleiben, weg = [], 0
for t in teile:
    if GS.GeometryScript_MeshQueries.get_mesh_bounding_box(t).min.y > 5.0:
        weg += 1
    else:
        bleiben.append(t)
if weg != 15:
    raise RuntimeError(f"{TAG}: {weg} Pfeil-Teile gefunden, erwartet 15 (3 Schäfte, 12 Federn) – Modell geändert?")
# Seil ganz raus, die Seil-Teile ohne Pfeile wieder anhängen (Material-Nummer 0 bleibt an den Dreiecken)
GS.GeometryScript_Materials.delete_triangles_by_material_id(dm, 0)
for t in bleiben:
    GS.GeometryScript_MeshEdits.append_mesh(dm, t, unreal.Transform())
nachher = GS.GeometryScript_MeshQueries.get_num_triangle_i_ds(dm)
opt = unreal.GeometryScriptCopyMeshToAssetOptions()
opt.set_editor_property("enable_recompute_normals", False)
opt.set_editor_property("enable_recompute_tangents", False)
GS.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, ziel, opt, unreal.GeometryScriptMeshWriteLOD())
print(f"{TAG} {weg} Pfeil-Teile entfernt, Dreiecke {vorher} -> {nachher}, gespeichert {eal.save_loaded_asset(ziel, only_if_is_dirty=False)}")
