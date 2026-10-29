# Bienenkorb in Ash zusammensetzen (Kapitel 16, S7even 29.10.: Strohkorb statt Farm-Kasten, „diesmal in guter Quali“).
#  1. Korb Tools/blender/out/SM_AshBeeSkep_Korb.fbx (Tools/blender/make_bienenkorb.py) -> /Game/Ash/Items/BeeSkep/,
#     Slot Stroh = eigenes Kind MI_AshSkep_Stroh von Brushify MI_Rope2 (Seil, strohgelb getönt; Wahl aus vier Proben 29.10.),
#     Weidenbänder = Brushify MI_Wood_Brown, Innen = Brushify MI_Black.
#  2. Ständer: breiter gesägter Megascans-Baumstumpf mit Pilzen (MedievalGameEnvironment SM_OldStump), auf 42 cm Höhe gebracht, Korb mittig auf der Schnittfläche (Mitte der obersten Punkte, nicht der Wurzeln).
#  3. Beides am Weltursprung zu SM_AshBeeSkep_001 verschmelzen (Pivot unten Mitte, Flugloch +Y), Nanite an, Kollision = Form selbst.
# Wiederholbar (ersetzt). Speichert an der offenen Karte nichts. Aufruf (Ash-Editor offen, kein Play):
#   ue_remote.py "G:/Game/Tools/build_bienenkorb.py" --timeout 600
import unreal

TAG = "ASH-BIENENKORB"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
SRC = "G:/Game/Tools/blender/out/SM_AshBeeSkep_Korb.fbx"
DEST = "/Game/Ash/Items/BeeSkep"
B = "/Game/Vendor/Brushify/DesignPacks/"
STROH = B + "Fantasy/Props/Well/MI_Rope2"
BAND = B + "MasterMaterial/Presets/Wood/MI_Wood_Brown"
DUNKEL = B + "MasterMaterial/Presets/SolidColors/MI_Black"
STUMPF = "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/OldStump/SM_OldStump"
STUMPF_H = 42.0

# --- 1. Korb importieren, Materialien ----------------------------------------------------------------------------------
t = unreal.AssetImportTask()
for k, v in (("filename", SRC), ("destination_path", DEST), ("automated", True), ("save", True), ("replace_existing", True)):
    t.set_editor_property(k, v)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
korb = unreal.load_asset(f"{DEST}/SM_AshBeeSkep_Korb")
if not korb:
    raise RuntimeError(f"{TAG}: Korb nicht importiert ({list(t.get_editor_property('imported_object_paths'))})")
pfad = f"{DEST}/MI_AshSkep_Stroh"
stroh = unreal.load_asset(pfad) if eal.does_asset_exist(pfad) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
    "MI_AshSkep_Stroh", DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
mel.set_material_instance_parent(stroh, unreal.load_asset(STROH))
print(f"{TAG} Strohfarbe gesetzt", mel.set_material_instance_vector_parameter_value(stroh, "BaseLayer_Tint", unreal.LinearColor(0.80, 0.60, 0.30, 1.0)))
eal.save_loaded_asset(stroh, only_if_is_dirty=False)
mats = list(korb.static_materials)
for s in mats:
    n = str(s.material_slot_name)
    s.material_interface = unreal.load_asset(BAND if "Band" in n else DUNKEL if "Dunkel" in n else pfad)
korb.set_editor_property("static_materials", mats)
eal.save_loaded_asset(korb, only_if_is_dirty=False)
for a in eal.list_assets(DEST, recursive=False):                          # vom FBX mitgebrachte Leer-Materialien
    if a.split(".")[0].split("/")[-1] in ("M_Stroh", "M_Band", "M_Dunkel"):
        eal.delete_asset(a.split(".")[0])

# --- 2. Stumpf und Korb setzen -------------------------------------------------------------------------------------------
stumpf = unreal.load_asset(STUMPF)
sb = stumpf.get_bounding_box()
s = STUMPF_H / (sb.max.z - sb.min.z)
oben = [v for v in unreal.ProceduralMeshLibrary.get_section_from_static_mesh(stumpf, 0, 0)[0] if v.z > sb.max.z - 0.12 * (sb.max.z - sb.min.z)]
cx, cy = sum(v.x for v in oben) / len(oben) * s, sum(v.y for v in oben) / len(oben) * s   # Mitte der Schnittfläche, nicht der Wurzeln
ak = eas.spawn_actor_from_object(korb, unreal.Vector(0, 0, STUMPF_H - 1.0))   # 1 cm in die Schnittfläche gedrückt
ast = eas.spawn_actor_from_object(stumpf, unreal.Vector(-cx, -cy, -sb.min.z * s))
ast.set_actor_scale3d(unreal.Vector(s, s, s))
print(f"{TAG} Stumpf {[round((v1 - v0) * s) for v0, v1 in ((sb.min.x, sb.max.x), (sb.min.y, sb.max.y), (sb.min.z, sb.max.z))]} cm (Skalierung {s:.2f})")

# --- 3. Verschmelzen -----------------------------------------------------------------------------------------------------
ziel = f"{DEST}/SM_AshBeeSkep_001"                                         # Unreal setzt beim Verschmelzen selbst „SM_“ davor
if eal.does_asset_exist(ziel):
    eal.delete_asset(ziel)
mm = unreal.MeshMergingSettings()
ns = mm.get_editor_property("nanite_settings")
ns.set_editor_property("enabled", True)
mm.set_editor_property("nanite_settings", ns)
mm.set_editor_property("pivot_type", unreal.MeshMergePivotType.WORLD_ORIGIN)   # Pivot = Weltursprung (Stumpf unten Mitte)
opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=True, spawn_merged_actor=False, base_package_name=f"{DEST}/AshBeeSkep_001", mesh_merging_settings=mm)
ok = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).merge_static_mesh_actors([ast, ak], opt)
sm = unreal.load_asset(ziel)
bs = sm.get_editor_property("body_setup")
bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
sm.set_editor_property("body_setup", bs)
eal.save_loaded_asset(sm, only_if_is_dirty=False)
b = sm.get_bounding_box()
print(f"{TAG} verschmolzen: {[round(v) for v in (b.min.x, b.min.y, b.min.z)]}..{[round(v) for v in (b.max.x, b.max.y, b.max.z)]} cm, "
      f"{sm.get_num_triangles(0)} Dreiecke, Slots {[str(x.material_interface.get_name()) for x in sm.static_materials]}")
