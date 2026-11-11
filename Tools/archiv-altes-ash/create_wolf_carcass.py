# Paket 7d Task 6: /Game/Ash/Items/BP_AshCarcass_Wolf (Kind von BP_AshCarcass, Paket 5): toter Wolf statt ESRPG-Sack.
#   AshWolfBody: SK_Wolf, Einzel-Animation ANIM_Wolf_Death auf dem letzten Bild (jeder Rechner zeigt dieselbe Pose, ohne Logik);
#   Sack-Bauteil (Name laut Vorab-Prüfung V3) unsichtbar; Beute Ash_Wolf_Carcass. Messer-Pflicht, Zerlegen, 30 min erbt er.
# Mehrfach ausführbar. Aufruf: ue_remote.py "G:/Game/Tools/create_wolf_carcass.py" --project Ash --timeout 120   (kein Play)
import unreal

TAG = "ASH-WOLFCARC"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
PATH = "/Game/Ash/Items/BP_AshCarcass_Wolf"
SACK = "Mesh"                # Vorab V3: ESRPG-Sack SM_InventorySack_001
MESH_YAW = -90.0             # wie create_wolf.py (V1) – der Kadaver steht auf der Welt-Lage des Wolf-Modells
death = unreal.load_asset("/Game/Vendor/AnimalVarietyPack/Wolf/Animations/ANIM_Wolf_Death")

bp = unreal.load_asset(PATH)
if not bp:
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset("/Game/Ash/Items/BP_AshCarcass").generated_class())
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshCarcass_Wolf", "/Game/Ash/Items", None, f)


def comps():
    out = {}
    for hd in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sdl.get_data(hd)
        o = sdl.get_object(d)
        if o:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (hd, d))
    return out


def own(name):
    o = sdl.get_object_for_blueprint(comps()[name][1], bp)
    gen = bp.generated_class().get_name()
    if o.get_outer().get_name() not in (gen, f"Default__{gen}"):
        raise RuntimeError(f"{TAG}: Vorlage {name} gehört {o.get_outer().get_name()} – abgebrochen")
    return o


if "AshWolfBody" not in comps():
    hd, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=sds.k2_gather_subobject_data_for_blueprint(bp)[0], new_class=unreal.SkeletalMeshComponent, blueprint_context=bp))
    if not sdl.is_handle_valid(hd):
        raise RuntimeError(f"{TAG}: AshWolfBody nicht angelegt: {fail}")
    sds.rename_subobject(hd, unreal.Text("AshWolfBody"))
body = own("AshWolfBody")
body.set_skeletal_mesh_asset(unreal.load_asset("/Game/Vendor/AnimalVarietyPack/Wolf/Meshes/SK_Wolf"))
body.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
body.set_editor_property("animation_data", unreal.SingleAnimationPlayData(
    anim_to_play=death, saved_looping=False, saved_playing=False,
    saved_position=unreal.AnimationLibrary.get_sequence_length(death) - 0.01, saved_play_rate=0.0))
body.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
own(SACK).set_editor_property("hidden_in_game", True)
own(SACK).set_editor_property("visible", False)
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("InitialLootHandle", unreal.DataTableRowHandle(
    data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists"), row_name="Ash_Wolf_Carcass"))
cdo.set_editor_property("ContainerName", unreal.Text("Wolf"))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bp.modify()
print(TAG, "gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False), "Bauteile", sorted(comps()))
