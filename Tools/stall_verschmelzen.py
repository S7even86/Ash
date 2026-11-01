# Tier-Kapitel 31.10. (S7even: Stall aus der Demokarte zum Modell machen, dazu derselbe Stall aus den House-Forge-Holzteilen): verschmilzt beide Ställe im Ash-Editor zu je einem Modell.
# Türen und Fensterläden bleiben einzeln (Tools/stall_beweglich.json: Lage, Zu-Winkel, Weg zum Öffnen). Baut kurz im Kartenursprung der offenen Karte und räumt wieder ab, Nanite an.
# Teile: demo (aus AshLager/Saved/windmills_akteure.json) -> /Game/Ash/Systems/Farming/Stall/SM_AshStall_Demo | holz -> SM_AshStall_Holz
# Aufruf: ue_remote.py "G:/Game/Tools/stall_verschmelzen.py <Teil>" --project Ash --timeout 180
import json
import math
import os
import sys
import unreal

TAG = "ASH-VERSCHMELZ"
TEIL = sys.argv[1]
O = "/Game/Ash/Systems/Farming/Stall/SM_"
HF = "/Game/Vendor/HouseForge_01/Meshes/Wood/SM_Wood_"
J = "G:/Game/Tools/stall_beweglich.json"
HOLZ_OHNE = ("SM_Roof_Top_Tiles", "SM_BarnBackRoof_Tiles", "SM_BarnSideRoof_Tiles", "SM_RoofPlatesPrefab01", "SM_BarnBackRoofSupport")   # Dächer des Vorbilds, der Holzstall bekommt unsere
WEG = ("Fence", "Haystack", "HayBale", "GardenBench", "Pitchfork", "SkySphere", "Apple", "Table", "Basket")
# Zu-Winkel und Öffnungsweg je Teil: Lage im Stall, von der Bauart des Teils abhängig (Herleitung: Scharnier liegt im Ursprung des Modells)
DEMO_BEWEG = {"SM_DoorBig_Left": (0, 100), "SM_DoorBig_Right": (0, -100), "SM_DoorSmall_Left": (0, 100), "SM_DoorSmall_Right": (0, -100)}
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
U = unreal.EditorLoadingAndSavingUtils
offen = [p.get_name() for p in U.get_dirty_content_packages()]
offen = [o for o in offen if not o.startswith(("/Temp/", "/Game/Ash/Systems/Farming/"))]
if les.is_in_play_in_editor() or offen:
    raise RuntimeError(f"{TAG} Abbruch: Play oder ungespeichert {offen[:8]}")


def tf(x):
    return unreal.Transform(unreal.Vector(*x["ort"]), unreal.Rotator(roll=x["dreh"][0], pitch=x["dreh"][1], yaw=x["dreh"][2]), unreal.Vector(*x["gr"]))


def fensterladen(n, ort):
    # Läden: Paare Mitte zu Mitte. Hinten öffnen nach -y (Modell läuft nach +x), vorn nach +y (Modell läuft nach -x)
    if "BackWindowDoor" in n:
        links = ort[0] in (-110, 50) or round(ort[0]) in (-110, 50)
        return (0, -70) if links else (180, 70)
    return (0, -90) if ort[0] > 0 else (180, 90)


koerper, beweglich = [], []
alle = json.load(open("G:/AshLager/AshLager/Saved/windmills_akteure.json"))
b = next(x for x in alle if x["netz"].endswith("/SM_BarnBase01"))
bt = tf(b)
for x in alle:
    n = x["netz"].split("/")[-1]
    if math.dist(x["ort"][:2], b["ort"][:2]) >= 1100 or abs(x["ort"][2] - b["ort"][2]) >= 1500 or any(w in n for w in WEG):
        continue
    rel = unreal.MathLibrary.make_relative_transform(tf(x), bt)
    r = rel.rotation.rotator()
    ort = [round(rel.translation.x), round(rel.translation.y), round(rel.translation.z)]
    if n in DEMO_BEWEG or "WindowDoor" in n or "Window_Door" in n:
        zu, weg = DEMO_BEWEG.get(n) or fensterladen(n, ort)
        beweglich.append({"netz": x["netz"], "ort": ort, "zu": zu, "weg": weg})
    elif TEIL == "demo" or n not in HOLZ_OHNE:
        koerper.append({"netz": x["netz"], "ort": ort, "dreh": [r.roll, r.pitch, r.yaw], "gr": [rel.scale3d.x, rel.scale3d.y, rel.scale3d.z]})
