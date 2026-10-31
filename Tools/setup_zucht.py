# Seit 31.10. ist die Zuchtstelle der Stall, Füttern läuft über BP_AshTrog im Gehege (Entwurf 2026-10-31-stall-gehege-design.md, Logik: add_wolf.mjs gehege).
# Tier-Kapitel 30.10. (S7even: Züchten; männlich, weiblich, Kind). Zuchtstelle = Futtertrog mit Behälter: Futter hinein, ein Tag Futter + Weibchen + Männchen -> Jungtier, das nach GrowDays erwachsen wird.
#  Teile: basis  AC_AshZucht + BP_AshZuchtBase (Kind von BP_Building_Fridge wie der Vorrat)   (Logik: add_wolf.mjs zucht, gehege)
#         stall  BP_AshStall mit einem AC_AshZucht je Art; Bauzeile Ash_Stall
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
SCHUPPEN = "/Game/Vendor/Brushify/DesignPacks/Fantasy/Buildings/Geometry/Extensions/HayShed/S_HayShed"   # bis zum Urteil auf der Vergleichsseite
ARTEN = [("Huhn",), ("Schwein",), ("Rind",), ("Schaf",), ("Ziege",)]
# Art, Weibchen, Männchen, Kind, Futter, Erzeugnis, Platz je Tier in m²
ARTEN2 = [("Huhn", "Huhn", "Hahn", "Kueken", "Component_Corn", "Usable_Egg", 2.0), ("Schwein", "Schwein", "Eber", "Ferkel", "Component_Beet", "", 6.0), ("Rind", "Kuh", "Stier", "Kalb", "Ash_Straw", "", 12.0),
          ("Schaf", "Schaf", "Widder", "Lamm", "Ash_Straw", "Ash_Wool", 6.0), ("Ziege", "Ziege", "Ziegenbock", "Zicklein", "Ash_Straw", "", 6.0)]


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
    c = comps(b)
    if "AshAnzeige" not in c:
        h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=c.get("DefaultSceneRoot", next(iter(c.values())))[0], new_class=unreal.TextRenderComponent, blueprint_context=b))
        sds.rename_subobject(h, unreal.Text("AshAnzeige"))
        c = comps(b)
    t = sdl.get_object_for_blueprint(c["AshAnzeige"][1], b)
    t.set_editor_property("relative_location", unreal.Vector(0, 0, 330))
    t.set_editor_property("world_size", 28.0)
    t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    t.set_editor_property("text_render_color", unreal.Color(r=40, g=110, b=255, a=255))
    t.set_editor_property("text", "")
    BEL.compile_blueprint(b)
    print(TAG, "Basis", eal.save_loaded_asset(b, only_if_is_dirty=False), sorted(comps(b)))
elif TEIL == "stall":
    # S7even 31.10.: ein Stall für alle Tiere. Je Art ein AC_AshZucht; welche Art lebt, entscheidet, was hineingelockt wird
    bp = neu(f"{O}/BP_AshStall", unreal.load_asset(BASE).generated_class())
    BEL.compile_blueprint(bp)
    c = comps(bp)
    wurzel = c.get("DefaultSceneRoot", next(iter(c.values())))[0]
    for art, *_ in ARTEN[1:]:
        if f"AshZucht_{art}" not in c:
            h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel, new_class=unreal.load_asset(AC).generated_class(), blueprint_context=bp))
            if not fail.is_empty():
                raise RuntimeError(f"{TAG}: {fail}")
            sds.rename_subobject(h, unreal.Text(f"AshZucht_{art}"))
    BEL.compile_blueprint(bp)
    c = comps(bp)
    tpl = lambda n: sdl.get_object_for_blueprint(c[n][1], bp)
    mesh = unreal.load_asset(SCHUPPEN)
    sm = tpl("StaticMesh")
    sm.set_editor_property("static_mesh", mesh)
    bb = mesh.get_bounding_box()
    sm.set_editor_property("relative_location", unreal.Vector(-(bb.max.x + bb.min.x) / 2, -(bb.max.y + bb.min.y) / 2, -bb.min.z))
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(h), bp)
        if isinstance(o, unreal.StaticMeshComponent) and o != sm:
            o.set_editor_property("static_mesh", None)
    ex = unreal.Vector((bb.max.x - bb.min.x) / 2, (bb.max.y - bb.min.y) / 2, (bb.max.z - bb.min.z) / 2)
    tpl("BuildCollision").set_editor_property("box_extent", unreal.Vector(ex.x, ex.y, max(ex.z - 5, 5)))
    tpl("BuildCollision").set_editor_property("relative_location", unreal.Vector(0, 0, ex.z + 5))
    for n, loc in (("SupportChecker", (ex.x * .8, ex.y * .8)), ("SupportChecker2", (ex.x * .8, -ex.y * .8)), ("SupportChecker3", (-ex.x * .8, -ex.y * .8)), ("SupportChecker4", (-ex.x * .8, ex.y * .8))):
        if n in c:
            tpl(n).set_editor_property("relative_location", unreal.Vector(loc[0], loc[1], 0))
    tpl("ContainerComponent").set_editor_property("Slots", 8)
    klasse = lambda t: unreal.load_asset(A + t).generated_class()
    for art, wb, mn, kd, fut, erz, flaeche in ARTEN2:
        z = tpl("AshZucht" if art == "Huhn" else f"AshZucht_{art}")
        z.set_editor_property("FemaleClass", klasse(wb))
        z.set_editor_property("MaleClass", klasse(mn))
        z.set_editor_property("ChildClass", klasse(kd))
        z.set_editor_property("FoodRow", fut)
        z.set_editor_property("ProductRow", erz)
        z.set_editor_property("HasProduct", bool(erz))
        z.set_editor_property("Art", art)
        z.set_editor_property("Flaeche", flaeche)
        for k, v in {"Females": 0, "Males": 0, "MaxAnimals": 20, "BreedDays": 1, "GrowDays": 2, "LastFedDay": -1, "LastBirthDay": -100, "LastProductDay": -1, "ActivateRadius": 6000.0, "DeactivateRadius": 8000.0}.items():
            z.set_editor_property(k, v)
    BEL.compile_blueprint(bp)
    bp.modify()
    print(TAG, "Stall", eal.save_loaded_asset(bp, only_if_is_dirty=False))
    build = Table("DT_BuildingObjects")
    row = dict(build.before["Building_Fridge"])
    pfad = f"{O}/BP_AshStall"
    row.update({"Handle": handle(BUILD_REF, "Ash_Stall"), "Name": text("Ash_Stall.Name", "Stall"), "Class": f"/Script/Engine.BlueprintGeneratedClass'{pfad}.BP_AshStall_C'",
                "StaticMesh": f"/Script/Engine.StaticMesh'{SCHUPPEN}.{SCHUPPEN.split('/')[-1]}'", "DestructibleClass": "None", "MaxDurability": "1000",
                "CorrectMeshTransform": f"(Rotation=(X=0.000000,Y=0.000000,Z=0.000000,W=1.000000),Translation=(X={-(bb.max.x + bb.min.x) / 2:.6f},Y={-(bb.max.y + bb.min.y) / 2:.6f},Z={-bb.min.z:.6f}),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))",
                "Handles": f'(("Pickup", {handle(ITEMS_REF, "Ash_Build_Stall")}))'})
    build.upsert("Ash_Stall", row)
    build.commit()
    print(TAG, "fertig")
