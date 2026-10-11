# Bogen-Notizen S7even (Kandidaten-Karte 11.10.): Sketchfab-Bögen (CC-BY, Vendor/Sketchfab) zu je EINEM Modell zusammenführen.
# Ausrichtung wie der Quixel-Bogen (liegt auf X, Griff bei +Y mit Außenkante bei +12 cm, Sehne bei -Y, Mitte in X/Z im Ursprung), Größe eingebacken.
#   Jagdbogen (Cool Bow, Incg5764)      -> /Game/Ash/Items/HunterBow/SM_AshHunterBow   alle 3 Teile, 0,35 = 150 cm
#   Langbogen (Primal hunter, minghau)  -> /Game/Ash/Items/Longbow/SM_AshLongbow       Bow_stick, um 7,4° gerade gedreht, 1,2 = 181 cm
#   Legendär  (Bow & Arrow, Froggreen)  -> /Game/Ash/Items/LegendBow/SM_AshLegendBow   ohne Pfeil (Cylinder003 + Kerbe Line021), -95°, 1,5 = 152 cm
# Teile werden kurz im Ursprung der offenen Karte gespawnt und zusammengeführt (Karte wird nicht gespeichert). Wiederholbar.
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/make_bows.py [HunterBow|Longbow|LegendBow …]" --timeout 300
import sys
import unreal

TAG = "ASH-BOWS"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
SF = "/Game/Vendor/Sketchfab"
BOWS = {
    "HunterBow": ([f"{SF}/cool_bow/cool_bow/StaticMeshes/{n}" for n in ("Object_4", "Object_6", "Object_8")], 0.0, 0.35),
    "Longbow": ([f"{SF}/primal_hunter/Bow_stick"], 7.4, 1.2),
    "LegendBow": ([f"{SF}/bow_arrow/{n}" for n in ("Line017", "Line018", "Object001")], -95.0, 1.5),
}
def merge(name, parts, yaw, scale, shift):
    actors = []
    for p in parts:
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0) - shift, unreal.Rotator(0, 0, yaw))
        mesh = unreal.load_asset(p)
        if mesh is None:
            raise RuntimeError(f"{TAG}: {p} fehlt")
        a.static_mesh_component.set_static_mesh(mesh)
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
        actors.append(a)
    path = f"/Game/Ash/Items/{name}/SM_Ash{name}"
    for old in (path, f"/Game/Ash/Items/{name}/SM_SM_Ash{name}"):
        if eal.does_asset_exist(old):
            eal.delete_asset(old)
    opts = unreal.MergeStaticMeshActorsOptions()
    opts.set_editor_property("base_package_name", f"/Game/Ash/Items/{name}/Ash{name}")   # Unreal setzt „SM_“ davor
    opts.set_editor_property("destroy_source_actors", True)
    opts.set_editor_property("spawn_merged_actor", False)
    ms = opts.get_editor_property("mesh_merging_settings")
    ms.set_editor_property("pivot_type", unreal.MeshMergePivotType.WORLD_ORIGIN)
    ms.set_editor_property("merge_materials", False)
    opts.set_editor_property("mesh_merging_settings", ms)
    sme.merge_static_mesh_actors(actors, opts)
    sm = unreal.load_asset(path)
    b = sm.get_bounding_box()
    return sm, b, unreal.Vector((b.max.x + b.min.x) / 2, (b.max.y + b.min.y) / 2, (b.max.z + b.min.z) / 2)


ONLY = [a for a in sys.argv[1:] if a in BOWS]   # optional: nur diese Bögen neu bauen (danach apply_meshes + setup_item_bps)
for name, (parts, yaw, scale) in BOWS.items():
    if ONLY and name not in ONLY:
        continue
    _, b0, c = merge(name, parts, yaw, scale, unreal.Vector(0, 0, 0))   # 1. Lauf misst, 2. Lauf schiebt
    c.y = b0.max.y - 12   # Griff-Außenkante bei +12 cm wie der Quixel-Bogen (±15 × 0,8) -> gleiche Tabellen-Lage in der Hand
    sm, b, c2 = merge(name, parts, yaw, scale, c)
    sme.remove_collisions(sm)
    sme.add_simple_collisions(sm, unreal.ScriptCollisionShapeType.NDOP10_X)
    eal.save_loaded_asset(sm, only_if_is_dirty=False)
    print(f"{TAG} {name}: {[round(getattr(b.max, k) - getattr(b.min, k), 1) for k in 'xyz']} cm, Mitte {[round(v, 1) for v in (c2.x, c2.y, c2.z)]}, "
          f"Materialien {[m.get_editor_property('material_interface').get_name() for m in sm.get_editor_property('static_materials')]}")
