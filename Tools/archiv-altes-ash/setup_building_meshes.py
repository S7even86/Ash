# Asset-Leiter Stufe 1, Block B (Tools/building_meshes_plan.py): legt die Ash-Kindklassen der ESRPG-Bauobjekte an bzw. stellt
# sie ein – BP_AshWorkbench, BP_AshChest, BP_AshFlag, BP_AshWallTorch (neu), BP_AshCampfire (vorhanden, Feuer/Kollision höher).
# Geerbte Bauteile werden über SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint geändert: das liefert die
# Überschreibungs-Vorlage im Kind (Outer = Kindklasse, Sonde 07.10.), die ESRPG-Elternklasse bleibt unverändert.
# Wiederholbar. Danach: Tools/ash_tables/apply_building_meshes.py (Tabelle), Tools/run_check.sh Tools/check_building_meshes.py.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_building_meshes.py --timeout 120   (Editor offen, kein Play)
import unreal

exec(open("G:/Game/Tools/building_meshes_plan.py", encoding="utf-8").read())
TAG = "ASH-BUILDMESHBP"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
saved = []
# Holz-Material: Ash-Instanz des Brushify-Presets mit Physik-Material (Vendor-Asset bleibt unverändert)
if not eal.does_asset_exist(WOOD_MI):
    f = unreal.MaterialInstanceConstantFactoryNew()   # Elternteil kommt danach über set_material_instance_parent
    folder, name = WOOD_MI.rsplit("/", 1)
    tools.create_asset(name, folder, unreal.MaterialInstanceConstant, f)
    print(f"{TAG} {name} angelegt (Kind von MI_Wood_Brown)")
mi = unreal.load_asset(WOOD_MI)
unreal.MaterialEditingLibrary.set_material_instance_parent(mi, unreal.load_asset(WOOD_PARENT))
mi.set_editor_property("phys_material", unreal.load_asset(PM_WOOD))
unreal.MaterialEditingLibrary.update_material_instance(mi)
saved.append(("MI_Ash_Holz_Dunkel", eal.save_loaded_asset(mi, only_if_is_dirty=False), ["phys PM_Wood"]))
# Mesh-Kopien der ESRPG-Formen mit dem neuen Holz
for row, p in PLAN.items():
    if not p.get("copy_from"):
        continue
    if not eal.does_asset_exist(p["mesh"]):
        if not eal.duplicate_asset(p["copy_from"], p["mesh"]):
            raise RuntimeError(f"{TAG} {row}: Kopie {p['mesh']} nicht angelegt")
        print(f"{TAG} {p['mesh'].split('/')[-1]} kopiert aus {p['copy_from'].split('/')[-1]}")
    m = unreal.load_asset(p["mesh"])
    for i in range(len(m.get_editor_property("static_materials"))):
        m.set_material(i, mi)
    m.modify()
    saved.append((p["mesh"].split("/")[-1], eal.save_loaded_asset(m, only_if_is_dirty=False), ["Material " + WOOD_MI.split("/")[-1]]))
for row, p in PLAN.items():
    if not p["cls"]:
        continue
    folder, name = p["cls"].rsplit("/", 1)
    if not eal.does_asset_exist(p["cls"]):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset(p["parent"]).generated_class())
        tools.create_asset(name, folder, None, f)
        print(f"{TAG} {name} angelegt (Kind von {p['parent'].split('/')[-1]})")
    bp = unreal.load_asset(p["cls"])
    parent = bp.generated_class().get_super_class() if hasattr(bp.generated_class(), "get_super_class") else None
    done = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is None:
            continue
        cname = o.get_name().replace("_GEN_VARIABLE", "")
        want = p["comps"].get(cname)
        if want is None or cname in done:
            continue
        ob = sdl.get_object_for_blueprint(d, bp) or o
        if ob.get_outer() != bp.generated_class() and ob.get_outer().get_name() != bp.generated_class().get_name():
            raise RuntimeError(f"{TAG} {name}.{cname}: Vorlage gehört {ob.get_outer().get_name()}, nicht dem Kind – abgebrochen")
        if "skeletal" in want:
            ob.set_editor_property("skeletal_mesh_asset", None)
            ob.set_editor_property("visible", False)
        if "rel" in want:
            ob.set_editor_property("relative_location", unreal.Vector(*want["rel"]))
        if "extent" in want:
            ob.set_editor_property("box_extent", unreal.Vector(*want["extent"]))
        done[cname] = True
    missing = [c for c in p["comps"] if c not in done]
    if missing:
        raise RuntimeError(f"{TAG} {name}: Bauteile nicht gefunden {missing}")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    saved.append((name, eal.save_loaded_asset(bp, only_if_is_dirty=False), sorted(done)))
for name, ok, comps in saved:
    print(f"{TAG} {name}: gespeichert {ok}, Bauteile {comps}")
