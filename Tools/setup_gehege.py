# Tier-Kapitel 31.10. (Entwurf docs/superpowers/specs/2026-10-31-stall-gehege-design.md): Bauteile fürs Gehege.
#  Teile: zaun  BP_AshZaun + BP_AshZaunTor (Kinder der ESRPG-Bodenzäune, House-Forge-Geländer 3 m mit Pfosten) und je ein Stein-Kind, rasten Ende an Ende ein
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
HF = "/Game/Vendor/HouseForge_01/Meshes/"
# Stufe: Klassen-Endung, Zeilen-Endung, Geländer, Pfosten, Name
STUFEN = [("", "", HF + "Wood/SM_Wood_Railings", HF + "Wood/SM_Wood_Pillar_01", "Holz"), ("Stein", "_Stein", HF + "Stone/SM_Stone_Railings", HF + "Stone/SM_Stone_Pillar_02", "Stein")]
TROG_M = "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/OldWoodenTrough/SM_OldWoodenTrough"
# House-Forge-Geländer läuft von y -300 bis 0, hoch 1,2 m: um 90 Grad gedreht und mittig, Feldlänge 300 (Hälfte 150 in GetSnapTransform und AC_AshZucht).
# Pfosten sind 3 m hoch: sie stecken 1,5 m im Boden, damit sie nicht verzerrt werden. Einzelnes Bauteil, rastet wahlweise an den Feldenden ein (S7even 31.10.); nur das Tor bringt seinen Angelpfosten mit.
VERSATZ = unreal.Vector(-150, 0, 0)
DREH = unreal.Rotator(roll=0, pitch=0, yaw=90)
PFOSTEN = unreal.Vector(150, 0, -150)
PFOSTEN_Z = unreal.Vector(0, 0, -150)
CHECK_ZAUN = """(fn CheckSnap (TargetActor)
  ; an Zaun, Tor und Pfosten einrasten
  (Utilities|Casting|CastToBP_AshZaun :Object TargetActor
    (:then (return true))
    (:CastFailed
      (Utilities|Casting|CastToBP_AshZaunTor :Object TargetActor
        (:then (return true))
        (:CastFailed
          (Utilities|Casting|CastToBP_AshZaunPfosten :Object TargetActor
            (:then (return true))
            (:CastFailed (return false))))))))"""
SNAP_ZAUN = """(fn GetSnapTransform (TargetActor InputRotation HitLocation GridMode SnapNear)
  ; am näheren Ende ansetzen: geradeaus oder im rechten Winkel nach links oder rechts. Die Drehung des Spielers wählt die Richtung, ein Feld zurück gibt es nicht.
  (bind mitte (Transformation|GetActorLocation :self TargetActor))
  (bind (zr zp zy) (Math|Rotator|BreakRotator (Transformation|GetActorRotation :self TargetActor)))
  (bind gier (+ zy (* 90.0 (Math|Float|Round (/ (- InputRotation zy) 90.0)))))
  (bind r (Math|Rotator|GetRotationXVector (Math|Rotator|MakeRotator :Yaw gier)))
  (Utilities|Casting|CastToBP_AshZaunPfosten :Object TargetActor
    (:then
      (return (Math|Transform|MakeTransform :Location (+ mitte (* r 150.0)) :Rotation (Math|Rotator|MakeRotator :Yaw gier))))
    (:CastFailed
      (bind halb (* (Transformation|GetActorForwardVector :self TargetActor) 150.0))
      (bind a (+ mitte halb))
      (bind b (- mitte halb))
      (bind ende (select (< (Math|Vector|Distance(Vector) HitLocation a) (Math|Vector|Distance(Vector) HitLocation b)) a b))
      (bind zurueck (< (Math|Vector|DotProduct r (- ende mitte)) -1.0))
      (return (Math|Transform|MakeTransform :Location (+ ende (* r (select zurueck -150.0 150.0))) :Rotation (Math|Rotator|MakeRotator :Yaw (select zurueck (+ gier 180.0) gier)))))))"""
