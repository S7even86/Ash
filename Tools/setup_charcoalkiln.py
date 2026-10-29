# Kapitel 16 (29.10.): Station Köhlermeiler, nach dem Muster von Tools/setup_tanningrack.py.
#  1. BP /Game/Ash/Items/BP_AshCharcoalKiln = Kind von BP_Building_Mortar: Modell SM_AshCharcoalKiln_001 (Tools/build_koehlermeiler.py, Öffnung +Y),
#     Baukollision/Stützpunkte auf das Modell, CraftingComponent -> Rezeptliste „CharcoalKiln“, AC_AshShowStaticMesh, AC_AshCraftLook
#     (Tools/setup_craftlook.py, Modell bleibt gleich). S7even „wenn er brennt Rauch und Feuer“: drei Niagara-Bauteile mit Tag „AshAktiv“
#     (Rauch über dem Rauchloch, Feuer und Glut in der Öffnung, MedievalGameEnvironment), aus beim Start, repliziert; AC_AshCraftLook schaltet
#     sie auf dem Server an, solange gebrannt wird.
#  2. DT_CraftingLists: neue Zeile „CharcoalKiln“ (leer; Rezepte hängt apply_crafting_lists.py an).
#  3. DT_BuildingObjects: Zeile Ash_CharcoalKiln aus ash_building_slice.csv.
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_charcoalkiln.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-CHARCOALKILN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BP = "/Game/Ash/Items/BP_AshCharcoalKiln"
PARENT = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Mortar"
MESH = "/Game/Ash/Items/CharcoalKiln/SM_AshCharcoalKiln_001"
FX = "/Game/Vendor/MedievalGameEnvironment/Effects/"
EFFEKTE = {"AshRauch": (FX + "NS_Smoke", (0, 0, 126), 1.0), "AshFeuer": (FX + "Flames/NS_Fire", (0, 100, 8), 0.5),
           "AshGlut": (FX + "Embers/NS_Embers", (0, 108, 10), 0.6)}
LISTS_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_CraftingLists.DT_CraftingLists'"

# 1) Blueprint
if not eal.does_asset_exist(BP):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(PARENT).generated_class())
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshCharcoalKiln", "/Game/Ash/Items", None, f)
bp = unreal.load_asset(BP)
mesh = unreal.load_asset(MESH)
b = mesh.get_bounding_box()
ext = unreal.Vector((b.max.x - b.min.x) / 2, (b.max.y - b.min.y) / 2, (b.max.z - b.min.z) / 2)
cx, cy = (b.max.x + b.min.x) / 2, (b.max.y + b.min.y) / 2
comps = {}
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    o = sdl.get_associated_object(d)
    if o is not None:
        comps.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, d))
def tpl(name):
    o = sdl.get_object_for_blueprint(comps[name][1], bp)
    if o.get_outer().get_name() != bp.generated_class().get_name():
        raise RuntimeError(f"{TAG}: {name} gehört nicht dem Kind")
    return o
sm = tpl("StaticMesh")
sm.set_editor_property("static_mesh", mesh)
sm.set_editor_property("relative_location", unreal.Vector(0, 0, 0))   # Pivot liegt schon unten in der Kuppelmitte, Effekte sitzen relativ dazu
sk = tpl("SkeletalMesh")
sk.set_editor_property("skeletal_mesh_asset", None)
sk.set_editor_property("visible", False)
col = tpl("BuildCollision")
col.set_editor_property("box_extent", unreal.Vector(ext.x, ext.y, ext.z - 5))
col.set_editor_property("relative_location", unreal.Vector(0, 0, ext.z + 5))
dx, dy = ext.x * 0.8, ext.y * 0.8
for name, loc in (("SupportChecker", (dx, dy)), ("SupportChecker2", (dx, -dy)), ("SupportChecker3", (-dx, -dy)), ("SupportChecker4", (-dx, dy))):
    if name in comps:
        tpl(name).set_editor_property("relative_location", unreal.Vector(loc[0], loc[1], 0))
