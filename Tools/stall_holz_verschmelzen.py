# Tier-Kapitel 1.11. (S7even hat Maße und Dach von Hand gebaut): verschmilzt die Teil_*-Komponenten von BP_AshStall_Holz zu SM_AshStall_Holz, nimmt sie aus dem Blueprint und zieht Maße, Bauzeile und Testkarte nach. Türen (Beweg*) bleiben einzeln.
# Lage und Modelle der Teile landen zur Sicherheit in stall_beweglich.json ("holz_hand"). Aufruf: ue_remote.py "G:/Game/Tools/stall_holz_verschmelzen.py" --project Ash --timeout 240   (kein Play)
import json
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-HOLZ"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BEL = unreal.BlueprintEditorLibrary
ZIEL = "/Game/Ash/Systems/Farming/Stall/SM_AshStall_HolzFertig"   # neuer Name: das benutzte alte Modell zu löschen ließ den Editor über 30 Minuten Verweise suchen
if unreal.load_asset(ZIEL):
    raise RuntimeError(f"{TAG}: {ZIEL} gibt es schon")
J = "G:/Game/Tools/stall_beweglich.json"
bp = unreal.load_asset("/Game/Ash/Systems/Farming/BP_AshStall_Holz")


def comps():
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_object_for_blueprint(d, bp)
        if o:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, o))
    return out


# Weltlage über einen Probe-Stall im Ursprung, so zählen auch Teile, die an einem anderen Teil hängen
probe = eas.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
teile, ak = [], []
for k in probe.get_components_by_class(unreal.StaticMeshComponent):
    if not k.get_name().startswith("Teil_") or not k.static_mesh:
        continue
    tf = k.get_world_transform()
    r = tf.rotation.rotator()
    mats = [m.get_path_name() for m in k.get_materials()]
    teile.append({"name": k.get_name(), "netz": k.static_mesh.get_path_name(), "ort": [tf.translation.x, tf.translation.y, tf.translation.z], "dreh": [r.roll, r.pitch, r.yaw], "gr": [tf.scale3d.x, tf.scale3d.y, tf.scale3d.z], "mats": mats})
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, tf.translation, r)
    a.set_actor_scale3d(tf.scale3d)
    a.static_mesh_component.set_static_mesh(k.static_mesh)
    for i, m in enumerate(k.get_materials()):
        a.static_mesh_component.set_material(i, m)
    ak.append(a)
eas.destroy_actor(probe)
if not ak:
    # Teile schon aus dem Blueprint genommen: aus der Sicherung neu verschmelzen
    teile = json.load(open(J, encoding="utf-8"))["holz_hand"]
    for t in teile:
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*t["ort"]), unreal.Rotator(roll=t["dreh"][0], pitch=t["dreh"][1], yaw=t["dreh"][2]))
        a.set_actor_scale3d(unreal.Vector(*t["gr"]))
        a.static_mesh_component.set_static_mesh(unreal.load_asset(t["netz"]))
        for i, q in enumerate(t["mats"]):
            a.static_mesh_component.set_material(i, unreal.load_asset(q))
        ak.append(a)
if len(ak) < 50:
    for a in ak:
        eas.destroy_actor(a)
    raise RuntimeError(f"{TAG}: nur {len(ak)} Teile")
