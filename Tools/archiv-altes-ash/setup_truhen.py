# Kapitel 16 (31.10., S7even: drei Truhen): klein aus Stöcken und Stroh für den Anfang, mittel aus Holz, groß aus Hartholz und Eisen.
#  Klein: Building_Chest -> BP_AshChest, Modell SM_AshChest_Small (Tools/blender/make_truhe_klein.py), 10 Plätze.
#  Mittel: neu Ash_ChestMedium -> BP_AshChestMedium, Modell SM_AshChest_Medium (Warzone SM_Chest01, Lager-Nr. 138, ohne Metallabschnitte), 20 Plätze.
#  Groß: Building_StorageChest -> BP_AshStorageChest, Modell Warzone SM_Chest02 (Lager-Nr. 139), 40 Plätze.
# Je Truhe: Modell im BP, ESRPG-Animation aus, Baukollision und Stützpunkte auf das Modell; DT_BuildingObjects: Klasse, Vorschau, Symbol, Name, keine ESRPG-Trümmer.
# Gegenstände und Rezepte kommen danach aus den Quelltabellen (apply_items, apply_recipes), erst wenn die Symbole existieren.
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_truhen.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-TRUHEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
gs = unreal.GeometryScript_AssetUtils
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
DEST = "/Game/Ash/Items/Chest"
WZ = "/Game/Vendor/Medieval_Warzone/"
ES = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/"
ICONS = "/Game/Ash/UI/Icons/T_AshIcon_"
KLEIN, MITTEL, GROSS = DEST + "/SM_AshChest_Small", DEST + "/SM_AshChest_Medium", WZ + "Meshes/SM_Chest02"
TRUHEN = [  # BP-Name, ESRPG-Eltern, Modell, Plätze, Bauzeile (None = neue Zeile aus ash_building_slice.csv), Anzeigename
    ("BP_AshChest", "BP_Building_Chest", KLEIN, 10, "Building_Chest", "Kleine Truhe"),
    ("BP_AshChestMedium", "BP_Building_Chest", MITTEL, 20, None, "Truhe"),
    ("BP_AshStorageChest", "BP_Building_StorageChest", GROSS, 40, "Building_StorageChest", "Große Truhe"),
]


def komplex(m):
    """Kollision = Form selbst"""
    bs = m.get_editor_property("body_setup")
    bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    ns = m.get_editor_property("nanite_settings")
    ns.enabled = True
    m.set_editor_property("nanite_settings", ns)


# 1) Kleine Truhe: FBX holen, Materialien setzen
t = unreal.AssetImportTask()
for k, v in (("filename", "G:/Game/Tools/blender/out/SM_AshChest_Small.fbx"), ("destination_path", DEST), ("automated", True), ("save", True), ("replace_existing", True)):
    t.set_editor_property(k, v)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
klein = unreal.load_asset(KLEIN)
mats = list(klein.static_materials)
for s in mats:
    s.material_interface = unreal.load_asset("/Game/Ash/Items/BeeSkep/MI_AshSkep_Stroh" if "Stroh" in str(s.material_slot_name) else WZ + "Materials/Instances/MI_WoodProps")
klein.set_editor_property("static_materials", mats)
komplex(klein)
eal.save_loaded_asset(klein, only_if_is_dirty=False)
for a in eal.list_assets(DEST, recursive=False):                              # vom FBX mitgebrachte Leer-Materialien
    if a.split(".")[0].split("/")[-1] in ("M_Holz", "M_Stroh"):
        eal.delete_asset(a.split(".")[0])

# 2) Mittlere Truhe: Kopie von SM_Chest01 ohne die Metallabschnitte (Original bleibt)
if not eal.does_asset_exist(MITTEL):
    neu = eal.duplicate_asset(WZ + "Meshes/SM_Chest01", MITTEL)
    dm = unreal.new_object(unreal.DynamicMesh)
    gs.copy_mesh_from_static_mesh_v2(neu, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD(), True)
    liste = gs.get_section_material_list_from_static_mesh(neu, unreal.GeometryScriptMeshReadLOD())
    holz = None
    for i, m in enumerate(liste[0] if isinstance(liste, tuple) else liste):
        if m and m.get_name() == "MI_WoodProps":
            holz = m
        else:
            unreal.GeometryScript_Materials.delete_triangles_by_material_id(dm, i)
    aus = unreal.GeometryScriptCopyMeshToAssetOptions()
    aus.set_editor_property("replace_materials", True)
    aus.set_editor_property("new_materials", [holz])
    gs.copy_mesh_to_static_mesh(dm, neu, aus, unreal.GeometryScriptMeshWriteLOD(), True)
