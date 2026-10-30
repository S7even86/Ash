# Kapitel 16 (29.10.): Wasserspeicher mit eigenem Modell (S7even „Passt so“), nach dem Muster von Tools/setup_moerser.py.
#  1. BP /Game/Ash/Items/BP_AshWaterStorage = Kind von ESRPG BP_Building_WaterStorage (Fach, Rezeptliste „WaterStorage“ und damit der Knopf
#     „Behälter füllen“ bleiben geerbt): Modell SM_AshWaterStorage_001 (Tools/build_wasserspeicher.py), Baukollision/Stützpunkte auf das Modell.
#  2. DT_BuildingObjects Building_WaterStorage: Klasse -> BP_AshWaterStorage, Vorschau-Modell; DT_Items Building_WaterStorage: Symbol
#     T_AshIcon_Building_WaterStorage (vorher mit dem Symbol-Wrapper aus SM_AshWaterStorage_001 rendern).
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_wasserspeicher.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-WATERSTORAGE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BP = "/Game/Ash/Items/BP_AshWaterStorage"
PARENT = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_WaterStorage"
MESH = "/Game/Ash/Items/WaterStorage/SM_AshWaterStorage_001"

if not eal.does_asset_exist(BP):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(PARENT).generated_class())
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshWaterStorage", "/Game/Ash/Items", None, f)
bp = unreal.load_asset(BP)
mesh = unreal.load_asset(MESH)
b = mesh.get_bounding_box()
ext = unreal.Vector((b.max.x - b.min.x) / 2, (b.max.y - b.min.y) / 2, (b.max.z - b.min.z) / 2)


def gather():
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), h)
    return out


def tpl(name):
    o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(comps[name]), bp)
    if o.get_outer().get_name() != bp.generated_class().get_name():
        raise RuntimeError(f"{TAG}: {name} gehört nicht dem Kind")
    return o


comps = gather()
sm = tpl("StaticMesh")
sm.set_editor_property("static_mesh", mesh)
sm.set_editor_property("relative_location", unreal.Vector(0, 0, 0))
col = tpl("BuildCollision")
col.set_editor_property("box_extent", unreal.Vector(ext.x, ext.y, ext.z - 5))
col.set_editor_property("relative_location", unreal.Vector((b.max.x + b.min.x) / 2, (b.max.y + b.min.y) / 2, ext.z + 5))
for name, (sx, sy) in (("SupportChecker", (1, 1)), ("SupportChecker2", (1, -1)), ("SupportChecker3", (-1, -1)), ("SupportChecker4", (-1, 1))):
    if name in comps:
        tpl(name).set_editor_property("relative_location", unreal.Vector(sx * 75, sy * 45 + 10, 0))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(f"{TAG} BP gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, Modell {[round(2 * v) for v in (ext.x, ext.y, ext.z)]} cm")

build = Table("DT_BuildingObjects")
row = dict(build.before["Building_WaterStorage"])
row["Class"] = f"/Script/Engine.BlueprintGeneratedClass'{BP}.BP_AshWaterStorage_C'"
row["StaticMesh"] = f"/Script/Engine.StaticMesh'{MESH}.SM_AshWaterStorage_001'"
build.upsert("Building_WaterStorage", row)
build.commit()
items = Table("DT_Items")
row = dict(items.before["Building_WaterStorage"])
row["Icon"] = icon("/Game/Ash/UI/Icons/T_AshIcon_Building_WaterStorage")
items.upsert("Building_WaterStorage", row)
items.commit()
print(f"{TAG} fertig")
