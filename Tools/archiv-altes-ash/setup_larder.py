# Kapitel 16 (29.10.): Vorrat statt ESRPG-Kühlschrank (S7even „Passt so“), nach dem Muster von Tools/setup_masonbench.py.
#  1. BP /Game/Ash/Items/BP_AshLarder = Kind von BP_Building_Fridge: Modell SM_AshLarder_001 (Tools/build_vorrat.py, Vorderseite -Y),
#     Baukollision/Stützpunkte auf das Modell, Behälter 20 Plätze (wie die Kisten), DecayFactor 0,25 (Essen verdirbt viermal langsamer,
#     Wert des Kühlschranks), AC_AshShowStaticMesh. Keine Rezeptliste.
#  2. DT_BuildingObjects: Zeile Ash_Larder aus ash_building_slice.csv.
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_larder.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-LARDER"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BP = "/Game/Ash/Items/BP_AshLarder"
PARENT = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Fridge"
MESH = "/Game/Ash/Items/Larder/SM_AshLarder_001"

# 1) Blueprint
if not eal.does_asset_exist(BP):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(PARENT).generated_class())
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshLarder", "/Game/Ash/Items", None, f)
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
sm.set_editor_property("relative_location", unreal.Vector(0, 0, 0))   # Pivot liegt schon unten in der Mitte
for h in sds.k2_gather_subobject_data_for_blueprint(bp):                   # der Kühlschrank hat ein zweites StaticMesh (Tür): leeren
    o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(h), bp)
    if isinstance(o, unreal.StaticMeshComponent) and o != sm and o.get_outer().get_name() == bp.generated_class().get_name():
        print(f"{TAG} geleert: {o.get_name()} ({o.get_editor_property('static_mesh')})")
        o.set_editor_property("static_mesh", None)
col = tpl("BuildCollision")
col.set_editor_property("box_extent", unreal.Vector(ext.x, ext.y, ext.z - 5))
col.set_editor_property("relative_location", unreal.Vector(0, 0, ext.z + 5))
dx, dy = ext.x * 0.8, ext.y * 0.8
for name, loc in (("SupportChecker", (dx, dy)), ("SupportChecker2", (dx, -dy)), ("SupportChecker3", (-dx, -dy)), ("SupportChecker4", (-dx, dy))):
    if name in comps:
        tpl(name).set_editor_property("relative_location", unreal.Vector(loc[0], loc[1], 0))
cc = tpl("ContainerComponent")
cc.set_editor_property("Slots", 20)
cc.set_editor_property("DecayFactor", 0.25)
if "AC_AshShowStaticMesh" not in comps:
    show = unreal.load_asset("/Game/Ash/Items/AC_AshShowStaticMesh").generated_class()
    root = comps.get("DefaultSceneRoot", next(iter(comps.values())))[0]
    hh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=show, blueprint_context=bp))
    if not fail.is_empty():
        raise RuntimeError(f"{TAG}: AC_AshShowStaticMesh nicht angehängt ({fail})")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(f"{TAG} BP gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, Modell {[round(2 * v) for v in (ext.x, ext.y, ext.z)]} cm")

# 2) Bauzeile
build = Table("DT_BuildingObjects")
for b2 in read_source("ash_building_slice.csv"):
    if b2["row"] != "Ash_Larder":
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
