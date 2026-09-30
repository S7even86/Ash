# Paket 2 Schritt 6: /Game/Ash/Characters/Player/BP_AshPlayerCharacter – ESRPG-Spielfigur (Kind von
# BP_Character_Player_Survivor) mit MetaHuman-Körper. Übernimmt Gesicht, Kleidung und Haare aus Epics BP_MH_Ash_M.
#   Mesh (CharacterMesh0) = MetaHuman-Körper + ABP_Jess_MH (umgerechnete ESRPG-Animationen)
#   MH_Face / MH_Outfit am Körper, Haar-Komponenten am Gesicht (wie in BP_MH_Ash_M)
#   Jess-Teile und Jess-Anpassungslisten leer, EquipmentCharacterID "MetaHuman" (ESRPG-Ausrüstung hat nur Jess-Meshes)
#   alle Animations-Tabellenverweise → DT_AshAnimations_Player
# Mehrfach ausführbar: vorhandene Bauteile werden nur aktualisiert. Folgen der Kleidung (Leader Pose): SetupMetaHuman (DSL).
import unreal

PATH, NAME = "/Game/Ash/Characters/Player", "BP_AshPlayerCharacter"
MH_BP = "/Game/MetaHumans/MH_Ash_M/BP_MH_Ash_M"
OLD_DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Animations_Player"
NEW_DT = unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
# Kompilieren während einer Play-Sitzung ersetzt die lebenden Figuren → Editor-Absturz (29.09.)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-PLAYER: Play-Sitzung läuft – erst beenden")

bp = unreal.load_asset(f"{PATH}/{NAME}")
if not bp:
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Characters/Players/BP_Character_Player_Survivor").generated_class())
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset(NAME, PATH, unreal.Blueprint, f)


def components(blueprint):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(blueprint):
        o = lib.get_object(lib.get_data(h))
        if o and isinstance(o, unreal.ActorComponent):
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, o))
    return out


def add(parent_handle, cls, name):
    existing = components(bp)
    if name in existing:
        return existing[name][1]
    params = unreal.AddNewSubobjectParams(parent_handle=parent_handle, new_class=cls, blueprint_context=bp)
    handle, fail = sds.add_new_subobject(params)
    if not lib.is_handle_valid(handle):
        raise RuntimeError(f"ASH-PLAYER: {name} nicht angelegt: {fail}")
    sds.rename_subobject(handle, unreal.Text(name))
    return lib.get_object(lib.get_data(handle))


mh = components(unreal.load_asset(MH_BP))
own = components(bp)
body_handle = own["CharacterMesh0"][0]

# Gesicht und Kleidung am Körper
face = add(body_handle, unreal.SkeletalMeshComponent, "MH_Face")
face.set_skeletal_mesh_asset(mh["Face"][1].get_skeletal_mesh_asset())
face.set_editor_property("anim_class", mh["Face"][1].get_editor_property("anim_class"))
outfit_src = mh["SkeletalMesh"][1]
outfit = add(body_handle, unreal.SkeletalMeshComponent, "MH_Outfit")
outfit.set_skeletal_mesh_asset(outfit_src.get_skeletal_mesh_asset())

# Haare am Gesicht (Groom + Bindung wie im MetaHuman-Blueprint)
face_handle = components(bp)["MH_Face"][0]
grooms = []
for key in ("Hair", "Eyebrows", "Eyelashes", "Beard", "Mustache", "Fuzz"):
    src = mh.get(key, (None, None))[1]
    if not src or not src.get_editor_property("groom_asset"):
        continue
    g = add(face_handle, unreal.GroomComponent, f"MH_{key}")
    g.set_editor_property("groom_asset", src.get_editor_property("groom_asset"))
    g.set_editor_property("binding_asset", src.get_editor_property("binding_asset"))
    # Creator-Haarfarben (MI_WI_* für Strähnen/Karten/Helm); ohne sie zeigt das Groom das Standard-MI_Hair (Befund 30.09.)
    g.set_editor_property("override_materials", src.get_editor_property("override_materials"))
    grooms.append(key)

