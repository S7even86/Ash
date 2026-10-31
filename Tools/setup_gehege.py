# Tier-Kapitel 31.10. (Entwurf docs/superpowers/specs/2026-10-31-stall-gehege-design.md): Bauteile fürs Gehege.
#  Teile: zaun  BP_AshZaun + BP_AshZaunTor (Kinder der ESRPG-Bodenzäune, Windmills-Bretterzaun 4 m), rasten Ende an Ende ein
#         trog  BP_AshTrog (Behälter wie der Vorrat, alter Holztrog)
# Aufruf: ue_remote.py "G:/Game/Tools/setup_gehege.py <Teil>" --project Ash --timeout 300   (kein Play, Oberfläche Englisch)
import os
import sys
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

TAG = "ASH-GEHEGE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
TEIL = sys.argv[1]
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BEL = unreal.BlueprintEditorLibrary
O = "/Game/Ash/Systems/Farming"
F = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Farming/"
ZAUN_M = "/Game/Vendor/Windmills/Meshes/SM_FencePrefab01"
TROG_M = "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/OldWoodenTrough/SM_OldWoodenTrough"
# Windmills-Modell läuft von x -7 bis 398, Pfosten stecken 52 cm im Boden: Mitte auf den Ursprung, Feldlänge 400 (Hälfte 200 in GetSnapTransform und AC_AshZucht)
VERSATZ = unreal.Vector(-195, 0, 52)
GRAPHEN = {
    "CheckSnap": """(fn CheckSnap (TargetActor)
  ; nur an Zaun und Tor einrasten
  (Utilities|Casting|CastToBP_AshZaun :Object TargetActor
    (:then (return true))
    (:CastFailed
      (Utilities|Casting|CastToBP_AshZaunTor :Object TargetActor
        (:then (return true))
        (:CastFailed (return false))))))""",
    "GetSnapTransform": """(fn GetSnapTransform (TargetActor InputRotation HitLocation GridMode SnapNear)
  ; am näheren Ende des Ziels ansetzen, in der gewählten Drehung vom Ziel weg
  (bind mitte (Transformation|GetActorLocation :self TargetActor))
  (bind halb (* (Transformation|GetActorForwardVector :self TargetActor) 200.0))
  (bind a (+ mitte halb))
  (bind b (- mitte halb))
  (bind ende (select (< (Math|Vector|Distance(Vector) HitLocation a) (Math|Vector|Distance(Vector) HitLocation b)) a b))
  (bind dreh (Math|Rotator|MakeRotator :Yaw InputRotation))
  (bind r (Math|Rotator|GetRotationXVector dreh))
  (bind weg (Math|Vector|DotProduct r (- ende mitte)))
  (return (Math|Transform|MakeTransform :Location (+ ende (* r (select (< weg 0.0) -200.0 200.0))) :Rotation dreh)))""",
}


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
        o = sdl.get_object_for_blueprint(d, bp)
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), o)
    return out


def einrasten(bp):
    with tool_raising_exceptions():
        for name, code in GRAPHEN.items():
            if name not in [str(n) for n in BEL.list_graph_names(bp)]:
                BEL.add_function_override(bp, name)
            g = BT.get_graph(bp, name)
            for n in BT.find_nodes(g, ""):
                if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
                    BT.delete_node(n)
            BT.write_graph_dsl(g, code)


def kasten(c, sm_name):
    # Prüffeld und Stützen auf die neue Länge
    c["BuildCollision"].set_editor_property("box_extent", unreal.Vector(190, 8, 60))
    c["BuildCollision"].set_editor_property("relative_location", unreal.Vector(0, 0, 70))
    for n, x in (("SupportChecker", 190), ("SupportChecker2", -190)):
        if n in c:
            c[n].set_editor_property("relative_location", unreal.Vector(x, 0, 0))


def zeile(build, rid, vorlage, name, pfad, mesh, versatz, item):
    row = dict(build.before[vorlage])
    row.update({"Handle": handle(BUILD_REF, rid), "Name": text(f"{rid}.Name", name), "Class": f"/Script/Engine.BlueprintGeneratedClass'{pfad}.{pfad.split('/')[-1]}_C'",
                "StaticMesh": f"/Script/Engine.StaticMesh'{mesh}.{mesh.split('/')[-1]}'", "DestructibleClass": "None",
                "CorrectMeshTransform": f"(Rotation=(X=0.000000,Y=0.000000,Z=0.000000,W=1.000000),Translation=(X={versatz.x:.6f},Y={versatz.y:.6f},Z={versatz.z:.6f}),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))",
                "Handles": f'(("Pickup", {handle(ITEMS_REF, item)}))'})
    build.upsert(rid, row)


