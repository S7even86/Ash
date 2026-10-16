# Werkzeuge Task 7 (Plan 2026-10-15-werkzeuge): Häuten per E.
#   bauteil  – leeres Modell-Bauteil AshHaeutenMesser an BP_AshPlayerCharacter (zur Laufzeit Messer an die rechte Hand, AC_AshWerkzeug)
#   marken   – Häuten-Kopien: leise Schnitt-Töne (Fleisch-Treffer des Grundpakets, provisorisch) + kleine Blutspritzer an der rechten Hand
#   werte    – AC_AshWerkzeug: HaeutenZeilen, HaeutenDauer, MesserMesh
# Aufruf: ue_remote.py "G:/Game/Tools/setup_haeuten.py <teil>" --project Ash   (kein Play)
import sys
import unreal

TAG = "ASH-HAEUTEN"
PART = sys.argv[1] if len(sys.argv) > 1 else ""
eal = unreal.EditorAssetLibrary
AL = unreal.AnimationLibrary
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
ZIEL = "/Game/Ash/Characters/Animations/Werkzeug"
KOPIEN = ["AS_BH_Skinning_Seq_Haeuten_MH", "AS_BH_Crouch_Skinning_Seq_Haeuten_MH"]
SCHNITT = "/Game/EasySurvivalRPG/Audio/Sounds/Interactions/Attacking/Impacts/WoodToFlesh/SC_Impact_Flesh"
BLUT = "/Game/Vendor/Realistic_Starter_VFX_Pack_Vol2/Particles/Blood/P_Blood_Splat_Cone"
SCHNITTE, SCHNITT_LAUT, BLUT_GROESSE = 4, 0.3, 0.25   # Töne je Häuten (gleichmäßig verteilt), Lautstärke, Blut-Maßstab (S7even: „etwas Blut“)

if PART == "bauteil":
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary
    bp = unreal.load_asset(PLAYER)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    names = [sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h)).get_name().replace("_GEN_VARIABLE", "")
             for h in handles if sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))]
    if "AshHaeutenMesser" in names:
        print(TAG, "AshHaeutenMesser schon an der Figur")
    else:
        params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=unreal.StaticMeshComponent, blueprint_context=bp)
        handle, fail = sds.add_new_subobject(params)
        if not sdl.is_handle_valid(handle):
            raise RuntimeError(f"{TAG}: Bauteil nicht angelegt: {fail}")
        sds.rename_subobject(handle, unreal.Text("AshHaeutenMesser"))
        comp = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(handle))
        comp.set_editor_property("collision_profile_name", "NoCollision")
        comp.set_editor_property("cast_shadow", True)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        bp.modify()
        print(TAG, "AshHaeutenMesser angehängt, gespeichert:", eal.save_loaded_asset(bp, only_if_is_dirty=False))

if PART == "marken":
    ton, blut = unreal.load_asset(SCHNITT), unreal.load_asset(BLUT)
    for n in KOPIEN:
        s = unreal.load_asset(f"{ZIEL}/{n}")
        if "AshHaeuten" in [str(t) for t in AL.get_animation_notify_track_names(s)]:
            AL.remove_animation_notify_events_by_track(s, "AshHaeuten")
        else:
            AL.add_animation_notify_track(s, "AshHaeuten")
        s.set_editor_property("force_root_lock", True)      # Häuten am Ort: ein Wurzelschritt zählte sonst als Bewegen (Abbruch)
        s.set_editor_property("enable_root_motion", False)
        L = s.get_play_length()
        for i in range(SCHNITTE):
            t = L * (0.2 + 0.6 * i / max(SCHNITTE - 1, 1))
            no = AL.add_animation_notify_event(s, "AshHaeuten", t, unreal.AnimNotify_PlaySound)
            no.set_editor_property("sound", ton)
            no.set_editor_property("volume_multiplier", SCHNITT_LAUT)
            no.set_editor_property("pitch_multiplier", 1.3)
            if i % 2 == 1:
                pe = AL.add_animation_notify_event(s, "AshHaeuten", t, unreal.AnimNotify_PlayParticleEffect)
                pe.set_editor_property("ps_template", blut)
                pe.set_editor_property("socket_name", "hand_r")
                pe.set_editor_property("scale", unreal.Vector(BLUT_GROESSE, BLUT_GROESSE, BLUT_GROESSE))
                pe.set_editor_property("attached", False)
        s.modify()
        eal.save_loaded_asset(s, only_if_is_dirty=False)
        print(TAG, "marken", n, round(L, 2))

if PART == "messer_marken":
    # S7even 16.10.: Messer erscheint/verschwindet per Marke (AN_AshKnifeShow/Hide) – Startplätze 5 % / 92 %, S7even zieht sie danach selbst;
    # schon gesetzte Marken bleiben, wo sie sind
    W = "/Game/Ash/Characters/Animations/Werkzeug"
    for n in ("AN_AshKnifeShow", "AN_AshKnifeHide"):   # SoundName aus der ESRPG-Vorlage ist nach add_werkzeug.mjs messer_marken unbenutzt
        bp = unreal.load_asset(f"{W}/{n}")
        unreal.BlueprintEditorLibrary.remove_unused_variables(bp)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
    show, hide = (unreal.load_asset(f"{W}/{n}").generated_class() for n in ("AN_AshKnifeShow", "AN_AshKnifeHide"))
    for n in KOPIEN:
        s = unreal.load_asset(f"{ZIEL}/{n}")
        if "AshMesser" not in [str(t) for t in AL.get_animation_notify_track_names(s)]:
            AL.add_animation_notify_track(s, "AshMesser")
        da = [e.notify.get_class().get_name() for e in AL.get_animation_notify_events(s) if e.notify]
        L = s.get_play_length()
        if not any("KnifeShow" in d for d in da):
            AL.add_animation_notify_event(s, "AshMesser", L * 0.05, show)
        if not any("KnifeHide" in d for d in da):
            AL.add_animation_notify_event(s, "AshMesser", L * 0.92, hide)
        s.modify()
        eal.save_loaded_asset(s, only_if_is_dirty=False)
        print(TAG, "messer_marken", n, round(L, 2), da)

if PART == "werte":
    exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read().split("exec(open(")[0])   # liefert HAND
    bp = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshWerkzeug")
    cdo = unreal.get_default_object(bp.generated_class())
    dt = unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player")
    cdo.set_editor_property("HaeutenZeilen", [unreal.DataTableRowHandle(data_table=dt, row_name=z) for z in ("Haeuten", "Haeuten_Geduckt")])
    # fertig 0,3 s vor dem Animationsende: im Ausblenden (0,25 s) ist der Kanal schon frei – das zählte sonst als Abbruch (16.10.)
    cdo.set_editor_property("HaeutenDauer", unreal.load_asset(f"{ZIEL}/{KOPIEN[0]}").get_play_length() - 0.3)
    cdo.set_editor_property("MesserMesh", unreal.load_asset(HAND["Knife"]["mesh"]))
    h = HAND["Knife"]   # Lage in der Hand wie der Messer-BP (AshMesh: Drehung/Versatz/Maßstab aus ash_meshes.csv)
    cdo.set_editor_property("MesserLage", unreal.Transform(unreal.Vector(*h["loc"]), unreal.Rotator(roll=h["rot"][0], pitch=h["rot"][1], yaw=h["rot"][2]),
                                                           unreal.Vector(*h["scale"])))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(TAG, "werte gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False), cdo.get_editor_property("HaeutenDauer"),
          cdo.get_editor_property("MesserMesh"))