# LOD-Synchronisierung (wie im MetaHuman-Blueprint, mit unseren Bauteil-Namen): ohne sie wählen die Haare ihre
# Detailstufe selbst und verschwinden auf Entfernung (Befund Test Woche 3)
RENAME = {"Body": "CharacterMesh0", "Face": "MH_Face", "SkeletalMesh": "MH_Outfit", "Hair": "MH_Hair", "Eyebrows": "MH_Eyebrows",
          "Eyelashes": "MH_Eyelashes", "Mustache": "MH_Mustache", "Beard": "MH_Beard"}
actor_handle = sds.k2_gather_subobject_data_for_blueprint(bp)[0]
src_lod = mh["LODSync"][1]
lod = add(actor_handle, unreal.LODSyncComponent, "MH_LODSync")
for prop in ("num_lods", "forced_lod", "min_lod"):
    lod.set_editor_property(prop, src_lod.get_editor_property(prop))
syncs = lod.get_editor_property("components_to_sync")
syncs.clear()
for entry in src_lod.get_editor_property("components_to_sync"):
    name = str(entry.get_editor_property("name"))
    if name in RENAME:
        entry.set_editor_property("name", unreal.Name(RENAME[name]))
        syncs.append(entry)
lod.set_editor_property("components_to_sync", syncs)
mapping = lod.get_editor_property("custom_lod_mapping")
# Haar-Stufen 1/1/1/1 statt Epics 1/3/5/7 (Entscheidung S7even „Weg A“, 30.09.): echte Haare auf allen Stufen statt
# Haar-Karten (3) und Helm (5/7) – beide sahen auch auf 13 m sichtbar anders aus (Karten heller/gemustert, Helm dunkler);
# auf Entfernung dünnt die Engine die Strähnen ohnehin selbst aus. Epic malt ab Original-LOD2 die Frisur in die Kopfhaut
# (für Karten/Helm) – damit echte Haare nicht über aufgemalten liegen, nimmt UseUnbakedScalpSkin
# (Tools/add_unbaked_scalp_skin.mjs) die Haut der Stufe 0. Später mit weiteren Figuren nochmal prüfen (S7even).
for k, v in src_lod.get_editor_property("custom_lod_mapping").items():
    if str(k) in RENAME:
        v.set_editor_property("mapping", [1, 1, 1, 1])
        mapping[unreal.Name(RENAME[str(k)])] = v
lod.set_editor_property("custom_lod_mapping", mapping)

# MetaHuman-Bauteil: schaltet die Körper-Korrekturen (Korrekturknochen für Kleidung) ein; sucht Körper/Gesicht per Name
src_mhc = mh["MetaHuman"][1]
mhc = add(actor_handle, src_mhc.get_class(), "MH_MetaHuman")
for prop in ("enable_body_correctives", "rig_logic_lod_threshold"):
    mhc.set_editor_property(prop, src_mhc.get_editor_property(prop))
mhc.set_editor_property("body_component_name", unreal.Name("CharacterMesh0"))
mhc.set_editor_property("face_component_name", unreal.Name("MH_Face"))

# First Person (Paket 3): Bauteil AC_AshCameraMode (Tools/add_first_person.mjs). Kopf und Haare tragen den Tag, den das
# Bauteil in der Ich-Sicht nur für den eigenen Blick ausblendet (andere Spieler sehen die ganze Figur).
cam_bp = unreal.load_asset("/Game/Ash/Systems/Camera/AC_AshCameraMode")
fp_tagged = []
if cam_bp:
    add(actor_handle, cam_bp.generated_class(), "AshCameraMode")
    for name in ["MH_Face"] + [f"MH_{k}" for k in grooms]:
        comp = components(bp)[name][1]
        tags = [str(t) for t in comp.get_editor_property("component_tags")]
        if "AshHideInFirstPerson" not in tags:
            comp.set_editor_property("component_tags", tags + ["AshHideInFirstPerson"])
        fp_tagged.append(name)

