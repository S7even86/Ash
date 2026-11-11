# Tier-Kapitel 30.10.: Tiere ohne Boden: Adler (fliegt) und Fische (schwimmen) als BP_AshAmbient_<Id>, Kind von BP_AshAmbientAnimal (Logik: add_wolf.mjs ambient).
# Dazu der Stier in anderer Farbe (S7even): eigene Material-Kopie mit abgedunkelter Grundfarbe.
# Aufruf: ue_remote.py "G:/Game/Tools/create_tiere_ambient.py <basis|kinder|stier>" --project Ash --timeout 60   (kein Play)
import sys
import unreal

TAG = "ASH-AMBIENT"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
TEIL = sys.argv[1]
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BEL = unreal.BlueprintEditorLibrary
ml = unreal.MaterialEditingLibrary
BASIS = "/Game/Ash/Characters/Animals/BP_AshAmbientAnimal"
U = "/Game/Vendor/Animal_pack_ultra/Meshes/"
# Id, Name, Modell, Clip, Radius, Tempo, Beute
KINDER = [("Adler", "Steinadler", "golden_eagle_exp17", "golden_eagle_fly_anim", 2500.0, 700.0, "Vogel"), ("Barsch", "Barsch", "perch_fish_rig_exp", "perch_fish_swim_anim", 400.0, 90.0, "Fisch"),
          ("Lachs", "Lachs", "salmon_rig_exp", "salmon_swim_anim", 500.0, 120.0, "Fisch"), ("Hecht", "Hecht", "pike_rig_exp", "pike_swim_anim", 500.0, 110.0, "Fisch"),
          ("Zackenbarsch", "Zackenbarsch", "goliath_grouper_rig", "goliath_grouper_swim", 450.0, 70.0, "Fisch"), ("Hai", "Hai", "great_white_shark_rig_exp", "great_white_shark_swim_anim", 800.0, 200.0, "Fisch")]


def bp_neu(path, parent):
    a = unreal.load_asset(path)
    if a:
        return a
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", parent)
    folder, name = path.rsplit("/", 1)
    return tools.create_asset(name, folder, None, f)


def comps(bp):
    out = {}
    for hd in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sdl.get_data(hd)
        o = sdl.get_object(d)
        if o:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (hd, d))
    return out


if TEIL == "basis":
    b = bp_neu(BASIS, unreal.Actor)
    if "Body" not in comps(b):
        hd, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=sds.k2_gather_subobject_data_for_blueprint(b)[0], new_class=unreal.SkeletalMeshComponent, blueprint_context=b))
        sds.rename_subobject(hd, unreal.Text("Body"))
    BEL.add_member_variable(b, "CarcassClass", BEL.get_class_reference_type(unreal.load_asset("/Game/Ash/Items/BP_AshCarcass").generated_class()))
    BEL.compile_blueprint(b)
    c = unreal.get_default_object(b.generated_class())
    c.set_editor_property("replicates", True)
    c.set_editor_property("replicate_movement", True)
    print(TAG, "Basis", eal.save_loaded_asset(b, only_if_is_dirty=False), sorted(comps(b)))
elif TEIL == "kinder":
    basis = unreal.load_asset(BASIS).generated_class()
    carc = unreal.load_asset("/Game/Ash/Items/BP_AshCarcass").generated_class()
    dtloot = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
    for tid, name, mod, clip, rad, tempo, beute in KINDER:
        m = unreal.load_asset(U + mod)
        a = unreal.load_asset(U + clip)
        if not m or not a:
            print(TAG, "FEHLT", tid, bool(m), bool(a))
            continue
        cb = bp_neu(f"/Game/Ash/Items/Animals/BP_AshCarcass_{tid}", carc)
        if "AshBody" not in comps(cb):
            hd, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=sds.k2_gather_subobject_data_for_blueprint(cb)[0], new_class=unreal.SkeletalMeshComponent, blueprint_context=cb))
            sds.rename_subobject(hd, unreal.Text("AshBody"))
        body = sdl.get_object_for_blueprint(comps(cb)["AshBody"][1], cb)
        body.set_skeletal_mesh_asset(m)
        body.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        sack = sdl.get_object_for_blueprint(comps(cb)["Mesh"][1], cb)
        sack.set_editor_property("hidden_in_game", True)
        sack.set_editor_property("visible", False)
        cc = unreal.get_default_object(cb.generated_class())
        cc.set_editor_property("InitialLootHandle", unreal.DataTableRowHandle(data_table=dtloot, row_name=f"Ash_Tier_{beute}"))
        cc.set_editor_property("ContainerName", unreal.Text(name))
        BEL.compile_blueprint(cb)
        eal.save_loaded_asset(cb, only_if_is_dirty=False)
        bp = bp_neu(f"/Game/Ash/Characters/Animals/BP_AshAmbient_{tid}", basis)
        BEL.compile_blueprint(bp)
        k = sdl.get_object_for_blueprint(comps(bp)["Body"][1], bp)
        k.set_skeletal_mesh_asset(m)
        k.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        k.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=a, saved_looping=True, saved_playing=True, saved_position=0.0, saved_play_rate=1.0))
        k.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
        k.set_editor_property("relative_rotation", unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
        c = unreal.get_default_object(bp.generated_class())
        c.set_editor_property("CircleRadius", rad)
        c.set_editor_property("CircleSpeed", tempo)
        c.set_editor_property("CarcassClass", cb.generated_class())
        BEL.compile_blueprint(bp)
        bp.modify()
        print(TAG, tid, eal.save_loaded_asset(bp, only_if_is_dirty=False))
elif TEIL == "stier":
    m = unreal.load_asset(U + "Cattle_Rig")
    alt = m.get_editor_property("materials")[0].get_editor_property("material_interface")
    basis = alt
    while isinstance(basis, unreal.MaterialInstance):
        basis = basis.get_editor_property("parent")
    ziel = "/Game/Ash/Characters/Animals/M_AshStier"
    neu = unreal.load_asset(ziel) or tools.duplicate_asset("M_AshStier", "/Game/Ash/Characters/Animals", basis)
    quelle = ml.get_material_property_input_node(neu, unreal.MaterialProperty.MP_BASE_COLOR)
    if quelle and not isinstance(quelle, unreal.MaterialExpressionMultiply):
        mul = ml.create_material_expression(neu, unreal.MaterialExpressionMultiply, -300, 0)
        farbe = ml.create_material_expression(neu, unreal.MaterialExpressionConstant3Vector, -500, 200)
        farbe.set_editor_property("constant", unreal.LinearColor(0.16, 0.13, 0.12, 1.0))
        ml.connect_material_expressions(quelle, "", mul, "A")
        ml.connect_material_expressions(farbe, "", mul, "B")
        ml.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
    ml.recompile_material(neu)
    eal.save_loaded_asset(neu, only_if_is_dirty=False)
    for pfad, slot in (("/Game/Ash/Characters/Animals/BP_AshAnimal_Stier", "CharacterMesh0"), ("/Game/Ash/Items/Animals/BP_AshCarcass_Stier", "AshBody")):
        bp = unreal.load_asset(pfad)
        k = sdl.get_object_for_blueprint(comps(bp)[slot][1], bp)
        k.set_material(0, neu)
        BEL.compile_blueprint(bp)
        bp.modify()
        print(TAG, "Stier", pfad.split("/")[-1], eal.save_loaded_asset(bp, only_if_is_dirty=False))