daten = json.load(open(J, encoding="utf-8"))
daten["holz_hand"] = teile
json.dump(daten, open(J, "w", encoding="utf-8"), indent=0)
s = unreal.MeshMergingSettings()
s.set_editor_property("merge_physics_data", True)
s.set_editor_property("merge_materials", False)
s.set_editor_property("bake_vertex_data_to_mesh", True)   # House-Forge-Materialien färben über die Scheitelpunktfarben, ohne das wird das Holz hell (S7even 1.11.)
typ = type(s.get_editor_property("pivot_type"))
s.set_editor_property("pivot_type", typ.WORLD_ORIGIN if hasattr(typ, "WORLD_ORIGIN") else [getattr(typ, n) for n in dir(typ) if "ORIGIN" in n or "ZERO" in n][0])
o = unreal.MergeStaticMeshActorsOptions()
o.set_editor_property("base_package_name", ZIEL.replace("/SM_AshStall", "/AshStall"))
o.set_editor_property("destroy_source_actors", False)
o.set_editor_property("spawn_merged_actor", False)
o.set_editor_property("mesh_merging_settings", s)
print(TAG, "verschmolzen", sme.merge_static_mesh_actors(ak, o), len(ak))
for a in ak:
    eas.destroy_actor(a)
m = unreal.load_asset(ZIEL)
if not m:
    raise RuntimeError(f"{TAG}: kein Modell entstanden, Blueprint unverändert")
n = m.get_editor_property("nanite_settings")
n.set_editor_property("enabled", True)
m.set_editor_property("nanite_settings", n)
b = m.get_editor_property("body_setup")
if b:
    b.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)   # Türöffnungen bleiben begehbar
print(TAG, "Modell gespeichert", eal.save_loaded_asset(m, only_if_is_dirty=False))
bb = m.get_bounding_box()
print(TAG, "Maße cm", [round(v) for v in (bb.min.x, bb.max.x, bb.min.y, bb.max.y, bb.min.z, bb.max.z)], "Dreiecke", m.get_num_triangles(0), "Materialien", [x.material_interface.get_name() for x in m.static_materials])
# Blueprint: Teile raus, Modell rein, Maße wie setup_zucht
c = comps()
wurzel = sds.k2_gather_subobject_data_for_blueprint(bp)[0]
for name, (h, _o) in c.items():
    if name.startswith("Teil_"):
        sds.delete_subobject(wurzel, h, bp)
BEL.compile_blueprint(bp)
c = comps()
tpl = lambda x: c[x][1]
tpl("StaticMesh").set_editor_property("static_mesh", m)
mx, my = (bb.max.x + bb.min.x) / 2, (bb.max.y + bb.min.y) / 2
tpl("BuildCollision").set_editor_property("box_extent", unreal.Vector((bb.max.x - bb.min.x) / 2 * .9, (bb.max.y - bb.min.y) / 2 * .9, 120))
tpl("BuildCollision").set_editor_property("relative_location", unreal.Vector(mx, my, 200))
for x, loc in (("SupportChecker", (1, 1)), ("SupportChecker2", (1, -1)), ("SupportChecker3", (-1, -1)), ("SupportChecker4", (-1, 1))):
    if x in c:
        tpl(x).set_editor_property("relative_location", unreal.Vector(mx + loc[0] * 150, my + loc[1] * 150, 0))
tpl("AshAnzeige").set_editor_property("relative_location", unreal.Vector(0, 0, bb.max.z + 60))
BEL.compile_blueprint(bp)
bp.modify()
print(TAG, "Blueprint", eal.save_loaded_asset(bp, only_if_is_dirty=False), "Teile übrig", [x for x in comps() if x.startswith("Teil_")])
# Bauzeile
build = Table("DT_BuildingObjects")
row = dict(build.before["Ash_Stall_Holz"])
row["StaticMesh"] = f"/Script/Engine.StaticMesh'{ZIEL}.{ZIEL.split('/')[-1]}'"
build.upsert("Ash_Stall_Holz", row)
build.commit()
# Testkarte: die Ställe tragen das Modell selbst
k = bp.generated_class()
for a in eas.get_all_level_actors():
    if a.get_class() == k:
        for x in a.get_components_by_class(unreal.StaticMeshComponent):
            if x.get_name() == "StaticMesh":
                x.set_static_mesh(m)
                print(TAG, "Karte", a.get_actor_label())
print(TAG, "Karte gespeichert", les.save_current_level())
print(TAG, "offen", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