# Klassen-Standardwerte
cdo = unreal.get_default_object(bp.generated_class())
body = cdo.get_editor_property("mesh")
body.set_skeletal_mesh_asset(mh["Body"][1].get_skeletal_mesh_asset())
body.set_editor_property("anim_class", unreal.load_asset("/Game/Ash/Characters/Animations/Retargeted/ABP_Jess_MH").generated_class())
# Höhe wie bei Jess (-97). Ein Versuch mit -94 ließ die Figur schweben; Ursache der „Füße im Boden“ war der Fußwinkel
# im Retargeter (Beine jetzt aus dem Abgleich genommen, Tools/create_retarget.py).
body.set_editor_property("relative_location", unreal.Vector(0.0, 0.0, -97.0))
for prop in ("DefaultHeadMesh", "DefaultBodyMesh", "DefaultPantsMesh", "DefaultHandsMesh", "DefaultFeetMesh"):
    cdo.set_editor_property(prop, None)
cdo.set_editor_property("CustomizedHeadMeshes", [None])
cdo.set_editor_property("CustomizedPantsMeshes", [None])
cdo.set_editor_property("EquipmentCharacterID", unreal.Name("MetaHuman"))


def repoint(value):
    """DataTableRowHandle (auch in Listen/Maps) von DT_Animations_Player auf DT_AshAnimations_Player."""
    if isinstance(value, unreal.DataTableRowHandle):
        dt = value.get_editor_property("data_table")
        if dt and dt.get_path_name().startswith(OLD_DT):
            return unreal.DataTableRowHandle(data_table=NEW_DT, row_name=value.get_editor_property("row_name")), 1
        return value, 0
    if isinstance(value, unreal.Map):  # an Ort und Stelle ändern (Kopie aus get_editor_property)
        n = 0
        for k in list(value.keys()):
            nv, c = repoint(value[k])
            value[k] = nv
            n += c
        return value, n
    if isinstance(value, unreal.Array):
        n = 0
        for i in range(len(value)):
            nv, c = repoint(value[i])
            value[i] = nv
            n += c
        return value, n
    return value, 0


ANIM_VARS = ["FirstAttackAnims", "ShootAnims", "ShootAimingAnims", "ReloadAnims", "ReloadAimingAnims", "ChargeStartAnims",
             "ChargeReleaseAnims", "ThrowAnims", "ThrowAimingAnims", "ToolAnims", "ToolHitAnims", "ShovelAnim", "ShovelMissAnim",
             "StartFishingAnim", "CatchFishAnim", "UseAnims", "UseMagicAnims", "DefaultJumpAnim", "LandingAnim", "JumpAnims",
             "DefaultHitReactionAnim", "HitReactionAnims", "BlockHitReactionAnims", "DeathDefaultAnim", "DeathSwimmingAnim",
             "LoginAnim", "LogoutAnim", "DialogueAnim", "GreetingsAnim", "EmoteAnims"]
total = 0
for prop in ANIM_VARS:
    new, n = repoint(cdo.get_editor_property(prop))
    if n:
        cdo.set_editor_property(prop, new)
        total += n

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
cdo = unreal.get_default_object(bp.generated_class())
left = [p for p in ANIM_VARS if OLD_DT in (lambda v: v.export_text() if hasattr(v, "export_text") else str(v))(cdo.get_editor_property(p))]
print("ASH-PLAYER Bauteile:", sorted(k for k in components(bp) if k.startswith("MH_")), "| Haare:", grooms)
print("ASH-PLAYER LODSync:", [str(e.get_editor_property("name")) for e in lod.get_editor_property("components_to_sync")], "| MetaHuman:", mhc.get_editor_property("body_component_name"), mhc.get_editor_property("face_component_name"), mhc.get_editor_property("enable_body_correctives"))
print("ASH-PLAYER First Person:", "AshCameraMode" in components(bp), "| ausgeblendet in Ich-Sicht:", fp_tagged)
print("ASH-PLAYER Körper:", cdo.get_editor_property("mesh").get_skeletal_mesh_asset().get_name(), cdo.get_editor_property("mesh").get_editor_property("anim_class").get_name())
print("ASH-PLAYER Animationsverweise umgestellt:", total, "| noch alt:", left, "| Ausrüstungs-ID:", cdo.get_editor_property("EquipmentCharacterID"))