if TEIL == "zaun":
    modell = unreal.load_asset(ZAUN_M)
    build = Table("DT_BuildingObjects")
    z = neu(f"{O}/BP_AshZaun", unreal.load_asset(F + "BP_Building_Fence_Large_Base").generated_class())
    BEL.compile_blueprint(z)
    c = comps(z)
    c["StaticMesh"].set_editor_property("static_mesh", modell)
    c["StaticMesh"].set_editor_property("relative_location", VERSATZ)
    kasten(c, "StaticMesh")
    einrasten(z)
    BEL.compile_blueprint(z)
    unreal.get_default_object(z.generated_class()).set_editor_property("tags", ["AshZaun"])
    print(TAG, "Zaun", eal.save_loaded_asset(z, only_if_is_dirty=False))
    t = neu(f"{O}/BP_AshZaunTor", unreal.load_asset(F + "BP_Building_Fence_Gate_Base").generated_class())
    BEL.compile_blueprint(t)
    c = comps(t)
    print(TAG, "Tor Bauteile", sorted(c))
    # Tor = ein Zaunfeld, das an seinem Ende (GateAxis) aufschwingt; der Rahmen entfällt
    c["StaticMesh"].set_editor_property("static_mesh", None)
    c["GateAxis"].set_editor_property("relative_location", unreal.Vector(-200, 0, 0))
    c["GateMesh"].set_editor_property("static_mesh", modell)
    c["GateMesh"].set_editor_property("relative_location", unreal.Vector(5, 0, 52))
    kasten(c, "GateMesh")
    einrasten(t)
    BEL.compile_blueprint(t)
    unreal.get_default_object(t.generated_class()).set_editor_property("tags", ["AshZaun", "AshTor"])
    print(TAG, "Tor", eal.save_loaded_asset(t, only_if_is_dirty=False))
    zeile(build, "Ash_Zaun", "Building_Farming_Fence_Large_001", "Weidezaun", f"{O}/BP_AshZaun", ZAUN_M, VERSATZ, "Ash_Build_Zaun")
    # Tabelle setzt das Modell auf StaticMesh: beim Tor bleibt das leer, das Feld hängt an GateMesh
    zeile(build, "Ash_ZaunTor", "Building_Farming_Fence_Gate_001", "Weidetor", f"{O}/BP_AshZaunTor", "/Game/Vendor/Windmills/Meshes/SM_FencePost01", unreal.Vector(-200, 0, 0), "Ash_Build_ZaunTor")
    build.commit()
    print(TAG, "fertig")
elif TEIL == "trog":
    build = Table("DT_BuildingObjects")
    FRIDGE = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Fridge"
    b = neu(f"{O}/BP_AshTrog", unreal.load_asset(FRIDGE).generated_class())
    BEL.compile_blueprint(b)
    c = comps(b)
    mesh = unreal.load_asset(TROG_M)
    c["StaticMesh"].set_editor_property("static_mesh", mesh)
    c["StaticMesh"].set_editor_property("relative_location", unreal.Vector(0, 0, 0))
    for n, o in c.items():   # zweites Modell des Kühlschranks leeren
        if isinstance(o, unreal.StaticMeshComponent) and n != "StaticMesh":
            o.set_editor_property("static_mesh", None)
    bb = mesh.get_bounding_box()
    ex = unreal.Vector((bb.max.x - bb.min.x) / 2, (bb.max.y - bb.min.y) / 2, (bb.max.z - bb.min.z) / 2)
    c["BuildCollision"].set_editor_property("box_extent", unreal.Vector(ex.x, ex.y, max(ex.z - 5, 5)))
    c["BuildCollision"].set_editor_property("relative_location", unreal.Vector(0, 0, ex.z + 5))
    for n, loc in (("SupportChecker", (ex.x * .8, ex.y * .8)), ("SupportChecker2", (ex.x * .8, -ex.y * .8)), ("SupportChecker3", (-ex.x * .8, -ex.y * .8)), ("SupportChecker4", (-ex.x * .8, ex.y * .8))):
        if n in c:
            c[n].set_editor_property("relative_location", unreal.Vector(loc[0], loc[1], 0))
    c["ContainerComponent"].set_editor_property("Slots", 8)
    BEL.compile_blueprint(b)
    unreal.get_default_object(b.generated_class()).set_editor_property("tags", ["AshTrog"])
    print(TAG, "Trog", eal.save_loaded_asset(b, only_if_is_dirty=False))
    zeile(build, "Ash_Trog", "Building_Fridge", "Futtertrog", f"{O}/BP_AshTrog", TROG_M, unreal.Vector(0, 0, 0), "Ash_Build_Trog")
    build.commit()
    print(TAG, "fertig")
