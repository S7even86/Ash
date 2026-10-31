# Kapitel 16 (29.10.): Station Mörser mit eigenem Modell (S7even „Passt so“), nach dem Muster von Tools/setup_beeskep.py.
#  1. BP /Game/Ash/Items/BP_AshMortar = Kind von ESRPG BP_Building_Mortar (Rezeptliste „Mortar“ bleibt geerbt): Modell SM_AshMortar_001
#     (Tools/build_moerser.py), ESRPG-Stößel-Animation (SK_Mortar_001) aus, Baukollision/Stützpunkte auf das Modell, AC_AshShowStaticMesh,
#     AC_AshCraftLook (Modell bleibt gleich), Stößel SM_AshMortar_Stoessel als eigenes Bauteil „AshStoessel“, schräg in der Schale.
#  2. DT_BuildingObjects Building_Mortar: Klasse -> BP_AshMortar, Vorschau-Modell; DT_Items Building_Mortar: Symbol T_AshIcon_Building_Mortar
#     (vorher mit dem Symbol-Wrapper aus SM_AshMortar_001 rendern).
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_moerser.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-MORTAR"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BP = "/Game/Ash/Items/BP_AshMortar"
PARENT = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Mortar"
MESH = "/Game/Ash/Items/Mortar/SM_AshMortar_001"
STOESSEL = "/Game/Ash/Items/Mortar/SM_AshMortar_Stoessel"

if not eal.does_asset_exist(BP):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(PARENT).generated_class())
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshMortar", "/Game/Ash/Items", None, f)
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


def anhaengen(name, klasse):
    global comps
    if name not in comps:
        root = comps.get("DefaultSceneRoot", next(iter(comps.values())))
        hh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=klasse, blueprint_context=bp))
        if not fail.is_empty():
            raise RuntimeError(f"{TAG}: {name} nicht angehängt ({fail})")
        if not name.startswith("AC_"):
            sds.rename_subobject(hh, unreal.Text(name))
        comps = gather()


comps = gather()
sm = tpl("StaticMesh")
sm.set_editor_property("static_mesh", mesh)
sm.set_editor_property("relative_location", unreal.Vector(0, 0, 0))
sk = tpl("SkeletalMesh")                                                      # ESRPG-Stößel-Animation gehört zum alten Modell
sk.set_editor_property("skeletal_mesh_asset", None)
sk.set_editor_property("visible", False)
col = tpl("BuildCollision")
col.set_editor_property("box_extent", unreal.Vector(ext.x, ext.y, ext.z - 5))
col.set_editor_property("relative_location", unreal.Vector((b.max.x + b.min.x) / 2, (b.max.y + b.min.y) / 2, ext.z + 5))
for name, (sx, sy) in (("SupportChecker", (1, 1)), ("SupportChecker2", (1, -1)), ("SupportChecker3", (-1, -1)), ("SupportChecker4", (-1, 1))):
    if name in comps:
        tpl(name).set_editor_property("relative_location", unreal.Vector(sx * 18, sy * 18, 0))
anhaengen("AC_AshShowStaticMesh", unreal.load_asset("/Game/Ash/Items/AC_AshShowStaticMesh").generated_class())
anhaengen("AC_AshCraftLook", unreal.load_asset("/Game/Ash/Items/AC_AshCraftLook").generated_class())
lk = tpl(next(n for n in comps if n.startswith("AC_AshCraftLook")))
lk.set_editor_property("MeshLeer", mesh)
lk.set_editor_property("MeshAktiv", mesh)
anhaengen("AshStoessel", unreal.StaticMeshComponent)
st = tpl("AshStoessel")
st.set_editor_property("static_mesh", unreal.load_asset(STOESSEL))
# 31.10.: Stößel kreist beim Arbeiten um die Muldenmitte (AC_AshRuehren dreht die Achse „AshDrehpunkt“, Tag „AshDreh“)
anhaengen("AshDrehpunkt", unreal.SceneComponent)
dp = tpl("AshDrehpunkt")
dp.set_editor_property("relative_location", unreal.Vector(0, 0, 62))         # Kopf in der Mulde (Schale ab 51 cm, Mulde 10 cm über ihrem Boden)
dp.set_editor_property("component_tags", ["AshDreh"])
sds.attach_subobject(comps["AshDrehpunkt"], comps["AshStoessel"])
st.set_editor_property("relative_location", unreal.Vector(-5, 2, 0))
st.set_editor_property("relative_rotation", unreal.Rotator(0, -28, 0))
anhaengen("AC_AshRuehren", unreal.load_asset("/Game/Ash/Items/AC_AshRuehren").generated_class())
ru = tpl(next(n for n in comps if n.startswith("AC_AshRuehren")))
ru.set_editor_property("auto_activate", False)
ru.set_editor_property("replicates", True)                                   # bIsActive repliziert: der Server schaltet, Gäste sehen es
ru.set_editor_property("component_tags", ["AshAktiv"])
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(f"{TAG} BP gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, Modell {[round(2 * v) for v in (ext.x, ext.y, ext.z)]} cm")

build = Table("DT_BuildingObjects")
row = dict(build.before["Building_Mortar"])
row["Class"] = f"/Script/Engine.BlueprintGeneratedClass'{BP}.BP_AshMortar_C'"
row["StaticMesh"] = f"/Script/Engine.StaticMesh'{MESH}.SM_AshMortar_001'"
build.upsert("Building_Mortar", row)
build.commit()
items = Table("DT_Items")
row = dict(items.before["Building_Mortar"])
row["Icon"] = icon("/Game/Ash/UI/Icons/T_AshIcon_Building_Mortar")
items.upsert("Building_Mortar", row)
items.commit()
print(f"{TAG} fertig")
