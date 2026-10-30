# Tier-Kapitel 30.10. (S7even: Züchten; männlich, weiblich, Kind). Zuchtstelle = Futtertrog mit Behälter: Futter hinein, ein Tag Futter + Weibchen + Männchen -> Jungtier, das nach GrowDays erwachsen wird.
#  Teile: basis  AC_AshZucht + BP_AshZuchtBase (Kind von BP_Building_Fridge wie der Vorrat)   (Logik: add_wolf.mjs zucht)
#         kinder BP_AshZucht_<Art> mit Tieren, Futter, Erzeugnis; Bauzeilen in DT_BuildingObjects
# Aufruf: ue_remote.py "G:/Game/Tools/setup_zucht.py <Teil>" --project Ash --timeout 300   (kein Play)
import os
import sys
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-ZUCHT"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
TEIL = sys.argv[1]
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BEL = unreal.BlueprintEditorLibrary
O = "/Game/Ash/Systems/Farming"
AC = f"{O}/AC_AshZucht"
BASE = f"{O}/BP_AshZuchtBase"
FRIDGE = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Fridge"
F = "/Game/Ash/Items/Farming/Feeder/"
A = "/Game/Ash/Characters/Animals/BP_AshAnimal_"
# Art, Name, Weibchen, Männchen, Kind, Futter, Erzeugnis, Modell
ARTEN = [("Huhn", "Hühnertrog", "Huhn", "Hahn", "Kueken", "Component_Corn", "Usable_Egg", F + "SM_AshChickenFeeder_Full"),
         ("Schwein", "Schweinetrog", "Schwein", "Eber", "Ferkel", "Component_Beet", "", F + "SM_AshPigFeeder_Full"),
         ("Rind", "Rindertrog", "Kuh", "Stier", "Kalb", "Ash_Straw", "", F + "SM_AshPigFeeder_Empty"),
         ("Schaf", "Schaftrog", "Schaf", "Widder", "Lamm", "Ash_Straw", "Ash_Wool", F + "SM_AshPigFeeder_Empty"),
         ("Ziege", "Ziegentrog", "Ziege", "Ziegenbock", "Zicklein", "Ash_Straw", "", F + "SM_AshPigFeeder_Empty")]


def neu(path, parent):
    a = unreal.load_asset(path)
    if a:
        return a
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", parent)
    d, n = path.rsplit("/", 1)
    return tools.create_asset(n, d, None, f)


def comps(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, d))
    return out


if TEIL == "basis":
    ac = neu(AC, unreal.ActorComponent)
    akt = unreal.Actor
    for v in ("FemaleClass", "MaleClass", "ChildClass"):
        BEL.add_member_variable(ac, v, BEL.get_class_reference_type(akt))
    BEL.compile_blueprint(ac)
    print(TAG, "AC", eal.save_loaded_asset(ac, only_if_is_dirty=False))
    b = neu(BASE, unreal.load_asset(FRIDGE).generated_class())
    if "AshZucht" not in comps(b):
        root = comps(b).get("DefaultSceneRoot", next(iter(comps(b).values())))[0]
        h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=ac.generated_class(), blueprint_context=b))
        if not fail.is_empty():
            raise RuntimeError(f"{TAG}: {fail}")
        sds.rename_subobject(h, unreal.Text("AshZucht"))
    c = comps(b)
    if "AC_AshShowStaticMesh" not in c:
        show = unreal.load_asset("/Game/Ash/Items/AC_AshShowStaticMesh").generated_class()
        sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=c.get("DefaultSceneRoot", next(iter(c.values())))[0], new_class=show, blueprint_context=b))
    BEL.compile_blueprint(b)
    print(TAG, "Basis", eal.save_loaded_asset(b, only_if_is_dirty=False), sorted(comps(b)))
elif TEIL == "kinder":
    base = unreal.load_asset(BASE).generated_class()
    build = Table("DT_BuildingObjects")
    for art, name, wb, mn, kd, fut, erz, mp in ARTEN:
        pfad = f"{O}/BP_AshZucht_{art}"
        bp = neu(pfad, base)
        BEL.compile_blueprint(bp)
        c = comps(bp)
        tpl = lambda n: sdl.get_object_for_blueprint(c[n][1], bp)
        mesh = unreal.load_asset(mp)
        sm = tpl("StaticMesh")
        sm.set_editor_property("static_mesh", mesh)
        sm.set_editor_property("relative_location", unreal.Vector(0, 0, 0))
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):   # zweites Modell des Kühlschranks leeren
            o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(h), bp)
            if isinstance(o, unreal.StaticMeshComponent) and o != sm:
                o.set_editor_property("static_mesh", None)
        bb = mesh.get_bounding_box()
        ex = unreal.Vector((bb.max.x - bb.min.x) / 2, (bb.max.y - bb.min.y) / 2, (bb.max.z - bb.min.z) / 2)
        col = tpl("BuildCollision")
        col.set_editor_property("box_extent", unreal.Vector(ex.x, ex.y, max(ex.z - 5, 5)))
        col.set_editor_property("relative_location", unreal.Vector(0, 0, ex.z + 5))
        for n, loc in (("SupportChecker", (ex.x * .8, ex.y * .8)), ("SupportChecker2", (ex.x * .8, -ex.y * .8)), ("SupportChecker3", (-ex.x * .8, -ex.y * .8)), ("SupportChecker4", (-ex.x * .8, ex.y * .8))):
            if n in c:
                tpl(n).set_editor_property("relative_location", unreal.Vector(loc[0], loc[1], 0))
        tpl("ContainerComponent").set_editor_property("Slots", 8)
        z = tpl("AshZucht")
        klasse = lambda t: unreal.load_asset(A + t).generated_class()
        z.set_editor_property("FemaleClass", klasse(wb))
        z.set_editor_property("MaleClass", klasse(mn))
        z.set_editor_property("ChildClass", klasse(kd))
        z.set_editor_property("FoodRow", fut)
        z.set_editor_property("ProductRow", erz)
        z.set_editor_property("HasProduct", bool(erz))
        for k, v in {"Females": 1, "Males": 1, "MaxAnimals": 8, "BreedDays": 1, "GrowDays": 2, "LastFedDay": -1, "LastBirthDay": -100, "LastProductDay": -1, "ActivateRadius": 4000.0, "DeactivateRadius": 6000.0}.items():
            z.set_editor_property(k, v)
        BEL.compile_blueprint(bp)
        bp.modify()
        print(TAG, art, eal.save_loaded_asset(bp, only_if_is_dirty=False))
        row = dict(build.before["Building_Fridge"])
        rid = f"Ash_Zucht_{art}"
        row.update({"Handle": handle(BUILD_REF, rid), "Name": text(f"{rid}.Name", name), "Class": f"/Script/Engine.BlueprintGeneratedClass'{pfad}.BP_AshZucht_{art}_C'",
                    "StaticMesh": f"/Script/Engine.StaticMesh'{mp}.{mp.split('/')[-1]}'", "DestructibleClass": "None", "MaxDurability": "1000",
                    "Handles": f'(("Pickup", {handle(ITEMS_REF, "Ash_Build_Zucht_" + art)}))'})
        build.upsert(rid, row)
    build.commit()
    print(TAG, "fertig")