cc = tpl("CraftingComponent")
handle_t = cc.get_editor_property("CraftingListHandle")
handle_t.set_editor_property("row_name", "CharcoalKiln")
cc.set_editor_property("CraftingListHandle", handle_t)
if "AC_AshShowStaticMesh" not in comps:
    show = unreal.load_asset("/Game/Ash/Items/AC_AshShowStaticMesh").generated_class()
    root = comps.get("DefaultSceneRoot", next(iter(comps.values())))[0]
    hh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=show, blueprint_context=bp))
    if not fail.is_empty():
        raise RuntimeError(f"{TAG}: AC_AshShowStaticMesh nicht angehängt ({fail})")
if "AC_AshCraftLook" not in comps:
    look = unreal.load_asset("/Game/Ash/Items/AC_AshCraftLook").generated_class()
    root = comps.get("DefaultSceneRoot", next(iter(comps.values())))[0]
    hh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=look, blueprint_context=bp))
    if not fail.is_empty():
        raise RuntimeError(f"{TAG}: AC_AshCraftLook nicht angehängt ({fail})")
    comps = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            comps.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, d))
lk = tpl(next(n for n in comps if n.startswith("AC_AshCraftLook")))
lk.set_editor_property("MeshLeer", mesh)
lk.set_editor_property("MeshAktiv", mesh)
root = comps.get("DefaultSceneRoot", next(iter(comps.values())))[0]
for name, (asset, ort, groesse) in EFFEKTE.items():
    if name not in comps:
        hh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.NiagaraComponent, blueprint_context=bp))
        if not fail.is_empty():
            raise RuntimeError(f"{TAG}: {name} nicht angehängt ({fail})")
        sds.rename_subobject(hh, unreal.Text(name))
        comps[name] = (hh, sds.k2_find_subobject_data_from_handle(hh))
    nc = tpl(name)
    nc.set_editor_property("asset", unreal.load_asset(asset))
    nc.set_editor_property("auto_activate", False)
    nc.set_editor_property("replicates", True)   # bIsActive repliziert: der Server schaltet, Gäste sehen es
    nc.set_editor_property("component_tags", ["AshAktiv"])
    nc.set_editor_property("relative_location", unreal.Vector(*ort))
    nc.set_editor_property("relative_scale3d", unreal.Vector(groesse, groesse, groesse))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(f"{TAG} BP gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, Modell {[round(2 * v) for v in (ext.x, ext.y, ext.z)]} cm")

# 2) Rezeptliste
lists = Table("DT_CraftingLists")
if "CharcoalKiln" not in lists.before:
    row = dict(lists.before["Mortar"])
    row.update({"ID": "CharcoalKiln", "Blueprints": "()"})
    lists.upsert("CharcoalKiln", row)
    lists.commit()
print(f"{TAG} Rezeptliste CharcoalKiln vorhanden")

# 3) Bauzeile
build = Table("DT_BuildingObjects")
for b2 in read_source("ash_building_slice.csv"):
    if b2["row"] != "Ash_CharcoalKiln":
        continue
    row = dict(build.before[b2["template"]])
    row.update({"Handle": handle(BUILD_REF, b2["row"]), "Name": text(f"{b2['row']}.Name", b2["name_de"]),
                "Class": f"/Script/Engine.BlueprintGeneratedClass'{b2['class']}'",
                "StaticMesh": f"/Script/Engine.StaticMesh'{b2['static_mesh']}'", "Icon": icon(b2["icon"]),
                "DestructibleClass": "None", "MaxDurability": b2["max_durability"],
                "Handles": f'(("Pickup", {handle(ITEMS_REF, b2["pickup_item"])}))'})
    row["RotateByNormal"] = b2["rotate_by_normal"]
    build.upsert(b2["row"], row)
    build.commit()
print(f"{TAG} fertig")
