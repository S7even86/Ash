# Werkbank aus Blender nach Ash holen (S7even 20.10., Variante K): Tools/blender/out/SM_AshWorkbench_001.fbx -> /Game/Ash/Items/Workbench/.
# Beide Slots (M_Holz, M_Stamm) bekommen das dunkle Ash-Holz MI_Ash_Holz_Dunkel (Tools/building_meshes_plan.py WOOD_MI), Kollision
# eine einfache Box, vom FBX mitgebrachte Materialien werden entfernt. Wiederholbar (ersetzt).
# Danach: Tools/setup_building_meshes.py, Tools/ash_tables/apply_building_meshes.py, Tools/run_check.sh Tools/check_building_meshes.py.
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/import_workbench.py" --timeout 300
import unreal

TAG = "ASH-WORKBENCHIMPORT"
exec(open("G:/Game/Tools/building_meshes_plan.py", encoding="utf-8").read())
eal = unreal.EditorAssetLibrary
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
SRC = "G:/Game/Tools/blender/out/SM_AshWorkbench_001.fbx"
DEST = "/Game/Ash/Items/Workbench"
t = unreal.AssetImportTask()
for k, v in (("filename", SRC), ("destination_path", DEST), ("automated", True), ("save", True), ("replace_existing", True)):
    t.set_editor_property(k, v)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
paths = [p for p in t.get_editor_property("imported_object_paths")]
mesh_path = [p.split(".")[0] for p in paths if p.split(".")[-1] == "SM_AshWorkbench_001"]
if not mesh_path:
    raise RuntimeError(f"{TAG}: Modell nicht importiert ({paths})")
sm = unreal.load_asset(mesh_path[0])
mi = unreal.load_asset(WOOD_MI)
for i in range(len(sm.get_editor_property("static_materials"))):
    sm.set_material(i, mi)
sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
sub.remove_collisions(sm)
sub.add_simple_collisions(sm, unreal.ScriptCollisionShapeType.BOX)
eal.save_loaded_asset(sm, only_if_is_dirty=False)
for p in eal.list_assets(DEST, True, False):
    if p.split("/")[-1].split(".")[0] in ("M_Holz", "M_Stamm"):
        eal.delete_asset(p.split(".")[0])
b = sm.get_bounding_box()
print(f"{TAG} {mesh_path[0]}: {b.min.x:.0f}..{b.max.x:.0f} x {b.min.y:.0f}..{b.max.y:.0f} x {b.min.z:.0f}..{b.max.z:.0f} cm, "
      f"Slots {[s.material_slot_name for s in sm.get_editor_property('static_materials')]}, Material {mi.get_name()}")