CHECK_PFOSTEN = """(fn CheckSnap (TargetActor)
  ; Pfosten sitzen an den Enden von Zaun und Tor
  (Utilities|Casting|CastToBP_AshZaun :Object TargetActor
    (:then (return true))
    (:CastFailed
      (Utilities|Casting|CastToBP_AshZaunTor :Object TargetActor
        (:then (return true))
        (:CastFailed (return false))))))"""
SNAP_PFOSTEN = """(fn GetSnapTransform (TargetActor InputRotation HitLocation GridMode SnapNear)
  ; auf das nähere Ende des Feldes
  (bind mitte (Transformation|GetActorLocation :self TargetActor))
  (bind halb (* (Transformation|GetActorForwardVector :self TargetActor) 150.0))
  (bind a (+ mitte halb))
  (bind b (- mitte halb))
  (return (Math|Transform|MakeTransform :Location (select (< (Math|Vector|Distance(Vector) HitLocation a) (Math|Vector|Distance(Vector) HitLocation b)) a b) :Rotation (Transformation|GetActorRotation :self TargetActor))))"""
GRAPHEN = {"CheckSnap": CHECK_ZAUN, "GetSnapTransform": SNAP_ZAUN}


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


def einrasten(bp, graphen=GRAPHEN):
    with tool_raising_exceptions():
        for name, code in graphen.items():
            if name not in [str(n) for n in BEL.list_graph_names(bp)]:
                BEL.add_function_override(bp, name)
            g = BT.get_graph(bp, name)
            for n in BT.find_nodes(g, ""):
                if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
                    BT.delete_node(n)
            BT.write_graph_dsl(g, code)


def kasten(c, sm_name):
    # Prüffeld und Stützen auf die neue Länge
    c["BuildCollision"].set_editor_property("box_extent", unreal.Vector(135, 8, 60))
    c["BuildCollision"].set_editor_property("relative_location", unreal.Vector(0, 0, 70))
    for n, x in (("SupportChecker", 140), ("SupportChecker2", -140)):
        if n in c:
            c[n].set_editor_property("relative_location", unreal.Vector(x, 0, 0))


def zeile(build, rid, vorlage, name, pfad, mesh, versatz, item, drehz=0.0, drehw=1.0):
    row = dict(build.before[vorlage])
    row.update({"Handle": handle(BUILD_REF, rid), "Name": text(f"{rid}.Name", name), "Class": f"/Script/Engine.BlueprintGeneratedClass'{pfad}.{pfad.split('/')[-1]}_C'",
                "StaticMesh": f"/Script/Engine.StaticMesh'{mesh}.{mesh.split('/')[-1]}'", "DestructibleClass": "None",
                "CorrectMeshTransform": f"(Rotation=(X=0.000000,Y=0.000000,Z={drehz:.6f},W={drehw:.6f}),Translation=(X={versatz.x:.6f},Y={versatz.y:.6f},Z={versatz.z:.6f}),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))",
                "Handles": f'(("Pickup", {handle(ITEMS_REF, item)}))'})
    build.upsert(rid, row)


