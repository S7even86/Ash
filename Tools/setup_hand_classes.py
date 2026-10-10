# Asset-Leiter Stufe 1: Ash-Kindklassen für Hand-Gegenstände, deren ESRPG-Klasse ein Skelett-Modell fest eingebaut hat
# (Tools/ash_tables/ash_meshes.csv, Spalte cls). Bogen (Handtest S7even 07.10.): BP_UsableItem_Bow hat SK_Bow im Bauteil,
# ein leeres SkeletalMesh in der Tabelle löscht es nicht, und RelativeTransform der Tabelle dreht Skelett UND StaticMesh –
# der alte Bogen hing quer, der Pfeil (Socket Bow_Arrow am Skelett) mit ihm. Darum im Kind: Skelett bleibt (Sehne/Pfeil
# animieren weiter), ist aber unsichtbar und rechnet die Knochen trotzdem; neues Bauteil AshMesh trägt das Modell mit
# rot/offset/scale aus der CSV. Wiederholbar. Danach Tools/ash_tables/apply_meshes.py (+ --check).
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_hand_classes.py --timeout 120   (Editor offen, kein Play)
import csv
import unreal

TAG = "ASH-HANDCLS"
PARENTS = {"/Game/Ash/Items/BP_AshBow": "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/UsableItems/Presets/Bow/BP_UsableItem_Bow"}
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
rows = {}
for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_meshes.csv", encoding="utf-8")):
    if r.get("cls"):
        rows.setdefault(r["cls"], r)   # Qualitätsstufen teilen Modell und Lage
for cls, r in rows.items():
    folder, name = cls.rsplit("/", 1)
    if not eal.does_asset_exist(cls):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset(PARENTS[cls]).generated_class())
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, None, f)
        print(f"{TAG} {name} angelegt (Kind von {PARENTS[cls].split('/')[-1]})")
    bp = unreal.load_asset(cls)
    comps = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            comps.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, d))
    sk = sdl.get_object_for_blueprint(comps["SkeletalMeshComponent"][1], bp)
    if sk.get_outer().get_name() != bp.generated_class().get_name():
        raise RuntimeError(f"{TAG} {name}: Skelett-Vorlage gehört {sk.get_outer().get_name()} – abgebrochen")
    # 10.10.: nicht „hidden in game“ – damit schoss der Bogen nicht mehr (Pfeil fiel 3–6 m neben den Schützen, ESRPG startet den
    # Pfeil über dieses Skelett). Stattdessen aktiv lassen und nur nicht zeichnen (kein Hauptdurchlauf, kein Schatten).
    sk.set_editor_property("hidden_in_game", False)
    sk.set_editor_property("render_in_main_pass", False)
    sk.set_editor_property("cast_shadow", False)
    sk.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    if "AshMesh" not in comps:
        params = unreal.AddNewSubobjectParams(parent_handle=comps["DefaultSceneRoot"][0], new_class=unreal.StaticMeshComponent, blueprint_context=bp)
        h, fail = sds.add_new_subobject(params)
        if not fail.is_empty():
            raise RuntimeError(f"{TAG} {name}: Bauteil nicht angelegt ({fail})")
        sds.rename_subobject(h, unreal.Text("AshMesh"))
        comps["AshMesh"] = (h, sds.k2_find_subobject_data_from_handle(h))
    m = sdl.get_object_for_blueprint(comps["AshMesh"][1], bp)
    rr, p, y = (float(v) for v in r["rot"].split())
    m.set_editor_property("static_mesh", unreal.load_asset(r["usable"]))
    m.set_editor_property("relative_location", unreal.Vector(*(float(v) for v in r["offset"].split())))
    m.set_editor_property("relative_rotation", unreal.Rotator(roll=rr, pitch=p, yaw=y))
    m.set_editor_property("relative_scale3d", unreal.Vector(*[float(r["scale"] or 1)] * 3))
    m.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {name}: gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}, Skelett aktiv, nicht gezeichnet, AshMesh {r['usable'].split('/')[-1]}")