mittel = unreal.load_asset(MITTEL)
komplex(mittel)
eal.save_loaded_asset(mittel, only_if_is_dirty=False)

# 3) Blueprints
for name, eltern, mesh_pfad, plaetze, _, _ in TRUHEN:
    pfad = f"/Game/Ash/Items/{name}"
    if not eal.does_asset_exist(pfad):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset(ES + eltern).generated_class())
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/Ash/Items", None, f)
    bp = unreal.load_asset(pfad)
    mesh = unreal.load_asset(mesh_pfad)
    b = mesh.get_bounding_box()
    ext = unreal.Vector((b.max.x - b.min.x) / 2, (b.max.y - b.min.y) / 2, (b.max.z - b.min.z) / 2)

    def gather():
        out = {}
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
            if o is not None:
                out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), h)
        return out

    comps = gather()
    if not any(n.startswith("AC_AshShowStaticMesh") or n == "AshShowStaticMesh" for n in comps):
        show = unreal.load_asset("/Game/Ash/Items/AC_AshShowStaticMesh").generated_class()
        _, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=comps["DefaultSceneRoot"], new_class=show, blueprint_context=bp))
        if not fail.is_empty():
            raise RuntimeError(f"{TAG}: AC_AshShowStaticMesh an {name} nicht angehängt ({fail})")
        comps = gather()

    def tpl(n):
        o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(comps[n]), bp)
        if o.get_outer().get_name() != bp.generated_class().get_name():
            raise RuntimeError(f"{TAG}: {n} gehört nicht dem Kind {name}")
        return o

    sm = tpl("StaticMesh")
    sm.set_editor_property("static_mesh", mesh)
    sm.set_editor_property("relative_location", unreal.Vector(0, 0, -b.min.z))   # Unterkante auf den Boden
    sk = tpl("SkeletalMesh")
    sk.set_editor_property("skeletal_mesh_asset", None)
    sk.set_editor_property("visible", False)
    col = tpl("BuildCollision")
    col.set_editor_property("box_extent", unreal.Vector(ext.x, ext.y, max(ext.z - 5, 5)))
    col.set_editor_property("relative_location", unreal.Vector((b.max.x + b.min.x) / 2, (b.max.y + b.min.y) / 2, ext.z + 5))
    for n, (sx, sy) in (("SupportChecker", (1, 1)), ("SupportChecker2", (1, -1)), ("SupportChecker3", (-1, -1)), ("SupportChecker4", (-1, 1))):
        if n in comps:
            tpl(n).set_editor_property("relative_location", unreal.Vector(sx * ext.x * 0.7, sy * ext.y * 0.7, 0))
    tpl("ContainerComponent").set_editor_property("Slots", plaetze)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {name}: gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, Modell {[round(2 * v) for v in (ext.x, ext.y, ext.z)]} cm, {plaetze} Plätze")

# 4) Bauzeilen
build = Table("DT_BuildingObjects")
for name, _, mesh_pfad, _, zeile, anzeige in TRUHEN:
    mesh_ref = f"/Script/Engine.StaticMesh'{mesh_pfad}.{mesh_pfad.split('/')[-1]}'"
    klasse = f"/Script/Engine.BlueprintGeneratedClass'/Game/Ash/Items/{name}.{name}_C'"
    if zeile:
        row = dict(build.before[zeile])
        row.update({"Name": text(f"{zeile}.Name", anzeige), "Class": klasse, "StaticMesh": mesh_ref, "DestructibleClass": "None"})
        if eal.does_asset_exist(ICONS + zeile):
            row["Icon"] = icon(ICONS + zeile)
        build.upsert(zeile, row)
    else:
        b2 = next(r for r in read_source("ash_building_slice.csv") if r["row"] == "Ash_ChestMedium")
        row = dict(build.before[b2["template"]])
        row.update({"Handle": handle(BUILD_REF, b2["row"]), "Name": text(f"{b2['row']}.Name", b2["name_de"]), "Class": klasse, "StaticMesh": mesh_ref,
                    "DestructibleClass": "None", "MaxDurability": b2["max_durability"], "RotateByNormal": b2["rotate_by_normal"],
                    "Handles": f'(("Pickup", {handle(ITEMS_REF, b2["pickup_item"])}))'})
        if eal.does_asset_exist(b2["icon"]):
            row["Icon"] = icon(b2["icon"])
        build.upsert(b2["row"], row)
build.commit()
print(f"{TAG} fertig")