if TEIL == "zaun":
    build = Table("DT_BuildingObjects")
    Z = 0.707107
    # Pfosten zuerst: Zaun und Tor rasten auch daran ein
    typ = unreal.get_default_object(unreal.load_asset(F + "BP_Building_Fence_Short_Base").generated_class()).get_editor_property("BuildingType")
    for k, zk, gel, pf, stufe in STUFEN:
        mp = unreal.load_asset(pf)
        q = neu(f"{O}/BP_AshZaunPfosten{k}", unreal.load_asset(F + "BP_Building_Fence_Short_Base").generated_class() if not k else unreal.load_asset(f"{O}/BP_AshZaunPfosten").generated_class())
        BEL.compile_blueprint(q)
        c = comps(q)
        c["StaticMesh"].set_editor_property("static_mesh", mp)
        c["StaticMesh"].set_editor_property("relative_location", PFOSTEN_Z)
        c["BuildCollision"].set_editor_property("box_extent", unreal.Vector(10, 10, 60))
        c["BuildCollision"].set_editor_property("relative_location", unreal.Vector(0, 0, 70))
        for n in ("SupportChecker", "SupportChecker2"):
            if n in c:
                c[n].set_editor_property("relative_location", unreal.Vector(0, 0, 0))
        if not k:
            einrasten(q, {"CheckSnap": "(fn CheckSnap (TargetActor) (return false))", "GetSnapTransform": SNAP_PFOSTEN})
        unreal.get_default_object(q.generated_class()).set_editor_property("IgnoredBuildingTypes", [typ])
        BEL.compile_blueprint(q)
        print(TAG, "Pfosten", stufe, eal.save_loaded_asset(q, only_if_is_dirty=False))
        zeile(build, f"Ash_ZaunPfosten{zk}", "Building_Farming_Fence_Short_001", f"Zaunpfosten {stufe}", f"{O}/BP_AshZaunPfosten{k}", pf, PFOSTEN_Z, f"Ash_Build_ZaunPfosten{zk}")
    for k, zk, gel, pf, stufe in STUFEN:
        mg, mp = unreal.load_asset(gel), unreal.load_asset(pf)
        eltern_z = unreal.load_asset(F + "BP_Building_Fence_Large_Base").generated_class() if not k else unreal.load_asset(f"{O}/BP_AshZaun").generated_class()
        z = neu(f"{O}/BP_AshZaun{k}", eltern_z)
        BEL.compile_blueprint(z)
        c = comps(z)
        c["StaticMesh"].set_editor_property("static_mesh", mg)
        c["StaticMesh"].set_editor_property("relative_location", VERSATZ)
        c["StaticMesh"].set_editor_property("relative_rotation", DREH)
        kasten(c, "StaticMesh")
        BEL.compile_blueprint(z)
        print(TAG, "Zaun", stufe, eal.save_loaded_asset(z, only_if_is_dirty=False))
        eltern_t = unreal.load_asset(F + "BP_Building_Fence_Gate_Base").generated_class() if not k else unreal.load_asset(f"{O}/BP_AshZaunTor").generated_class()
        t = neu(f"{O}/BP_AshZaunTor{k}", eltern_t)
        BEL.compile_blueprint(t)
        c = comps(t)
        # Tor = ein Geländerfeld, das am Pfosten (GateAxis) aufschwingt; StaticMesh ist der Pfosten
        c["StaticMesh"].set_editor_property("static_mesh", mp)
        c["StaticMesh"].set_editor_property("relative_location", unreal.Vector(-150, 0, PFOSTEN.z))
        c["GateAxis"].set_editor_property("relative_location", unreal.Vector(0, 0, 150))   # hängt am Pfosten, der 1,5 m tief steckt
        c["GateMesh"].set_editor_property("static_mesh", mg)
        c["GateMesh"].set_editor_property("relative_location", unreal.Vector(0, 0, 0))
        c["GateMesh"].set_editor_property("relative_rotation", unreal.Rotator(roll=0, pitch=0, yaw=-90))   # GateAxis steht in ESRPG um 180 Grad gedreht
        kasten(c, "GateMesh")
        if not k:
            einrasten(t)
            einrasten(unreal.load_asset(f"{O}/BP_AshZaun"))
            einrasten(unreal.load_asset(f"{O}/BP_AshZaunPfosten"), {"CheckSnap": CHECK_PFOSTEN, "GetSnapTransform": SNAP_PFOSTEN})
            for b0 in ("BP_AshZaun", "BP_AshZaunPfosten"):
                b1 = unreal.load_asset(f"{O}/{b0}")
                BEL.compile_blueprint(b1)
                eal.save_loaded_asset(b1, only_if_is_dirty=False)
        BEL.compile_blueprint(t)
        print(TAG, "Tor", stufe, eal.save_loaded_asset(t, only_if_is_dirty=False))
        zeile(build, f"Ash_Zaun{zk}", "Building_Farming_Fence_Large_001", f"Weidezaun {stufe}", f"{O}/BP_AshZaun{k}", gel, VERSATZ, f"Ash_Build_Zaun{zk}", Z, Z)
        zeile(build, f"Ash_ZaunTor{zk}", "Building_Farming_Fence_Gate_001", f"Weidetor {stufe}", f"{O}/BP_AshZaunTor{k}", pf, unreal.Vector(-150, 0, PFOSTEN.z), f"Ash_Build_ZaunTor{zk}")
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
