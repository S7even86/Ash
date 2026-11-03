# 02.11. Glasflasche (S7even: SM_Pirate_Bottle_00 „bitte mit korken“): Flasche und Korken aus Vendor/Ship/Pirate zu einem festen Modell zusammenführen,
# Drehpunkt unten mittig. Ziel: /Game/Ash/Items/Potions/WaterJar/SM_AshWaterJar_002 (Ordner S7even 02.11.). Das alte _001 bleibt, bis S7even es zum Löschen freigibt.
# Aufruf: ue_remote.py "G:/Game/Tools/glasflasche_bauen.py" --project Ash   (kein Play; speichert nur das neue Modell, die Karte nicht)
import unreal

TAG = "ASH-FLASCHE"
QUELLE = "/Game/Vendor/Ship/Pirate/Meshes/"
ZIEL = "/Game/Ash/Items/Potions/WaterJar/SM_AshWaterJar_002"
KORKEN_RAUS = 0.55   # Anteil der Korkenhöhe, der oben aus dem Hals schaut

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
eal = unreal.EditorAssetLibrary
flasche = unreal.load_asset(QUELLE + "SM_Pirate_Bottle_00")
korken = unreal.load_asset(QUELLE + "SM_Pirate_Cork_00")
fb, kb = flasche.get_bounding_box(), korken.get_bounding_box()
khoehe = kb.max.z - kb.min.z
kz = fb.max.z - khoehe * (1 - KORKEN_RAUS) - kb.min.z

hilfe = []
try:
    for sm, ort in ((flasche, unreal.Vector(0, 0, -fb.min.z)), (korken, unreal.Vector(0, 0, kz - fb.min.z))):
        h = eas.spawn_actor_from_class(unreal.StaticMeshActor, ort, unreal.Rotator(0, 0, 0))
        h.static_mesh_component.set_static_mesh(sm)
        hilfe.append(h)
    ms = unreal.MeshMergingSettings()
    ms.set_editor_property("merge_materials", False)
    ms.set_editor_property("pivot_type", unreal.MeshMergePivotType.WORLD_ORIGIN)
    opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=False, spawn_merged_actor=False,
                                              base_package_name="/Game/Ash/Items/Potions/WaterJar/AshWaterJar_002", mesh_merging_settings=ms)
    if eal.does_asset_exist(ZIEL):
        eal.delete_asset(ZIEL)
    sms.merge_static_mesh_actors(hilfe, opt)
finally:
    for h in hilfe:
        eas.destroy_actor(h)
mesh = unreal.load_asset(ZIEL)
if mesh is None:
    raise RuntimeError(f"{TAG}: Zusammenführen ergab kein Modell")
sms.remove_collisions(mesh)
sms.add_simple_collisions(mesh, unreal.ScriptingCollisionShapeType.BOX)
b = mesh.get_bounding_box()
print(f"{TAG} {ZIEL}: {b.max.z - b.min.z:.1f} cm hoch, {b.max.x - b.min.x:.1f} breit, unten {b.min.z:.2f}, Materialien "
      f"{[m.material_interface.get_name() if m.material_interface else None for m in mesh.get_editor_property('static_materials')]}, gespeichert {eal.save_asset(ZIEL, only_if_is_dirty=False)}")
