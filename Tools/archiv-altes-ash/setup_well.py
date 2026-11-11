# Kapitel 16 (29.10.): baubarer Brunnen. S7even wählte „F“: MGE-Brunnen aus vier Teilen (Steinsockel SM_WellBase, Gestell SM_MainWell,
# Detailteile SM_WellDetailPieces, Schindeldach SM_WellShingles), Kosten 30 Stein, 12 Holz, 6 Fasern an der Werkbank.
#  1. BP /Game/Ash/Items/BP_AshWell = Kind von ESRPG BP_Building_WaterStorage (baubar, Station mit Fach; gleiche Logik wie ESRPG BP_Well):
#     Standmodell = Sockel, drei weitere Modell-Bauteile AshWellTeil1..3 am Ursprung (die MGE-Teile teilen den Drehpunkt),
#     Baukollision/Stützpunkte auf den Sockel, CraftingComponent -> Rezeptliste „Well“ (steht in AC_AshWater.FillStations, darum wirkt
#     der Knopf „Behälter füllen“), Fach-Fenster WBP_AshWellContainer (Titel BRUNNEN).
#  2. DT_BuildingObjects: Zeile Ash_Well aus ash_building_slice.csv (Vorlage Building_WaterStorage).
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_well.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-WELL"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BP = "/Game/Ash/Items/BP_AshWell"
PARENT = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_WaterStorage"
V = "/Game/Vendor/MedievalGameEnvironment/Meshes/Well/"
SOCKEL = V + "WellBase/SM_WellBase"
TEILE = [V + "SM_MainWell", V + "SM_WellDetailPieces", V + "SM_WellShingles"]
FENSTER = "/Game/Ash/UI/WBP_AshWellContainer"

if not eal.does_asset_exist(BP):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(PARENT).generated_class())
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshWell", "/Game/Ash/Items", None, f)
bp = unreal.load_asset(BP)


def bauteile():
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, d))
    return out


def tpl(name):
    o = sdl.get_object_for_blueprint(bauteile()[name][1], bp)
    if o.get_outer().get_name() != bp.generated_class().get_name():
        raise RuntimeError(f"{TAG}: {name} gehört nicht dem Kind")
    return o


sockel = unreal.load_asset(SOCKEL)
b = sockel.get_bounding_box()
ext = unreal.Vector((b.max.x - b.min.x) / 2, (b.max.y - b.min.y) / 2, 233.0 / 2)   # Höhe mit Dach (SM_WellShingles bis 233 cm)
sm = tpl("StaticMesh")
sm.set_editor_property("static_mesh", sockel)
sm.set_editor_property("relative_location", unreal.Vector(0, 0, 0))
for i, p in enumerate(TEILE, 1):
    n = f"AshWellTeil{i}"
    if n not in bauteile():
        h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=bauteile()["StaticMesh"][0], new_class=unreal.StaticMeshComponent, blueprint_context=bp))
        if not fail.is_empty():
            raise RuntimeError(f"{TAG}: {n} nicht angelegt ({fail})")
        sds.rename_subobject(h, unreal.Text(n))
    t = tpl(n)
    t.set_editor_property("static_mesh", unreal.load_asset(p))
    t.set_editor_property("relative_location", unreal.Vector(0, 0, 0))
col = tpl("BuildCollision")
col.set_editor_property("box_extent", unreal.Vector(ext.x * 0.9, ext.y * 0.9, ext.z - 5))
col.set_editor_property("relative_location", unreal.Vector(0, 0, ext.z + 5))
dx, dy = ext.x * 0.6, ext.y * 0.6
for name, loc in (("SupportChecker", (dx, dy)), ("SupportChecker2", (dx, -dy)), ("SupportChecker3", (-dx, -dy)), ("SupportChecker4", (-dx, dy))):
    if name in bauteile():
        tpl(name).set_editor_property("relative_location", unreal.Vector(loc[0], loc[1], 0))
cc = tpl("CraftingComponent")
h = cc.get_editor_property("CraftingListHandle")
h.set_editor_property("row_name", "Well")
cc.set_editor_property("CraftingListHandle", h)
tpl("ContainerComponent").set_editor_property("ContainerWidgetClass", unreal.load_asset(FENSTER).generated_class())
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(f"{TAG} BP gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, Sockel {[round(2 * v) for v in (ext.x, ext.y, ext.z)]} cm")

build = Table("DT_BuildingObjects")
for b2 in read_source("ash_building_slice.csv"):
    if b2["row"] != "Ash_Well":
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
