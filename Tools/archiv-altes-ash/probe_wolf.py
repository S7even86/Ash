# Paket 7d Task 1 (Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md): Vorab-Prüfung Wolf, NUR LESEN – ändert und
# speichert nichts. Gibt V1 (Wolf-Modell/Animationen), V2 (Bauteile der ESRPG-Grundfigur), V3 (Kadaver), V6 (Fraktionen),
# V7 (Testgelände) aus; V2-Variablen/Graphen, V4 und V5 kommen per MCP (Step 2).
# Aufruf: ue_remote.py "G:/Game/Tools/probe_wolf.py" --project Ash --timeout 120   (Editor offen, kein Play)
import json
import unreal

TAG = "ASH-WOLFPROBE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
W = "/Game/Vendor/AnimalVarietyPack/Wolf/"

# V1 Wolf-Modell: Maße (Kapsel), Längsachse, Kopf-Richtung, Animationslängen, Root Motion
sk = unreal.load_asset(W + "Meshes/SK_Wolf")
b = sk.get_bounds()
print(TAG, "V1 Grenzen Mitte", b.origin, "halbe Ausdehnung", b.box_extent)
pose = unreal.AnimPoseExtensions.get_reference_pose(sk.skeleton)
names = [str(n) for n in unreal.AnimPoseExtensions.get_bone_names(pose)]
print(TAG, "V1 Knochen", len(names), names[:60])
for n in names:
    if any(k in n.lower() for k in ("head", "tail", "root", "pelvis", "spine")):
        t = unreal.AnimPoseExtensions.get_bone_pose(pose, n, unreal.AnimPoseSpaces.WORLD)
        print(TAG, "V1 Knochen-Ort", n, t.translation)
for a in sorted(unreal.EditorAssetLibrary.list_assets(W + "Animations", recursive=False)):
    anim = unreal.load_asset(a)
    print(TAG, "V1 Anim", anim.get_name(), f"{unreal.AnimationLibrary.get_sequence_length(anim):.2f} s",
          "RootMotion", anim.get_editor_property("enable_root_motion"))

# V2 Bauteile der ESRPG-Grundfigur (Namen, Klassen, Netz-Name) und Standardwerte, die der Wolf ändert
base = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Base")
cdo = unreal.get_default_object(base.generated_class())
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
for hd in sds.k2_gather_subobject_data_for_blueprint(base):
    o = sdl.get_object(sdl.get_data(hd))
    if o:
        extra = o.skeletal_mesh_asset.get_name() if isinstance(o, unreal.SkeletalMeshComponent) and o.skeletal_mesh_asset else ""
        print(TAG, "V2 Bauteil", o.get_name(), o.get_class().get_name(), extra)
for k in ("Faction", "RelationshipsHandle", "LootHandle", "MeleeDistance", "ThreatDistance", "AggressionDistance", "ChasingDistance",
          "AlarmRadius", "WalkSpeed", "RunSpeed", "DestroyCharacterTimer", "RandomizeMeshes", "RandomizeEquipment",
          "DropEquipmentItemsOnDeath", "UseEquipmentAttributes", "FirstAttackAnims", "HitReactionAnims", "IsAlive"):
    try:
        print(TAG, "V2 Wert", k, cdo.get_editor_property(k))
    except Exception as e:  # Name stimmt nicht -> in der Analyse den richtigen Namen aus list_variables (Step 2) notieren
        print(TAG, "V2 FEHLT", k, e)
print(TAG, "V2 KI-Controller", cdo.get_editor_property("ai_controller_class"), "AutoPossess", cdo.get_editor_property("auto_possess_ai"))
bb = unreal.get_default_object(unreal.load_asset("/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base").generated_class())
print(TAG, "V2 Banditen AshHitReactNone", bb.get_editor_property("AshHitReactNone").export_text())

# V3 Kadaver: Bauteile von BP_AshCarcass (Sack-Modell, Interaktions-Kugel), Werte
carc = unreal.load_asset("/Game/Ash/Items/BP_AshCarcass")
for hd in sds.k2_gather_subobject_data_for_blueprint(carc):
    o = sdl.get_object(sdl.get_data(hd))
    if o:
        extra = o.static_mesh.get_name() if isinstance(o, unreal.StaticMeshComponent) and o.static_mesh else ""
        print(TAG, "V3 Bauteil", o.get_name(), o.get_class().get_name(), extra)
ccdo = unreal.get_default_object(carc.generated_class())
for k in ("RequiredToolTag", "ContainerName", "DestroyTime", "InitialLootHandle"):
    print(TAG, "V3 Wert", k, ccdo.get_editor_property(k))

# V6 Fraktionen
fcls = type(cdo.get_editor_property("Faction"))
print(TAG, "V6 E_Faction", [m.name for m in fcls] if hasattr(fcls, "__iter__") else fcls)
rel = json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(
    unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Relationships")))
print(TAG, "V6 DT_Relationships", json.dumps(rel, ensure_ascii=False))

# V7 Testgelände: Kampfecke, Testboden, Navigation, Raum „Später: Tiere“, Sichtweite der Banditen-KI
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab.startswith(("Kampfecke_", "Ash_Test_Boden")) or isinstance(a, unreal.NavMeshBoundsVolume):
        o, e = a.get_actor_bounds(False)
        print(TAG, "V7", lab, a.get_class().get_name(), "Mitte", o, "halbe Ausdehnung", e)
for path in ("/Game/EasySurvivalRPG/Blueprints/AI/Controllers/BP_AIController_Detour",
             "/Game/EasySurvivalRPG/Blueprints/AI/Controllers/BP_AIController_Base"):
    ccdo2 = unreal.get_default_object(unreal.load_asset(path).generated_class())
    for p in ccdo2.get_components_by_class(unreal.AIPerceptionComponent):
        for s in p.get_editor_property("senses_config"):
            print(TAG, "V7 Wahrnehmung", path.split("/")[-1], s.get_class().get_name(),
                  {k: s.get_editor_property(k) for k in ("sight_radius", "lose_sight_radius", "hearing_range") if hasattr(s, k)})
print(TAG, "fertig")
