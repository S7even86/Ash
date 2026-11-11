"""GASP-Mischform (Plan 2026-10-11-gasp-bewegung-mischform): Umrechner und Puppe für die echte Spielfigur, wiederholbar.
  umrechner  IK_AshUEFN + RTG_AshUEFN_To_MH aus der Probe nach /Game/Ash/Characters/Animations/GASP kopieren (Task 2)
  puppe      Bauteil GASPPuppet (UEFN-Puppe mit GASPs SandboxCharacter_CMC_ABP, versteckt) an BP_AshPlayerCharacter,
             Körper-ABP = ABP_AshPlayer_MH (Task 4)
Aufruf: ue_remote.py "G:/Game/Tools/gasp_setup.py umrechner|puppe" --project Ash   (Editor offen, kein Play)"""
import sys
import unreal

TAG = "ASH-GASPSETUP"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("PIE läuft")
eal = unreal.EditorAssetLibrary
SPIKE = "/Game/Ash/Dev/Spike/GASP"
GASP_DIR = "/Game/Ash/Characters/Animations/GASP"
PUPPET_MESH = "/Game/Vendor/GASP/Characters/UEFN_Mannequin/Meshes/SKM_UEFN_Mannequin"
PUPPET_ABP = "/Game/Vendor/GASP/Blueprints/SandboxCharacter_CMC_ABP"
step = sys.argv[1] if len(sys.argv) > 1 else ""

if step == "umrechner":
    # IK-Rig zuerst, dann der Umrechner; die Kopie zeigt danach noch auf das Probe-Rig -> umhängen
    for src, dst in ((f"{SPIKE}/IK_AshSpike_UEFN", f"{GASP_DIR}/IK_AshUEFN"), (f"{SPIKE}/RTG_AshSpike_UEFN_To_MH", f"{GASP_DIR}/RTG_AshUEFN_To_MH")):
        if not eal.does_asset_exist(dst) and not eal.duplicate_asset(src, dst):
            raise RuntimeError(f"{TAG}: {src} nicht kopiert")
    rig = eal.load_asset(f"{GASP_DIR}/IK_AshUEFN")
    rtg = eal.load_asset(f"{GASP_DIR}/RTG_AshUEFN_To_MH")
    ctrl = unreal.IKRetargeterController.get_controller(rtg)
    ctrl.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, rig)
    eal.save_loaded_asset(rig, only_if_is_dirty=False)
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    print(f"{TAG} Umrechner {rtg.get_path_name()} Quelle {ctrl.get_ik_rig(unreal.RetargetSourceOrTarget.SOURCE).get_name()} "
          f"Ziel {ctrl.get_ik_rig(unreal.RetargetSourceOrTarget.TARGET).get_name()}")

elif step == "puppe":
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary
    bp = eal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")

    def components():
        out = {}
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = sdl.get_object_for_blueprint(sdl.get_data(h), bp)   # Vorlage dieses BPs (Lehre 07.10.)
            if o and isinstance(o, unreal.ActorComponent):
                out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, o))
        return out

    have = components()
    if "GASPPuppet" not in have:
        h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=have["CharacterMesh0"][0],
                                                                     new_class=unreal.SkeletalMeshComponent, blueprint_context=bp))
        if not sdl.is_handle_valid(h):
            raise RuntimeError(f"{TAG}: Puppe nicht angelegt: {fail}")
        sds.rename_subobject(h, unreal.Text("GASPPuppet"))
        have = components()
    puppet = have["GASPPuppet"][1]
    puppet.set_editor_property("skeletal_mesh_asset", eal.load_asset(PUPPET_MESH))
    puppet.set_editor_property("anim_class", eal.load_asset(PUPPET_ABP).generated_class())
    puppet.component_tags = ["GASPPuppet"]
    puppet.set_editor_property("hidden_in_game", True)
    puppet.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    puppet.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    puppet.set_editor_property("cast_shadow", False)
    body = have["CharacterMesh0"][1]
    body.set_editor_property("anim_class", eal.load_asset(f"{GASP_DIR}/ABP_AshPlayer_MH").generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    cdo = unreal.get_default_object(bp.generated_class())
    print(f"{TAG} Körper-ABP={cdo.get_editor_property('mesh').get_editor_property('anim_class').get_name()} "
          f"Puppe={puppet.get_editor_property('anim_class').get_name()}")
else:
    raise RuntimeError(f"{TAG}: Schritt fehlt: umrechner | puppe")
