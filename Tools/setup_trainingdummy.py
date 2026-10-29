# Zielattrappe (S7even 29.10.: Zielattrappen mit Trefferfeedback, „ein Teil, das man an der Werkbank bauen kann“, „die alte kann weg“).
#  1. BP /Game/Ash/Items/BP_AshTrainingDummy = Kind der ESRPG-Übungspuppe BP_Building_Dummy (nimmt Treffer, geht nicht kaputt):
#     Skelett-Puppe leer, sichtbar ist das Modell aus der Bauzeile; dazu Textfeld AshSumme über dem Kopf (Logik: Tools/add_trainingdummy.mjs).
#  2. DT_BuildingObjects: Zeile Building_Dummy zeigt auf die neue Klasse und die Strohpuppe SM_AshTrainingDummy_001 (Kopie von SM_BC_Training_Dummy ohne Pfeile), ohne Chaos-Trümmer
#     der alten Puppe. Gegenstand Building_Dummy und Rezept Workbench_Dummy bleiben (Rezept: ash_recipes_slice.csv).
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_trainingdummy.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-ZIELPUPPE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BP = "/Game/Ash/Items/BP_AshTrainingDummy"
PARENT = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Dummy"
MESH = "/Game/Ash/Items/TrainingDummy/SM_AshTrainingDummy_001"   # Strohpuppe ohne die steckenden Pfeile (trainingdummy_ohne_pfeile.py)

# 1) Blueprint
if not eal.does_asset_exist(BP):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(PARENT).generated_class())
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshTrainingDummy", "/Game/Ash/Items", None, f)
bp = unreal.load_asset(BP)
def komponenten():
    comps = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            comps.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, d))
    return comps
comps = komponenten()
def tpl(name):
    o = sdl.get_object_for_blueprint(comps[name][1], bp)
    if o.get_outer().get_name() != bp.generated_class().get_name():
        raise RuntimeError(f"{TAG}: {name} gehört nicht dem Kind")
    return o
# Pfeile: Kanal Projectile (GameTraceChannel7) ist sonst „ignorieren“ (BlockAllDynamic), dann flögen sie durch die Puppe
tpl("StaticMesh").set_collision_response_to_channel(unreal.CollisionChannel.ECC_PROJECTILE, unreal.CollisionResponseType.ECR_BLOCK)
sk = tpl("SkeletalMesh")
sk.set_editor_property("skeletal_mesh_asset", None)
sk.set_editor_property("visible", False)
if "AshSumme" not in comps:
    hh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=comps["DefaultSceneRoot"][0], new_class=unreal.TextRenderComponent, blueprint_context=bp))
    if not fail.is_empty():
        raise RuntimeError(f"{TAG}: Textfeld nicht angehängt ({fail})")
    sds.rename_subobject(hh, unreal.Text("AshSumme"))
    comps = komponenten()
t = tpl("AshSumme")
t.set_editor_property("relative_location", unreal.Vector(0, 0, 205))
t.set_editor_property("world_size", 16)
t.set_editor_property("text_render_color", unreal.Color(r=235, g=230, b=215, a=255))
t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
t.set_editor_property("text", unreal.Text(""))
t.set_editor_property("hidden_in_game", True)
t.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print(f"{TAG} BP gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}")

# 2) Bauzeile
build = Table("DT_BuildingObjects")
row = dict(build.before["Building_Dummy"])
row.update({"Class": f"/Script/Engine.BlueprintGeneratedClass'{BP}.BP_AshTrainingDummy_C'",
            "StaticMesh": f"/Script/Engine.StaticMesh'{MESH}.SM_AshTrainingDummy_001'", "DestructibleClass": "None"})
build.upsert("Building_Dummy", row)
build.commit()
print(f"{TAG} fertig")