if TEIL == "holz":
    # S7even 31.10.: der Stall aus der Demokarte ohne Dach, nur umgefärbt. Das Dach und die Feinarbeit macht S7even selbst (Einzelteile: Tools/stall_holz_teile.py)
    AT = unreal.AssetToolsHelpers.get_asset_tools()
    ML = unreal.MaterialEditingLibrary

    # S7even 31.10.: Teile vom Vorbild im Holzton der House-Forge-Teile. Eigene Kopien der Materialien mit Farbfaktor, die Maserung bleibt
    def holzton(q):
        n = q.get_name()
        if not n.startswith(("MI_Barn", "MI_Boards", "MI_Door", "MI_Roof", "MI_Windmill")) or "Bolt" in n:
            return q
        farbe = (0.095, 0.053, 0.014) if "Roof" in n else (0.19, 0.107, 0.028)
        pf = "/Game/Ash/Systems/Farming/Stall/M_AshStallHolz_" + n[3:]
        neu_m = unreal.load_asset(pf)
        if not neu_m:
            basis = q
            while isinstance(basis, unreal.MaterialInstance):
                basis = basis.get_editor_property("parent")
            neu_m = AT.duplicate_asset(pf.split("/")[-1], pf.rsplit("/", 1)[0], basis)
            quelle = ML.get_material_property_input_node(neu_m, unreal.MaterialProperty.MP_BASE_COLOR)
            mul = ML.create_material_expression(neu_m, unreal.MaterialExpressionMultiply, -300, 0)
            k = ML.create_material_expression(neu_m, unreal.MaterialExpressionConstant3Vector, -500, 200)
            ML.connect_material_expressions(quelle, "", mul, "A")
            ML.connect_material_expressions(k, "", mul, "B")
            ML.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
        else:
            mul = ML.get_material_property_input_node(neu_m, unreal.MaterialProperty.MP_BASE_COLOR)
            k = ML.get_inputs_for_material_expression(neu_m, mul)[1]
        k.set_editor_property("constant", unreal.LinearColor(*farbe, 1.0))
        ML.recompile_material(neu_m)
        unreal.EditorAssetLibrary.save_loaded_asset(neu_m, only_if_is_dirty=False)
        return neu_m

    for x in beweglich:
        x["mats"] = [holzton(sl.material_interface).get_path_name() for sl in unreal.load_asset(x["netz"]).static_materials]
    for x in koerper:
        x["mats"] = [holzton(sl.material_interface).get_path_name() for sl in unreal.load_asset(x["netz"]).static_materials]
ZIEL = O + ("AshStall_Demo" if TEIL == "demo" else "AshStall_Holz")
unreal.EditorAssetLibrary.delete_asset(ZIEL)
ak = []
for x in koerper:
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*x["ort"]), unreal.Rotator(roll=x["dreh"][0], pitch=x["dreh"][1], yaw=x["dreh"][2]))
    a.set_actor_scale3d(unreal.Vector(*x["gr"]))
    a.static_mesh_component.set_static_mesh(unreal.load_asset(x["netz"]))
    for i, m in enumerate(x.get("mats", [])):
        a.static_mesh_component.set_material(i, unreal.load_asset(m))
    ak.append(a)
s = unreal.MeshMergingSettings()
s.set_editor_property("merge_physics_data", True)
s.set_editor_property("merge_materials", False)
s.set_editor_property("bake_vertex_data_to_mesh", True)   # Scheitelpunktfarben behalten
typ = type(s.get_editor_property("pivot_type"))
s.set_editor_property("pivot_type", typ.WORLD_ORIGIN if hasattr(typ, "WORLD_ORIGIN") else [getattr(typ, n) for n in dir(typ) if "ORIGIN" in n or "ZERO" in n][0])
o = unreal.MergeStaticMeshActorsOptions()
o.set_editor_property("base_package_name", ZIEL.replace("/SM_AshStall", "/AshStall"))   # die Engine setzt SM_ davor
o.set_editor_property("destroy_source_actors", False)
o.set_editor_property("spawn_merged_actor", False)
o.set_editor_property("mesh_merging_settings", s)
print(TAG, "verschmolzen", sme.merge_static_mesh_actors(ak, o))
m = unreal.load_asset(ZIEL)
n = m.get_editor_property("nanite_settings")
n.set_editor_property("enabled", True)
m.set_editor_property("nanite_settings", n)
b = m.get_editor_property("body_setup")
if b:
    b.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)   # Türöffnungen bleiben begehbar
bb = m.get_bounding_box()
print(TAG, "Maße cm", [round(v) for v in (bb.min.x, bb.max.x, bb.min.y, bb.max.y, bb.min.z, bb.max.z)], "Dreiecke", m.get_num_triangles(0), "Materialien", len(m.static_materials), "Teile", len(ak))
print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(m, only_if_is_dirty=False))
daten = json.load(open(J, encoding="utf-8")) if os.path.exists(J) else {}
daten[TEIL] = beweglich
if TEIL == "holz":
    daten["holz_teile"] = koerper
json.dump(daten, open(J, "w", encoding="utf-8"), indent=0)
print(TAG, "beweglich", [(x["netz"].split("/")[-1], x["ort"], x["zu"], x["weg"]) for x in beweglich])
# Nanite setzt ein Merkmal an den Material-Instanzen des Pakets
for q in U.get_dirty_content_packages():
    if "/Vendor/" in q.get_name() and "/Materials/" in q.get_name():
        unreal.EditorAssetLibrary.save_asset(q.get_name(), only_if_is_dirty=False)
for a in ak:
    eas.destroy_actor(a)
